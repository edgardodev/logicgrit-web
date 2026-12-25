"""Optional Playwright smoke suite for the isolated trial service."""
import os
from pathlib import Path
import sys
import uuid
from playwright.sync_api import sync_playwright

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pages import PAGES, route

base=os.getenv('TEST_ORIGIN','http://127.0.0.1:3000')
if not base.startswith(('http://127.0.0.1:', 'http://localhost:')):
    raise ValueError('Run only against the local test server')
errors=[]


def watch(page):
    page.set_default_timeout(5500)
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('request', lambda request:errors.append(request.url) if not request.url.startswith(base+'/') else None)
    page.on('response', lambda response:errors.append(response.url) if response.status>=400 and not response.url.endswith('/api/requests') else None)


def commercial(t,lang):
    t.goto(base+route('n8n',lang)+'?utm_source=review&utm_campaign=Prueba&utm_term=review&private=hidden')
    form=t.locator('form[data-test=true]')
    assert form.count()==1
    def field(name):
        return form.locator('[name='+name+']')
    assert field('service').input_value()=='n8n'
    send=form.locator('[type=submit]')
    send.click()
    assert field('name').evaluate('el=>!el.validity.valid')
    field('name').fill('Alex Test')
    field('goal').fill('Workflow '+str(uuid.uuid4())+' <b>test</b>')
    field('email').fill(f'alex-{uuid.uuid4()}@company.invalid')
    field('consent').check()
    form.locator('summary').click()
    field('company').fill('Test organization')
    field('country').fill('Canada')
    field('phone').fill('123')
    send.click()
    assert not field('phone').evaluate('e=>e.validity.valid')
    field('phone').fill('+1 202 555 0143')
    field('budget').fill('3900')
    send.click()
    assert not field('currency').evaluate('e=>e.validity.valid')
    field('currency').fill('cad')
    field('timeline').fill('Q3')
    with t.expect_response('**/api/requests') as got:
        send.click()
    r=got.value
    assert r.status==201,(r.status,r.text())
    assert r.json()['stored'] and r.json()['test']
    payload=r.request.post_data_json
    assert payload['source'].get('utm_source')=='review' and 'private' not in payload['source']
    assert payload['currency']=='CAD' and payload['language']==lang
    t.get_by_text(r.json()['id'],exact=False).wait_for()
    assert not field('goal').input_value() and not field('consent').is_checked()
    # A 200 response without a receipt must never produce a success message.
    t.route('**/api/requests', lambda r:r.fulfill(status=200,json={'ok':True}))
    field('name').fill('Example')
    field('email').fill('demo@example.org')
    field('goal').fill('No receipt')
    field('consent').check()
    send.click()
    t.get_by_text('No pudimos confirmar' if lang=='es' else 'We could not confirm',exact=False).wait_for()
    assert field('goal').input_value()=='No receipt'
    t.unroute('**/api/requests')


