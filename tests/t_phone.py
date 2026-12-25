"""📱 휴대폰 화면: 목록이 첫 화면에 보이는지 · 탭 7개가 한 줄에 다 보이는지 · 옆으로 넘치거나 글자가 잘리는 곳이 없는지 · 넓은 화면은 예전 배치 그대로인지"""
from common import *
DAY=864e5;ex=lambda d:time.strftime('%Y-%m-%d',time.localtime(time.time()+d*86400))
def pd():
    P={};L={}
    def add(i,n,q,d,**k):
        P[i]={'name':n,'gtin':'','mode':'scan','min':1,'noOrd':False,'unit':'','created':1,**k}
        if q:L['l'+i]={'pid':i,'exp':ex(d),'lot':'','qty':q}
    for i,(n,q,d) in enumerate([('아목시클라브정 375mg',4,400),('엔로플록사신정 50mg',2,210),('메트로니다졸정 250mg',0,0),('세파드록실캡슐 500mg',6,500),('독시사이클린정 100mg',1,25),('미르타자핀정 15mg',1,-12),('레보티록신나트륨정 0.1mg',1,140),('수크랄페이트현탁액 1g/15mL',6,28),('클로르헥시딘 세정제 500mL',3,820),('트라조돈정 50mg',4,440),('피모벤단정 5mg',3,390),('실리마린캡슐 140mg',2,95)]):add('d%02d'%i,n,q,d,spot=['T-2','L-1','W-3','B-2'][i%4])
    add('dp','가바펜틴캡슐 100mg',245,700,pill=True,per=100,unit='알',min=50);add('ds','소론도정 5mg',2,120,solo=True,chkDays=7);add('dl','락툴로오스시럽 1L',2,370,solo=True,lvl=True,pct=40,lvlMin=25)
    for i,(n,k,q,m) in enumerate([('BUN 슬라이드','NX700|BUN-PS',61,36),('CREA 슬라이드','NX700|CRE-PS',12,31),('fPL(고양이 췌장염) 키트','ANIKO|feline_fPL',6,4)]):add('k%d'%i,n,q,300,kit=True,unit='개',per=24,min=m,lis={k:1})
    add('kg','i-Smart 혈액가스·전해질 키트',143,200,kit=True,unit='개',per=100,min=100,packDays=21,openAt=now-9*DAY,lis={'ISMART|run':1});add('m0','파보',11,260,kit=True,unit='개',per=10,min=5,solo=True,chkDays=7,chk=now-9*DAY,alias='CPV Ag')
    add('c0','CBC Diluent(희석액)',2,500,ms='DILUENT',kit=True,unit='통',per=1,min=0,mk='BC2800|run',mt=now-20*DAY,mn=10,mq=3,mh={'h1':{'a':now-76*DAY,'b':now-20*DAY,'m':-160,'e':10,'q':4,'l':0}})
    for i,(n,g,q,m) in enumerate([('쿠아론 점안액','drop',3,2),('브로낙 점안액','drop',2,2),('오큐프록스 점안액','drop',9,10),('맥시트롤 점안액','drop',7,5),('잘라탄 점안액','cold',1,2),('포러스 안연고','oint',2,5)]):add('e%d'%i,n,q,200,eye=g,min=m,unit='병')
    return {'core':{'products':P,'lots':L,'kitunk':{'BC2800|run':{'n':58,'t':now},'NX700|LDH-PS':{'n':1,'t':now}},'rxunk':{'Rebamipide 100mg':{'n':3,'t':now}}},'logs':{}}
