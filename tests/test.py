"""Browsertest af Anmelder-værksted. Kræver Python-pakken playwright og Chrome. Kør: python3 tests/test.py"""
from playwright.sync_api import sync_playwright
import tempfile,pathlib
APP=(pathlib.Path(__file__).parent.parent/'index.html').as_uri(); O=tempfile.mkdtemp()+'/'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); c=b.new_context(viewport={'width':1300,'height':950}); g=c.new_page(); err=[]
    g.on('pageerror',lambda e:err.append(str(e))); g.on('console',lambda m:m.type=='error' and err.append(m.text))
    def gem(e,n):
        with g.expect_download() as d: g.click(f'[data-gem={e}]')
        d.value.save_as(O+n)
    K=lambda:g.evaluate('s.punkter.map(q=>q.k)')
    g.goto(APP); g.screenshot(path=O+'tom.png'); assert g.is_disabled('#export')
    # én anmeldelse: karakter i panelet og i grafikken, også 0 og halve
    g.fill('[data-p=n]','Café Opdigtet'); g.click('[data-kar="4"]'); assert K()==[4] and '4 af 6' in g.inner_text('#paper')
    g.click('#paper [data-k="2"]'); assert K()==[2]; g.click('#paper [data-k="1"]'); g.click('#paper [data-k="1"]'); assert K()==[0] and '0 af 6' in g.inner_text('#paper')
    g.check('[data-s=halve]'); g.click('[data-kar="3"]'); g.click('[data-kar=halv]'); assert K()==[3.5] and '3,5 af 6' in g.inner_text('#paper')
    g.click('#hoved'); g.screenshot(path=O+'symboler.png'); g.click('#hovedvalg [data-ikon=bestik]'); g.screenshot(path=O+'en.png')
    for e in ['png','pdf','svg']: gem(e,'en.'+e)
    # halve slås fra: karakteren fjernes og kan fortrydes
    g.uncheck('[data-s=halve]'); assert K()==[None] and g.is_visible('#msg'); g.click('#undo'); assert K()==[3.5]
    # skift af skala regner ikke om og fjerner det, der ikke findes
    g.click('[data-skala="10"]'); assert K()==[3.5]; g.click('[data-kar="9"]'); g.click('[data-skala="5"]'); assert K()==[None]; g.click('#undo'); assert K()==[9] and g.evaluate('s.skala')==10
    # eksempel i alle skalaer og former
    g.click('#reset'); g.click('#eks'); assert K()==[5,4,3,1]; g.check('[data-s=plads]'); g.screenshot(path=O+'lodret.png'); gem('json','p.json'); gem('png','lodret.png2.png')
    g.click('[data-r=vandret]'); g.screenshot(path=O+'vandret.png')
    for e in ['png','pdf','html']: gem(e,'vandret.'+e)
    g.click('#export'); codes=[]
    for i in '0123': g.select_option('#format',i); codes.append(g.input_value('#code'))
    g.click('#copy'); g.wait_for_timeout(200); g.screenshot(path=O+'modal.png'); g.click('#close'); assert '<script' not in ''.join(codes)
    open(O+'embed.html','w').write('<!doctype html><meta charset="utf-8"><body style="margin:0">'+codes[0])
    h=c.new_page()
    for w in (375,598,700,900):
        h.set_viewport_size({'width':w,'height':1200}); h.goto(pathlib.Path(O,'embed.html').as_uri()); h.wait_for_timeout(200); f=h.frames[1]
        d=f.evaluate('[document.documentElement.scrollHeight,innerHeight,[...document.querySelectorAll("body>div>svg")].findIndex(e=>getComputedStyle(e).display!=="none")]'); print(w,d)
        assert abs(d[0]-d[1])<=2 and d[2]==(1 if w<600 else 0),(w,d)
        if w in(375,900): h.screenshot(path=O+f'embed{w}.png')
    h.close()
    # kun én kan være fremhævet, også i en åbnet fil
    S='s.punkter.map(q=>q.stor)'; g.check('#punkter>li[data-n="2"] [data-p=stor]'); assert g.evaluate(S)==[False,False,True,False] and g.locator('[data-p=stor]:checked').count()==1 and g.evaluate("tegnAlt().t.split('Bedst i test<').length")==2
    g.uncheck('#punkter>li[data-n="2"] [data-p=stor]'); assert not any(g.evaluate(S)); g.check('#punkter>li[data-n="0"] [data-p=stor]')
    assert g.evaluate("tjek({v:1,punkter:[{},{stor:true},{stor:true}]}).punkter.map(q=>q.stor)")==[False,True,False]
    # placering med delt plads og sortering
    g.evaluate("()=>{[3,5,null,5].forEach((k,i)=>s.punkter[i].k=k);færdig()}"); assert g.evaluate('s.punkter.map(placering)')==[3,1,None,1]
    N="[...document.querySelectorAll('#paper [data-i]')].map(e=>+e.dataset.i)"; assert g.evaluate(N)==[1,3,0,2] and K()==[3,5,None,5] and g.locator('[data-a=op]').count()==0
    g.click('#paper [data-i="0"] [data-k="6"]'); assert K()[0]==6 and g.evaluate(N)==[0,1,3,2]; g.click('#undo')
    g.uncheck('[data-s=plads]'); assert g.evaluate(N)==[0,1,2,3] and g.locator('[data-a=op]').count()==4; g.check('[data-s=plads]')
    A=g.evaluate('alt()'); assert A.index('Købmandens')<A.index('Bagerens'); g.click('#sorter'); assert K()==[5,5,3,None]
    assert 'Ikke bedømt' in g.evaluate('tegnAlt().t')
    # indsæt fra tekst
    L=g.evaluate("t=>læs(t)","Bagerens gløgg: 5: Rund.\nKiosk: 2\nSød og tynd.\n\nHotel: 5 minutter fra stationen\nA – 4 af 6\nB: 4 af 5\nC: 8\nD: 2,5\nPris\tKarakter\nE\t3\tGod")
    assert [(q['n'],q['k'],q['t']) for q in L['p']][:3]==[('Bagerens gløgg',5,'Rund.'),('Kiosk',2,'Sød og tynd.'),('Hotel: 5 minutter fra stationen',None,'')] and L['fejl']==2 and L['halv'] and L['p'][-1]['k']==3,L
    # intet løber ud over kanten, og alle symboler virker i alle former og filer
    for sk in (5,6,10):
        g.evaluate("sk=>{s.skala=sk;s.halve=true;s.punkter=Object.keys(IKON).slice(sk===10?28:0).slice(0,30).map((k,i)=>({n:'Speciallægepraksisplanlægningsstabilisering '+IKON[k][0],k:i%(2*sk+1)/2,u:'Pris: 1.000 kroner i Næstved',t:'En lang omtale, der fylder mere end en enkelt linje i grafikken.',i:k,stor:i%7===0}));s.raekke='5';s.maerkat='Redaktionens store favorit her';s.kilde='Kilde: Fødevarestyrelsen & Næstved Kommune';sync();commit()}",sk)
        for fo in ['smal','bred','vandret']:
            bad=g.evaluate("""fo=>{let d=document.createElement('div');d.style.width=FORM[fo].w+'px';d.innerHTML=tegnAlt(fo).t;document.body.append(d);let w=FORM[fo].w,o=d.getBoundingClientRect(),H=o.height;
            let r=[...d.querySelectorAll('svg>text,svg>g>text,svg>g>g')].filter(t=>{let b=t.getBoundingClientRect(),x=b.x-o.x;return x<38||x+b.width>w-38||b.y-o.y+b.height>H}).map(t=>t.textContent||t.outerHTML.slice(0,90));d.remove();return r}""",fo); assert not bad,(sk,fo,bad[:4])
        gem('pdf',f'alle{sk}.pdf'); gem('png',f'alle{sk}.png')
    g.reload(); assert len(g.evaluate('s.punkter'))==30
    g.set_input_files('#file',O+'p.json'); g.wait_for_timeout(200); assert K()==[5,4,3,1] and g.evaluate('s.plads&&s.punkter[0].stor')
    assert g.evaluate("tjek({v:1,skala:6,ikon:'__proto__',punkter:[{k:9},{k:2.5},{k:'3'},{k:4,i:'<b>'}]}).punkter.map(q=>q.k)")==[None,None,None,4]
    m=b.new_page(viewport={'width':375,'height':800}); m.goto(APP); m.click('#eks'); m.screenshot(path=O+'mobilapp.png',full_page=True); assert m.evaluate('document.documentElement.scrollWidth')<=375
    # en gammel fane i browseren må ikke skrive oven i en nyere
    q=b.new_context(); a1=q.new_page(); a1.goto(APP); a1.fill('[data-s=title]','Gammel'); a1.wait_for_timeout(700); a2=q.new_page(); a2.goto(APP); a1.fill('[data-s=title]','Nyeste'); a1.wait_for_timeout(700); a2.close(run_before_unload=True); a1.wait_for_timeout(300); assert a1.evaluate("Object.values(localStorage).some(v=>v.includes('Nyeste'))"); q.close()
    # intet bliver skåret af lige omkring skiftet til den smalle udgave
    q=b.new_page(); q.goto(APP); q.click('#eks'); K=q.evaluate("(()=>{$('format').value='0';prepare();return $('code').value})()"); q.set_content('<body style="margin:0">'+K)
    for w in (598,599,600): q.set_viewport_size({'width':w,'height':900}); q.wait_for_timeout(200); d=q.frames[1].evaluate('[document.documentElement.scrollHeight,innerHeight]'); assert d[0]-d[1]<=2,(w,d)
    q.close()
    assert not err,err; b.close(); print('Alle test bestået. Filer:',O)