def controls(t,lang,w):
    t.goto(base+route(None,lang))
    if w<901:
        t.locator('.lg-toggle').click()
        assert t.locator('#lg-nav').is_visible()
        t.keyboard.press('Escape')
        assert t.locator('.lg-toggle:focus').count()
    assert t.evaluate('document.getAnimations().length')==0
    assert t.locator('#service-web .brand-shape').count()==1
    assert t.locator('#service-web .svc-features li').count()==3
    assert t.locator('.svc-visual small').count()==0
    assert t.locator('.svc-visual text').filter(has_text='n8n').count()==0
    assert t.get_by_text('Simulación' if lang=='es' else 'Simulation',exact=False).count()==0
    nodes=t.locator('.orb-node')
    assert nodes.count()==6
    assert nodes.nth(1).inner_text()==('Correo' if lang=='es' else 'Email')
    assert t.locator('.orb-demo button, .orb-controls, .orb-kicker, .auto-caption').count()==0
    assert t.locator('#orb-status li:visible').count()==6
    for i,key in enumerate(['support','sales','supplier-email','documents','payments','orders','appointments','sync','software']):
        if w>975:
            t.locator('.lab-menu button').nth(i).click()
        else:
            t.locator('.lab-picker').select_option('demo-'+key)
        panel=t.locator('.lab-panel:visible')
        assert panel.get_attribute('id')=='demo-'+key
        for v in (0,1):
            panel.locator('.lab-options button').nth(v).click()
            assert panel.locator('.lab-waiting').count()==2
            if key=='supplier-email':
                assert ('F-204' if v==0 else ('OC-032' if lang=='es' else 'PO-032')) in panel.locator('.lab-station').first.inner_text()
            for index in [0,1,2]:
                t.locator('.lab-seek button').nth(index).click()
                assert 'lab-active' in panel.locator('.lab-station').nth(index).get_attribute('class')
    for a in t.locator('a[data-interest]').all():
        a.click()
        assert t.locator('[name=interest]').input_value()==a.get_attribute('data-interest')
        if a.get_attribute('data-service'):
            assert t.locator('[name=service]').input_value()==a.get_attribute('data-service')
    assert t.locator('.auto-catalog-grid a').count()==9
    for a in t.locator('.auto-catalog-grid a, .svc-links [href^="#demo"]').all():
        a.click()
        t.locator(a.get_attribute('href')).wait_for()
    for q in t.locator('.questions summary').all():
        q.click()
        assert q.evaluate('s=>s.parentElement.open')
    assert t.locator('.lg-direct a[href^="mailto:"]').count()==1
    assert t.locator('.lg-direct a[href^="https://wa.me/"]').count()==1


with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None)
    for w in (1440,768,390):
        for lang in ('es','en'):
            other='en' if lang=='es' else 'es'
            t=b.new_page(viewport={'width':w,'height':900},reduced_motion='reduce')
            watch(t)
            controls(t,lang,w)
            commercial(t,lang)
            t.locator(f'[data-lang={other}]').click()
            t.wait_for_url(base+route('n8n',other))
            for key in PAGES:
                t.goto(base+route(key,lang))
                assert t.locator(f'[data-lang={other}]').get_attribute('href')==route(key,other)
                assert t.locator('[name=service]').input_value()==key
                assert t.locator('.svc-visual small').count()==0
                assert t.locator('.svc-visual text').filter(has_text='n8n').count()==0
                assert t.locator('html').get_attribute('lang')==lang
                assert t.locator('#lg-nav a').first.get_attribute('href')==route(None,lang)+'#automatizacion'
                for width in ([320,390,768,900,1024,1440] if w==1440 else [w]):
                    t.set_viewport_size({'width':width,'height':900})
                    assert t.evaluate('document.documentElement.scrollWidth')==width,(width,lang,key)
            print(lang,w,'form, links, navigation and controls OK',flush=True)
            t.close()
    for lang in ('es','en'):
        t=b.new_page(viewport={'width':1440,'height':900},reduced_motion='no-preference')
        watch(t)
        t.goto(base+route(None,lang))
        t.locator('.orb-demo').scroll_into_view_if_needed()
        t.mouse.move(0,0)
        t.locator('.orb-running').wait_for()
        t.locator('#orb-status li').nth(1).wait_for(state='visible',timeout=9000)
        assert t.locator('.orb-node').nth(1).evaluate("el=>el.classList.contains('active')")
        assert t.locator('.orb-signal path').nth(1).evaluate("el=>el.classList.contains('active')")
        assert t.locator('#orb-status li:visible').count()==1
        t.close()
    t=b.new_page(java_script_enabled=False)
    watch(t)
    for lang in ('es','en'):
        t.goto(base+route(None,lang))
        assert t.locator('.lab-case summary').count()==9
        assert t.locator('.svc-item').count()==7
        assert t.locator('form button').is_disabled()
    t.close()
    assert not errors,errors
    print('No external requests or unexpected failed responses')
