"""Optional interaction test. Run with Python Playwright and a local Chromium."""
from playwright.sync_api import sync_playwright
from contextlib import contextmanager
from pathlib import Path
import threading, os, re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from hashlib import sha256
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]/'dist'
class Local(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kw): super().__init__(*args, directory=str(ROOT), **kw)
    def log_message(self,*args): pass
@contextmanager
def site():
    with ThreadingHTTPServer(('127.0.0.1',0),Local) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try: yield "http://127.0.0.1:%d/"%server.server_port
        finally: server.shutdown();thread.join()
def check(w):
    p=browser.new_page(viewport={'width':w,'height':844},locale="zh-CN",accept_downloads=True)
    errors=[]
    p.set_default_timeout(4000)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('response',lambda r:errors.append(str(r.status)) if r.status>=400 else None)
    p.goto(origin)
    q=p.locator
    def read(k): return q('#'+k).text_content().strip()
    def setval(k,y):
        q('#'+k).evaluate('(e,y)=>{e.value=y;e.dispatchEvent(new Event("input"))}',str(y))
    assert p.locator('html').get_attribute('lang')=='en'
    assert q('meta[name="version"]').get_attribute('content')=='1.7'
    assert 'v1.7' in q('#hero .kicker').inner_text() and 'v1.7' in q('footer').inner_text()
    assert q('a[download][href*="v1.7.zip"]').count()==2
    assert q('section').count()==22 and q('section .take').count()==22
    assert q('.answer:visible').count()==0 and q('.slipanswer:visible').count()==0
    assert q('.quiz').count()==16
    q('[data-bill="0"]').click(); assert read('due')=='$40'
    q('#swap').click(); assert read('due')=='$30'
    if w<870:
        q('#menu').click(); assert q('#smallnav').is_visible()
        q('#smallnav a[href="#gain"]').click()
        assert not q('#smallnav').is_visible() and p.url.endswith('#gain')
    for i in range(q('.quiz').count()):
        box=q('.quiz').nth(i)
        buttons=box.locator("[data-pick]")
        correct=int(box.get_attribute('data-right'))
        assert not box.locator(".answer").is_visible()
        buttons.nth((correct+1)%buttons.count()).click()
        assert box.locator('.feedback').inner_text().startswith("The answer")
        assert box.locator(".answer").is_visible()
        buttons.nth(correct).click()
        assert box.locator('.feedback').inner_text().startswith("Exactly")
    assert q('.answer:visible').count()==16
    assert (read('gain0'),read('gain1'))==('$6.00','$2.40')
    assert read("trafficB")=='1/3'
    assert (read('reliefA'),read('reliefB'))==('$102','$107')
    assert (read("extraA"),read("extraB"))==('$32','$8')
    assert (read("daysA"),read("daysB"))==('240','$1,000')
    for y,z in [(55,('Voucher','Voucher')),(60,('Voucher','Voucher')),(65,('Cash','Voucher')),(70,('Cash','Voucher')),(71,('Cash','Cash'))]:
        setval('cash',y);assert (read('take0'),read('take1'))==z
    q('[data-seg=capacity] button').nth(1).click();assert read('charge1').endswith('2')
    q('[data-seg=expiry] button').nth(1).click();assert read('meal0')==read('meal1')
    q('#grid [data-x="0"][data-y="3"]').click();assert 'Short' in read('whyGrid')
    q('#grid [data-x="3"][data-y="2"]').click();assert 'filled' in read('whyGrid')
    for x,d in [(100,3),(60,2),(40,1)]:
        setval("amount",x);assert ('needs '+str(d)+' label') in read('whyCost')
    setval('traffic',-6);assert (read("trafficB"),read('trafficA'))==('5/3','West')
    setval('traffic',0);assert read('trafficB')=='0'
    setval('traffic',-1)
    for y,z in [(0,('Short $80','Short $10')),(10,('Short $70','Covered')),(80,('Covered','Covered'))]:
        setval('credit',y);assert (read('creditA'),read('creditB'))==z
    setval('credit',30)
    setval('relief',1);assert 'Shortfall' in read('reliefWhy')
    setval('relief',3);assert 'Shortfall' in read('reliefWhy')
    setval('relief',2)
    setval('extra',120);assert read('extraA')=='$40'
    setval('days',2);assert (read('daysA'),read('daysB'))==('0','−$200')
    assert read('accuracyA')=='$480' and read('accuracyB')=='$280'
    assert q('#answer-pending tbody tr').count()==4
    for r in range(50,101):
        setval('accuracy',r)
        expect=12*(r-50)-200
        assert read('accuracyB')==('−' if expect<0 else '')+'$'+str(abs(expect))
    setval('accuracy',90)
    for lang in ['en','zh']:
        q('#'+lang+'Btn').click()
        book='AI 货币：非交换货币理论' if lang=='zh' else 'AI Money: Noncommutative Monetary Theory'
        assert p.title()==book+' · Jia Tian · Wium.ai'
        assert q('meta[property="og:title"]').get_attribute('content')==book
        assert q('h1 > span:visible').count()==1 and q('#hero .tagline > span:visible').count()==1
        assert ''.join(q('h1').inner_text().split())==''.join(book.replace('：','').replace(':','').split())
        assert q('#hero .tagline').evaluate("n=>n.getBoundingClientRect().top>=document.querySelector('h1').getBoundingClientRect().bottom")
        if w in (390,1365) and os.getenv('WIUM_HERO_TEST'):
            p.evaluate("window.scrollTo(0,0)")
            p.screenshot(path=str(Path(os.environ['WIUM_HERO_TEST'])/(str(w)+lang+'.png')))
        assert q('h1').evaluate("h => h.scrollWidth <= h.clientWidth + 1")
        assert p.evaluate("parseFloat(getComputedStyle(document.querySelector('.tagline')).fontSize) < parseFloat(getComputedStyle(document.querySelector('h1')).fontSize)/3")
        p.evaluate("()=>document.querySelectorAll('details').forEach(e=>e.open=true)")
        p.wait_for_timeout(100)
        assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
        assert q('section .take [lang]:visible').count()==22
        assert not p.evaluate("""()=>Array.from(document.querySelectorAll('table,td,details,section input,.data,.formula,.options,.quiz,.result,.paper,.barfield')).filter(e=>e.offsetWidth&&e.scrollWidth>e.clientWidth+3).map(e=>e.closest('section')?.id)""")
        assert q('.solved').count()==16
        assert not ('□' in q('article').inner_text())
        assert not re.search('人民币|yuan|¥',q('article').inner_text())
        assert q('.paper a').count()==6 and q('a[download]').count()==14
        assert q('.readmap a[href*="pdf"]:visible').count()==10
        assert all((('-EN.pdf' if lang=='en' else '-ZH.pdf') in a.get_attribute('href')) for a in q('.readmap a[href*="pdf"]:visible').all())
        if lang=='zh':assert read('accuracyB')=='280 刀'
        if os.getenv('WIUM_QA_SHOTS') and w in (390,1365):
            for selector,desc in [('#downloads .bundle','files'),('#answer-pending','limit'),('#answer-ai-net','value')]:
                q(selector).first.evaluate("e=>e.scrollIntoView({block:'start'})")
                p.wait_for_timeout(80)
                p.screenshot(path=str(Path(os.environ['WIUM_QA_SHOTS'])/(str(w)+lang+desc+'.png')))
        if lang=='zh':
            assert read('due')=='30 刀' and read('extraA')=='40 刀' and read('daysB')=='−200 刀'
            assert read('trafficB')=='1/3'
            assert q('section .take').first.inner_text().startswith('这一节你可以带走的是')
        if os.getenv('WIUM_QA_SHOTS') and w in (390,1365):
            for selector,desc in [('#liquidity .barfig','line'),('#gain .heroformula','price'),('#diagnosis','data'),('#equity .matrix4','table'),('#symbols','symbols')]:
                q(selector).first.evaluate("e=>e.scrollIntoView({block:'start'})")
                p.wait_for_timeout(70)
                p.screenshot(path=str(Path(os.environ['WIUM_QA_SHOTS'])/(str(w)+lang+desc+'.png')))
    if w in [390,1365]:
        for a in q('a[download]').all():
            a.evaluate("el=>el.scrollIntoView({block:'center'})")
            p.wait_for_timeout(170)
            assert a.is_visible()
            try:
                with p.expect_download(timeout=10000) as dl:a.click()
            except Exception as err:raise AssertionError("Download "+a.get_attribute('href')) from err
            obj=dl.value
            f=ROOT/urlsplit(a.get_attribute('href')).path
            assert obj.suggested_filename==f.name
            assert sha256(f.read_bytes()).digest()==sha256(obj.path().read_bytes()).digest()
    p.goto(origin+'?lang=zh#gain')
    assert q('html').get_attribute('lang')=='zh-CN'
    q('#gain .options button').nth(2).click();setval('traffic',-5)
    q('#enBtn').click()
    assert 'lang=en' in p.url and p.url.endswith('#gain')
    assert read('trafficA')=='Tie' and q('#gain .answer').is_visible()
    p.goto(origin+'?lang=zh#symbols')
    assert q('#symbols details').get_attribute('open')!=None
    p.goto(origin+'?lang=zh#sharp')
    assert q('#field details').last.get_attribute('open')!=None
    assert not errors,errors
    print('PASS',w,'v1.7 EN and ZH, original book titles, 22 sections, receipt + 16 guesses, legibility, controls, state, URLs'+(', six individual, two ZIP and six archive downloads byte-checked' if w in [390,1365] else ''),flush=True)
    p.close()
if __name__=='__main__':
    if not __debug__: raise RuntimeError("Run without Python optimization.")
    with site() as origin, sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_BIN') or None)
        for w in [390,1365,320,768,900,1024,1440]: check(w)
        browser.close()