# 화면 밖으로 나간 것(옆으로 미는 칸 안은 빼고)과, 단추 안에서 잘린 글자
BAD="""()=>{const W=innerWidth,o=[],vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'},root=[...document.querySelectorAll('.sheet.on')].pop()||['nmBox','kcBox','rpBox'].map(i=>document.getElementById(i)).find(e=>!e.hidden)||document.body;
 const scr=e=>{for(let p=e.parentElement;p;p=p.parentElement)if(/auto|scroll/.test(getComputedStyle(p).overflowX)&&p.scrollWidth>p.clientWidth+1&&p.clientWidth<=W)return true;return false};
 root.querySelectorAll('*').forEach(e=>{if(!vis(e)||e.closest('.toast'))return;const r=e.getBoundingClientRect();if((r.right>W+1||r.left<-1)&&!scr(e))o.push('밖 '+(e.id||e.className||e.tagName)+' '+Math.round(r.left)+'~'+Math.round(r.right));if(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+1&&!e.closest('.cell'))o.push('잘림 '+e.textContent.slice(0,16))});
 if(document.documentElement.scrollWidth>W+1)o.push('옆으로 밀림');return [...new Set(o)].slice(0,6)}"""
R=lambda s:a.js("s=>{const r=document.querySelector(s).getBoundingClientRect();return {t:r.top,b:r.bottom,l:r.left,r:r.right,w:r.width,h:r.height}}",s)
def go(w,h,scan='0'):
    pg.set_viewport_size({'width':w,'height':h});a.js("v=>localStorage.setItem('exp-scan',v)",scan) if pg.url.startswith('http') else None;a.set(pd());a.open();a.js("()=>{window.__t.setMode('in');window.__t.setTab('list')}");pg.wait_for_timeout(120)
tab=lambda t:(pg.click(f'#tabs [data-t={t}]'),pg.wait_for_timeout(80))
off=lambda:a.js("()=>document.querySelectorAll('.sheet').forEach(s=>s.classList.remove('on'))")
start('in',pd())
for w,h in ((360,740),(320,640),(412,915)):
    go(w,h);n=f'{w}폭: '
    ck(n+'머리는 세 줄만(카메라가 가장 큰 단추)',R('header.top')['h']<190 and R('#camBtn')['w']>R('#photoBtn')['w'] and pg.is_hidden('#scanIn') and '카메라로 찍기' in tx('camBtn'),R('header.top'))
    ck('  약 목록이 첫 화면에 보임(알림 띠가 있어도)',R('#list .it')['t']<h*.68 and pg.is_visible('#kitUnk') and pg.is_visible('#rxUnk'),R('#list .it'))
    ck('  탭 7개가 한 줄에 다 보임',a.js("()=>[...document.querySelectorAll('#tabs button')].every(b=>{const r=b.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.height>=44&&b.scrollWidth<=b.clientWidth+1})") and pg.locator('#tabs button').all_inner_texts()[0]=='목록',pg.locator('#tabs button').all_inner_texts())
    bad={}
    for t in ('list','order','kit','eye','chk','map','log'):tab(t);x=a.js(BAD);bad.update({t:x} if x else {})
    tab('list');pg.locator('#list .it').nth(1).click();pg.wait_for_timeout(80);x=a.js(BAD);bad.update({'펼친 약':x} if x else {})
    tab('kit');pg.click('[data-kcgo]');pg.wait_for_timeout(80);x=a.js(BAD);bad.update({'재고조사':x} if x else {});pg.click('#kcX')
    a.ext('PATCH','core/products/c0',{'mn':-90});pg.wait_for_timeout(100);x=a.js(BAD);y=a.js("()=>{const b=[...document.querySelectorAll('.mkc .go button')];return b.length===4&&new Set(b.map(e=>Math.round(e.getBoundingClientRect().top))).size===1}");ck('  CBC 카드: 주문할 때 단추 네 개가 한 줄',y and not x and '지금 주문하세요' in tx('list'),(x,pg.locator('.mkc').inner_text()))
    pg.click('#list [data-mkgo]');pg.wait_for_timeout(80);x=a.js(BAD);y=a.js("()=>[...document.querySelectorAll('#mRows .mr')].map(r=>Math.round(r.getBoundingClientRect().height))");ck('  CBC 시작 창: 용액마다 한 줄',y and max(y)<60 and not x,(x,y));off();pg.click('[data-mkv]');pg.wait_for_timeout(80);x=a.js(BAD);bad.update({'CBC 기록':x} if x else {});a.js("()=>{document.getElementById('nmBox').hidden=true}")
    pg.click('#rpBtn')
    for t in ('drug','kit','rule'):pg.click(f'[data-rp={t}]');pg.wait_for_timeout(60);x=a.js(BAD);bad.update({'정리표 '+t:x} if x else {})
    pg.click('#rpX');tab('order');pg.click('#ordMk');x=a.js(BAD);bad.update({'주문서':x} if x else {});off()
    for nm,f in (('등록 창',"()=>window.__t.openP('d01',null)"),('키트 창',"()=>window.__t.openP('kg',null)"),('개수 창',"()=>window.__t.openCnt('dp')")):a.js(f);pg.wait_for_timeout(60);x=a.js(BAD);bad.update({nm:x} if x else {});off()
    pg.click('#toolBtn');x=a.js(BAD);bad.update({'설정':x} if x else {});pg.click('#toolBtn')
    ck('  어느 화면도 옆으로 넘치거나 단추 글자가 안 잘림',not bad,bad)
