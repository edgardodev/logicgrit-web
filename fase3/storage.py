"""One persistent volume per installation. No CRM availability required to commit."""
from contextlib import contextmanager
from hashlib import sha256
import json
import secrets
import sqlite3
import time

from mail import message

RETRY_AFTER = (60, 300, 1800, 7200)
LEASE = 180
MAX_LEADS = 10000
MAX_TOKENS = 20000
MAX_DAILY = 100
MAX_DB_BYTES = 128 * 1024 * 1024


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


class Store:
    def __init__(self, path):
        self.path = path
        with self.transaction() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS leads(
                    id TEXT PRIMARY KEY, payload TEXT NOT NULL, fingerprint TEXT NOT NULL, created INTEGER NOT NULL);
                CREATE INDEX IF NOT EXISTS recent ON leads(fingerprint,created);
                CREATE TABLE IF NOT EXISTS tokens(
                    token TEXT PRIMARY KEY, lead TEXT NOT NULL REFERENCES leads(id) ON DELETE CASCADE);
                CREATE TABLE IF NOT EXISTS limits(
                    bucket TEXT PRIMARY KEY, count INTEGER NOT NULL, expires INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS jobs(
                    lead TEXT NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
                    kind TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'queued', due INTEGER NOT NULL,
                    attempts INTEGER NOT NULL DEFAULT 0, lease TEXT, PRIMARY KEY (lead,kind));
                CREATE INDEX IF NOT EXISTS pending ON jobs(status,due);
            """)

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.path, timeout=5)
        try:
            db.row_factory = sqlite3.Row
            db.execute('PRAGMA foreign_keys=ON')
            db.execute('PRAGMA synchronous=FULL')
            page_size = db.execute('PRAGMA page_size').fetchone()[0]
            db.execute(f'PRAGMA max_page_count={MAX_DB_BYTES // page_size}')
            with db:
                db.execute('BEGIN IMMEDIATE')
                yield db
        finally:
            db.close()

    def allow(self, subject, maximum, period):
        now = int(time.time())
        with self.transaction() as db:
            db.execute('DELETE FROM limits WHERE expires<=?', (now,))
            count = db.execute('''INSERT INTO limits VALUES(?,1,?) ON CONFLICT(bucket)
                DO UPDATE SET count=min(count+1,?) RETURNING count''', (digest(subject), now + period, maximum + 1)).fetchone()
            return count[0] <= maximum

    @staticmethod
    def _receipt(db, lead):
        row = db.execute('''SELECT id,fingerprint FROM tokens JOIN leads ON lead=id
                            WHERE token=?''', (lead['id'],)).fetchone()
        if row:
            if row['fingerprint'] != Store.fingerprint(lead):
                raise Conflict()
            return row['id']

    @staticmethod
    def fingerprint(lead):
        return digest({k: v for k, v in lead.items() if k not in ('id', 'source')})

    def receipt(self, lead):
        with self.transaction() as db:
            return self._receipt(db, lead)

    def record(self, lead):
        now = int(time.time())
        with self.transaction() as db:
            prior = self._receipt(db, lead)
            if prior:
                return prior
            key = self.fingerprint(lead)
            match = db.execute('SELECT id FROM leads WHERE fingerprint=? AND created>=?',
                               (key, now - 900)).fetchone()
            ref = match[0] if match else lead['id']
            if db.execute('SELECT count(*) FROM tokens').fetchone()[0] >= MAX_TOKENS:
                raise QueueFull()
            if not match:
                if (db.execute('SELECT count(*) FROM leads').fetchone()[0] >= MAX_LEADS
                        or db.execute('SELECT count(*) FROM leads WHERE created>?', (now-86400,)).fetchone()[0] >= MAX_DAILY):
                    raise QueueFull()
                db.execute('INSERT INTO leads VALUES (?,?,?,?)', (ref, json.dumps(lead), key, now))
                db.executemany('INSERT INTO jobs(lead,kind,due) VALUES(?,?,?)',
                               [(ref, kind, now) for kind in ('crm', 'staff', 'customer')])
            db.execute('INSERT INTO tokens VALUES(?,?)', (lead['id'], ref))
        return ref

    @staticmethod
    def _close(db, row, success, now):
        db.execute('UPDATE jobs SET status=?,lease=NULL WHERE lead=? AND kind=?',
                   ('done' if success else 'failed', row['lead'], row['kind']))
        if row['kind'] == 'crm' and not success:
            db.execute("INSERT OR IGNORE INTO jobs(lead,kind,due) VALUES(?,'admin',?)",
                       (row['lead'], now))

    def claim(self, channel):
        now = int(time.time())
        with self.transaction() as db:
            if db.execute("SELECT 1 FROM jobs WHERE (kind='crm')=? AND status='leased' AND due>? LIMIT 1",
                          (channel == 'crm', now)).fetchone():
                return {'available': False}
            for _ in range(32):
                row = db.execute("""SELECT j.*,l.payload,l.created FROM jobs j JOIN leads l ON l.id=j.lead
                  WHERE (kind='crm')=? AND status IN ('queued','leased') AND due<=?
                  ORDER BY due LIMIT 1""", (channel == 'crm', now)).fetchone()
                if not row:
                    return {'available': False}
                if row['attempts'] <= len(RETRY_AFTER):
                    break
                self._close(db, row, False, now)
            else:
                return {'available': False}
            lease = secrets.token_urlsafe(24)
            db.execute("""UPDATE jobs SET status='leased',attempts=attempts+1,lease=?,due=?
                       WHERE lead=? AND kind=?""", (lease, now + LEASE, row['lead'], row['kind']))
            lead = json.loads(row['payload'])
            job = {'available': True, 'id': row['lead'], 'lease': lease, 'kind': row['kind']}
            if channel == 'crm':
                job['payload'] = {**lead, 'received_at': row['created']}
            else:
                attempts = 0
                if row['kind'] == 'admin':
                    attempts = db.execute("SELECT attempts FROM jobs WHERE lead=? AND kind='crm'",
                                          (row['lead'],)).fetchone()[0]
                job.update(message(row['kind'], lead, attempts))
            return job

    def finish(self, lease, result):
        now = int(time.time())
        with self.transaction() as db:
            row = db.execute("SELECT * FROM jobs WHERE lease=? AND status='leased' AND due>?",
                             (lease, now)).fetchone()
            if not row:
                raise Conflict()
            if result == 'retry' and row['attempts'] <= len(RETRY_AFTER):
                db.execute("UPDATE jobs SET status='queued',lease=NULL,due=? WHERE lease=?",
                           (now + RETRY_AFTER[row['attempts'] - 1], lease))
            else:
                self._close(db, row, result == 'done', now)
        return {'processed': True}


class Conflict(Exception):
    pass


class QueueFull(Exception):
    pass
