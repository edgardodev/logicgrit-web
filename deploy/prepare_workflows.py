"""Produce inactive, credential-free imports for self-hosted n8n Community."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]

def prepare(crm_origin, mail_from, mail_sales, mail_admin, output):
    u=urlsplit(crm_origin)
    if u.scheme!='https' or not u.hostname or u.username or u.password or u.path or u.query or u.fragment:
        raise ValueError('CRM must be an HTTPS origin without trailing slash')
    emails=[mail_from,mail_sales,mail_admin]
    if any(not re.fullmatch(r"[A-Za-z0-9_.+%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}", address) for address in emails):
        raise ValueError('Use email addresses without display names')
    output.mkdir(parents=True,exist_ok=True)
    for name in ('02-crm.json', '03-notificaciones.json'):
        source = ROOT/'fase3/integracion'/name
        flow=json.loads(source.read_text())
        for node in flow['nodes']:
            p=node['parameters']
            if 'url' in p:
                p['url']=p['url'].replace('={{ $vars.LG_STORAGE_ORIGIN }}','http://lg-storage:8080').replace('={{ $vars.LG_CRM_URL }}',crm_origin)
            if 'fromEmail' in p: p['fromEmail']=mail_from
            if 'toEmail' in p:
                p['toEmail']=p['toEmail'].replace('$vars.LG_MAIL_SALES',json.dumps(mail_sales)).replace('$vars.LG_MAIL_ADMIN',json.dumps(mail_admin))
        flow['active']=False
        result=json.dumps(flow,ensure_ascii=False,indent=2)
        if '$vars.' in result: raise ValueError('Unresolved project variable')
        (output/source.name).write_text(result+'\n')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--crm-origin',required=True)
    parser.add_argument('--mail-from',required=True)
    parser.add_argument('--mail-sales',required=True)
    parser.add_argument('--mail-admin',required=True)
    parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args()
    prepare(a.crm_origin,a.mail_from,a.mail_sales,a.mail_admin,a.output)