# --- 360 폭에서 쓰는 방법 ---
go(360,740);ck('낱말 중간에서 줄이 안 바뀜',a.js("()=>getComputedStyle(document.body).wordBreak")=='keep-all');ck('  0 은 흐리게',pg.get_attribute('#nCk','class')=='z' and pg.get_attribute('#nExp','class')!='z')
a.js("()=>scrollTo(0,700)");pg.wait_for_timeout(80);ck('내려도 탭이 위에 붙어 있음',abs(R('#tabs')['t'])<1);tab('kit');ck('  내려간 채 탭을 바꾸면 새 목록의 처음부터',abs(R('#tabs')['t'])<1 and 0<=R('#tools')['t']-R('#tabs')['b']<20,(R('#tabs'),R('#tools')))
tab('list');a.js("()=>scrollTo(0,0)");pg.locator('#list .it').nth(6).click();pg.wait_for_timeout(500);r=R('#list .op');ck('  아래쪽 약을 펼쳐도 카드가 탭에 안 가려짐',r['t']>=R('#tabs')['b']-1 and r['b']<=742,(r,R('#tabs')))
tab('list');a.js("()=>scrollTo(0,500)");pg.wait_for_timeout(60);a.js("()=>{document.getElementById('toast').classList.remove('on')}");a.js("()=>window.__t.openP('d03',null)");pg.click('#pOk');a.idle();pg.wait_for_timeout(100);ck('아래로 내려가 있으면 안내를 알림으로 보여 줌','저장됨' in tx('toastT') and a.js("()=>document.getElementById('toast').classList.contains('on')"),tx('toastT'))
tab('order');t=tx('list');ck('주문 탭: 줄마다 "주문 필요"를 또 붙이지 않음','주문 필요' not in t and '메트로니다졸정 250mg' in t,t[:200]);pg.click('#ordMk');r=R('#oRows input');ck('주문서: 체크 칸이 누르기 좋고 이름이 한 줄을 다 씀',r['w']>=20 and R('#oRows .odr label')['w']>300 and R('#oRows .odr label')['h']<30,(r,R('#oRows .odr label')))
off();tab('eye');ck('안약: 두 줄 배치 그대로, 이름이 안 잘림',a.js("()=>{const e=[...document.querySelectorAll('#list .ec')],r=e.map(x=>x.getBoundingClientRect());return Math.abs(r[0].top-r[1].top)<2&&r[1].left>r[0].right&&e.every(x=>{const n=x.querySelector('.en');return n.scrollWidth<=n.clientWidth+1&&n.getBoundingClientRect().height<=42})}"),pg.locator('#list .ec').first.inner_text())
a.js("()=>{scrollTo(0,0);window.__t.setMode('in')}");a.scan('0'+gtin('880643702313'),900);ck('새 약을 찍으면 위에 안내',on('pSheet') and '처음 들어온 약' in tx('msg'));a.js("()=>document.querySelector('#dpS').classList.remove('on')");pg.click('#pSheet [data-close]');ck('  창을 닫으면 안내도 사라져 빈 줄이 안 남음',pg.text_content('#msg')=='' and pg.is_hidden('#msg'),pg.text_content('#msg'))
go(360,740,'1');ck('리더기를 쓰는 휴대폰: 입력 칸이 맨 위에 나옴',pg.is_visible('#scanIn') and R('#scanForm')['t']<R('#camBtn')['t']);pg.click('#toolBtn');ck('  [번호 직접 적기]는 필요 없어서 안 나옴',pg.is_hidden('#numBtn') and pg.is_visible('#scBtn'));a.js("()=>localStorage.setItem('exp-scan','0')")
go(360,740);tab('kit');pg.click('[data-kcgo]');KF="()=>{const r=document.querySelector('#kcB .kr');return [...r.querySelectorAll('[data-kf],.kt,.kx')].map(e=>[e.dataset.kf||e.className.split(' ')[0],Math.round(e.getBoundingClientRect().top)])}";x=a.js(KF);ck('재고조사: 세는 칸 두 개와 합계가 윗줄, 나머지가 아랫줄',[k for k,_ in x]==['box','one','kt','per','kx','min'] and len({t for _,t in x[:3]})==1 and len({t for _,t in x[3:]})==1 and x[3][1]>x[0][1],x)
pg.locator('#kcB [data-kf=box]').first.fill('2');pg.keyboard.press('Enter');ck('  엔터를 누르면 바로 옆 칸(열린 박스)으로',a.js("()=>document.activeElement.dataset.kf")=='one');pg.set_viewport_size({'width':1000,'height':800});pg.wait_for_timeout(150);ck('  넓은 화면으로 바꾸면 시트와 같은 순서, 적던 숫자는 그대로',[k for k,_ in a.js(KF)]==['per','box','one','kx','min','kt'] and pg.locator('#kcB [data-kf=box]').first.input_value()=='2',a.js(KF));pg.click('#kcX')
# --- 넓은 화면은 예전 배치 ---
go(1000,800);t=pg.locator('#tabs button').all_inner_texts();ck('넓은 화면: 탭 이름·숫자 칸·입력 칸이 예전 그대로',t[0]=='약품 목록' and t[1]=='주문 필요' and t[2].startswith('검사 키트 (주문') and t[6]=='기록·취소' and '재고 확인 필요' in tx('band') and pg.is_visible('#scanIn') and '약 이름·영어명·위치 검색'==pg.get_attribute('#q','placeholder'),t)
ck('  이름·설정·정리표는 제목 옆',abs(R('.top h1')['t']-R('#meBtn')['t'])<20 and '설정·도구' in tx('toolBtn') and '정리표·규칙' in tx('rpBtn'));ck('  탭은 붙어 다니지 않고, 단추 글자도 그대로',a.js("()=>getComputedStyle(document.getElementById('tabs')).position")=='static' and tx('copyBtn')=='임박 목록 복사' and tx('manualBtn')=='바코드 없는 약 등록' and tx('camBtn')=='📷 카메라',(tx('copyBtn'),tx('camBtn')));tab('kit');ck('  키트 줄도 자세히','남은 61개' in tx('list') and '1박스 24개' in tx('list') and tx('ordMk')=='🧾 주문서 만들기')
x={}
for t in ('list','order','kit','eye','chk','map','log'):
    tab(t);y=a.js(BAD);x.update({t:y} if y else {})
ck('  넘치는 곳 없음',not x,x)
end()
