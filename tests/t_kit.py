"""📋 키트 재고조사: 한 화면에서 적기 · 자동/직접 나누기 · 정기 확인 · 빠진 칸 · 시트에서 가져오기 · 다른 기기와 맞추기 · QR 스티커"""
from common import *
DAY=864e5
MD=lambda t:f"{time.localtime(t/1000).tm_mon}/{time.localtime(t/1000).tm_mday}"
def kd(**x):
    d=data();c=d['core'];P=c['products'];L=c['lots'];P['pKit'].update({'cq':5,'ci':0});P.update(x.get('P',{}));L.update(x.get('L',{}));c.update(x.get('c',{}));return d
def row(n):return pg.locator('#kcB .kr',has=pg.locator('.kn b',has_text=re.compile('^'+re.escape(n)+'$')))
def fill(n,**k):
    for f,v in k.items():row(n).locator(f'[data-kf={f}]').fill(str(v))
import re
def opn(d=None,m='in'):
    start(m,d or kd());a.js("()=>window.__t.setTab('kit')");pg.wait_for_timeout(100);pg.click('[data-kcgo]');pg.wait_for_timeout(100)
prod=lambda n:next((v for v in C()['products'].values() if v['name']==n),None)
pid=lambda n:next((k for k,v in C()['products'].items() if v['name']==n),None)
qty=lambda n:sum(l['qty'] for l in C()['lots'].values() if l['pid']==pid(n))
def save():pg.click('#kcOk');a.idle(9000)
# --- 열기 ---
opn();t=tx('kcB');ck('키트 탭 단추 → 재고조사 화면',pg.is_visible('#kcBox') and '저절로 빠지는 키트 30종' in t.replace('\n',' ') and '직접 세는 키트 28종' in t.replace('\n',' '),t[:600])
ck('  장비별로 묶임, 시트와 같은 이름',all(x in t for x in ('혈청화학 · NX700','혈액가스 · i-Smart','CBC · BC-2800','호르몬 · AU10V','신속 키트 · AniKo','Na·K·Cl','코르티솔','파보·코로나 콤보','눈물량 검사')))
ck('  이미 있는 키트는 지금 개수가 회색으로, 한 박스 수·주문 기준은 채워짐',row('BUN 슬라이드').locator('[data-kf=per]').input_value()=='24' and row('BUN 슬라이드').locator('[data-kf=min]').input_value()=='10' and row('BUN 슬라이드').locator('[data-kf=one]').get_attribute('placeholder')=='5' and '지금 5개' in row('BUN 슬라이드').inner_text())
ck('  새 키트의 주문 기준은 가장 바쁜 한 주 사용량',row('CREA').locator('[data-kf=min]').input_value()=='31' and row('i-Smart 혈액가스·전해질').locator('[data-kf=per]').input_value()=='100')
ck('  아무것도 안 적으면 저장 단추가 없음',pg.is_hidden('#kcF'));a.idle();ck('  열기만 해서는 아무것도 저장 안 함',not [l for l in a.log() if l['m']!='GET'],a.log())
# --- 적고 저장 ---
fill('BUN 슬라이드',box=3,one=7);ck('적는 대로 개수가 계산됨(24×3+7)','79개' in row('BUN 슬라이드').inner_text() and '적은 키트 1종' in tx('kcF'),row('BUN 슬라이드').inner_text())
fill('CREA',per=50,box=2,one=10,exp='2912');ck('  기한은 2912처럼 네 자리로(그 달 말일)','29.12' in row('CREA').inner_text() and '110개' in row('CREA').inner_text(),row('CREA').inner_text())
fill('파보',per=10,box=1,one=3,exp='291115',min=5);fill('4Dx',box=0,one=0);fill('ALP',per=50,box=0,one=0)
pg.click('[data-kcd="14"]');ck('  며칠마다 셀지 골라도 적은 숫자는 그대로',row('파보').locator('[data-kf=one]').input_value()=='3' and '적은 키트 5종' in tx('kcF'),tx('kcF'))
save();c=C();p=prod('CREA 슬라이드');ck('저장: 검사와 연결된 키트로 등록',p and p['kit'] and p['per']==50 and p['min']==31 and p['noOrd'] is False and p['lis']=={'NX700|CRE-PS':1} and 'solo' not in p,p)
l=[x for x in c['lots'].values() if x['pid']==pid('CREA 슬라이드')];ck('  개수·기한',len(l)==1 and l[0]['qty']==110 and l[0]['exp']=='2029-12-31',l);ck('  있던 키트는 개수만 맞춤(79개), 다른 칸은 그대로',qty('BUN 슬라이드')==79 and c['products']['pKit']['per']==24 and c['products']['pKit']['min']==10 and c['products']['pKit']['cq']==79,c['products']['pKit'])
p=prod('파보');ck('직접 세는 키트: 14일마다 정기 확인, 검사 연결 없음',p and p['solo'] is True and p['chkDays']==14 and 'lis' not in p and p['per']==10 and p['min']==5 and p['alias']=='CPV Ag' and qty('파보')==13 and p['chk']>now-1000,p)
ck('  0개로 적은 것도 등록(재고 없음)',prod('4Dx') and qty('4Dx')==0 and qty('ALP 슬라이드')==0 and a.js("n=>window.__t.stat(n).need",pid('ALP 슬라이드')),prod('4Dx'));ck('  주문 기준을 비워 둔 것은 알림 없음',prod('4Dx')['noOrd'] is True and not a.js("n=>window.__t.stat(n).need",pid('4Dx')))
ck('  안 적은 키트는 안 생김',len([1 for v in c['products'].values() if v.get('kit')])==5,[v['name'] for v in c['products'].values() if v.get('kit')]);ck('  저장한 뒤 칸이 비고, 지금 개수가 바뀜',pg.is_hidden('#kcF') and '지금 79개' in row('BUN 슬라이드').inner_text() and '오늘 센 것 5종' in tx('kcDone') and '5종을 저장' in tx('toastT'),(tx('kcDone'),tx('toastT')))
ck('  순서가 안 바뀜(BUN 다음이 CREA)',[x.split('\n')[0] for x in pg.locator('#kcB .kr').all_inner_texts()[:3]]==['BUN 슬라이드','CREA 슬라이드','ALP 슬라이드'],pg.locator('#kcB .kn b').all_inner_texts()[:4])
ck('  기록에 실사 조정으로 남아 취소할 수 있음',sorted(g['type'] for g in a.get()['logs'].values())==['adj']*3,a.get()['logs'])
# --- 있던 키트를 다시 셀 때 ---
fill('CREA 슬라이드',one=9);ck('열린 박스만 고치면 안 뜯은 박스는 회색 숫자(2) 그대로 계산','109개' in row('CREA 슬라이드').inner_text(),row('CREA 슬라이드').inner_text());fill('BUN 슬라이드',box=2);ck('  안 뜯은 박스만 고쳐도 마찬가지(24×2+7)','55개' in row('BUN 슬라이드').inner_text(),row('BUN 슬라이드').inner_text());save();ck('  저장',qty('CREA 슬라이드')==109 and qty('BUN 슬라이드')==55 and C()['products'][pid('CREA 슬라이드')]['min']==31)
fill('CREA 슬라이드',min='');save();ck('  주문 기준만 지우면 알림만 꺼지고 개수는 그대로',prod('CREA 슬라이드')['noOrd'] is True and qty('CREA 슬라이드')==109,prod('CREA 슬라이드'));fill('CREA 슬라이드',min=31);fill('BUN 슬라이드',box=3);save();ck('  다시 켜기',prod('CREA 슬라이드')['noOrd'] is False and prod('CREA 슬라이드')['min']==31 and qty('BUN 슬라이드')==79)
# --- 키트 탭 ---
pg.click('#kcX');t=tx('list').replace('\n',' ');ck('키트 탭: 저절로 빠지는 것과 직접 세는 것이 나뉨','저절로 빠져요 3종' in t and '직접 세요 2종' in t and '14일마다 · 오늘 확인' in t and t.index('저절로 빠져요 3종')<t.index('BUN')<t.index('직접 세요 2종')<t.index('파보'),t[:900])
ck('  다 쓰면 주문 / 기준 없음도 구분','5개 이하면 주문' in t and '주문 기준 없음' in t)
# --- 서버 PC가 빼면 바로 ---
k=pid('BUN 슬라이드');pg.click('[data-kcgo]');a.ext('PATCH','core/lots/l3',{'qty':{'.sv':{'increment':-1}}});pg.wait_for_timeout(250);ck('검사로 하나 빠지면 적는 중에도 바로 보임','지금 78개' in row('BUN 슬라이드').inner_text(),row('BUN 슬라이드').inner_text())
fill('GGT',box=1);row('GGT').locator('[data-kf=box]').focus();a.ext('PUT','core/products/pX',{'name':'TG 슬라이드','kit':True,'per':50,'unit':'개','min':10,'noOrd':False,'lis':{'NX700|TG-PS':1}});pg.wait_for_timeout(250);ck('  다른 기기가 키트를 만들어도 적던 칸과 커서는 그대로',a.js("()=>document.activeElement.dataset.kf")=='box' and row('GGT').locator('[data-kf=box]').input_value()=='1')
fill('TG',per=50,box=2,one=0,exp='2912');save();ck('  같은 키트를 둘이 세어도 두 번 안 생김',len([1 for v in C()['products'].values() if 'NX700|TG-PS' in v.get('lis',{})])==1 and qty('TG 슬라이드')==100,[v['name'] for v in C()['products'].values()])
# --- 빠진 칸 ---
ck('빠진 칸이 있는 줄은 저장 안 하고 알려 줌','1박스에 몇 개' in row('GGT').inner_text() and row('GGT').locator('[data-kno]').count()==0 and not prod('GGT 슬라이드') and '1종은 빠진 칸' in tx('toastT'),(row('GGT').inner_text(),tx('toastT')))
fill('GGT',per=24);ck('  채우면 다음 빠진 칸을 알려 줌','기한을 적어' in row('GGT').inner_text(),row('GGT').inner_text());fill('GGT',exp='2513');ck('  없는 달','기한을 다시 봐' in row('GGT').inner_text());fill('GGT',exp='2501');ck('  지난 기한','지난 기한' in row('GGT').inner_text());fill('GGT',exp='2912');ck('  다 채우면 오류가 사라짐','기한을' not in row('GGT').inner_text() and '24개' in row('GGT').inner_text(),row('GGT').inner_text());save();ck('  저장됨',qty('GGT 슬라이드')==24)
fill('피부·귀 도말·FNA',one=70);save();row('피부·귀 도말·FNA').locator('[data-kno]').click();save();l=[x for x in C()['lots'].values() if x['pid']==pid('피부·귀 도말·FNA')];ck('기한이 없는 물건',len(l)==1 and l[0]['exp']=='2099-12-31' and l[0]['qty']==70,l);pg.click('#kcX');t=tx('list');ck('  "없음"으로 보임','기한 없음' in t and '99.12' not in t,t[-400:])
# --- 등록된 것만 보기 ---
pg.click('[data-kcgo]');pg.click('[data-kcr="1"]');n=pg.locator('#kcB .kn b').all_inner_texts();ck('두 번째부터는 등록된 것만 보고 셀 수 있음',len(n)==len([1 for v in C()['products'].values() if v.get('kit')]) and '코로나' not in n and '파보' in n,n);pg.click('[data-kcr=""]');ck('  다시 전체',pg.locator('#kcB .kr').count()>50);pg.click('#kcX')
# --- 혈액가스 ---
opn();o=now-3*DAY;fill('i-Smart 혈액가스·전해질',box=1,one=40,exp='2912',od=MD(o));save();p=prod('i-Smart 혈액가스·전해질 키트');ck('혈액가스: 21일 팩, 연 날짜부터',p and p['packDays']==21 and abs(p['openAt']-o)<DAY and p['per']==100 and p['min']==100 and qty('i-Smart 혈액가스·전해질 키트')==140,p);pg.click('#kcX');x=time.localtime(o/1000);x=int((time.time()-time.mktime((x.tm_year,x.tm_mon,x.tm_mday,12,0,0,0,0,-1)))//86400)+1;ck('  키트 탭에 열린 팩 며칠째(적은 날 낮 12시부터 셈)',x in (3,4) and f'열린 팩 {x}일째/21일 · 열린 팩 남은 40개' in tx('list'),tx('list')[:500])
# --- 적다 말기 ---
opn();fill('CREA',per=50,box=2);pg.wait_for_timeout(350);pg.click('#kcX');ck('저장 안 하고 닫으면 알려 줌','1종은 아직 저장하지 않았어요' in tx('toastT'));a.open();a.js("()=>window.__t.setTab('kit')");pg.wait_for_timeout(100);pg.click('[data-kcgo]');ck('  새로고침해도 적던 숫자가 남아 있음',row('CREA').locator('[data-kf=box]').input_value()=='2' and '아까 적다 만' in tx('kcB') and len(C()['products'])==5)
# --- 인터넷이 느릴 때 ---
a.cfg(resp=300);fill('ALP',per=50,box=1,one=0,exp='2912');pg.click('#kcOk');pg.wait_for_timeout(100);ck('저장을 보내는 동안 남은 건수를 보여 줌','저장하는 중' in tx('kcDone') and '남았어요' in tx('kcDone'),tx('kcDone'));a.cfg();a.idle(9000);ck('  다 보내면 사라짐','저장하는 중' not in tx('kcDone') and qty('ALP 슬라이드')==50,tx('kcDone'));fill('CREA',box='',per='');pg.wait_for_timeout(350)
# --- 바코드 ---
a.scan('0'+gtin('869000000009'));ck('재고조사 중에 바코드를 찍어도 입고되지 않음',C()['lots']['l3']['qty']==5 and not on('pSheet') and '창을 먼저' in tx('toastT'),tx('toastT'))
# --- 목록에 없는 키트 ---
pg.fill('#kcNew','렙토 키트');pg.click('[data-kca]');fill('렙토 키트',one=6,exp='2912');save();p=prod('렙토 키트');ck('목록에 없는 키트 추가',p and p['solo'] and p['chkDays']==7 and qty('렙토 키트')==6,p)
# --- 정기 확인 ---
d=kd(P={'m1':{'name':'파보','kit':True,'per':10,'unit':'개','min':0,'noOrd':True,'solo':True,'chkDays':14,'chk':int(now-15*DAY)},'m2':{'name':'요스틱','kit':True,'per':50,'unit':'개','min':0,'noOrd':True,'solo':True,'chkDays':14,'chk':int(now-2*DAY)}},L={'m1l':{'pid':'m1','exp':'2029-12-31','lot':'','qty':13},'m2l':{'pid':'m2','exp':'2029-12-31','lot':'','qty':40}})
start('in',d);ck('셀 때가 되면 키트 탭·재고 확인 탭에 숫자','확인 1' in pg.text_content('#tabKit') and '정기 1' in pg.text_content('#tabChk'),(pg.text_content('#tabKit'),pg.text_content('#tabChk')));a.js("()=>window.__t.setTab('chk')");pg.wait_for_timeout(100);ck('  재고 확인 탭: 파보가 맨 위',pg.locator('#list .ck h3').first.inner_text().startswith('파보') and 'due' in pg.locator('#list .ck').first.get_attribute('class'))
pg.click('[data-ck=m][data-pid=m1]');a.idle();ck('  하나 쓴 것으로 고치면 확인 완료',C()['lots']['m1l']['qty']==12 and '정기' not in pg.text_content('#tabChk'),pg.text_content('#tabChk'))
a.js("()=>window.__t.setTab('kit')");pg.wait_for_timeout(80);pg.click('[data-kcgo]');ck('  다시 열면 정해 둔 날짜가 골라져 있음',pg.get_attribute('[data-kcd="14"]','aria-pressed')=='true');pg.click('[data-kcd="30"]');a.idle();ck('  한꺼번에 30일로',{C()['products'][k]['chkDays'] for k in ('m1','m2')}=={30});pg.click('#toastU');a.idle();ck('  [취소]하면 되돌아옴',{C()['products'][k]['chkDays'] for k in ('m1','m2')}=={14} and pg.get_attribute('[data-kcd="14"]','aria-pressed')=='true');pg.click('[data-kcd="0"]');a.idle();ck('  안 물어보기',not any(C()['products'][k]['solo'] for k in ('m1','m2')))
# --- 직접 세던 키트를 LIS에 연결 ---
d=kd(P={'ua':{'name':'UA','kit':True,'per':24,'unit':'개','min':5,'noOrd':False,'solo':True,'chkDays':7,'chk':now}},L={'ual':{'pid':'ua','exp':'2029-12-31','lot':'','qty':20}},c={'kitunk':{'NX700|UA-PS':{'n':2,'t':now}}})
start('in',d);pg.click('#kitUnk');pg.select_option('#kSel','ua');pg.click('#kf button[type=submit]');a.idle();p=C()['products']['ua'];ck('직접 세던 키트를 검사 항목에 연결하면 정기 확인을 끔',p['lis']=={'NX700|UA-PS':1} and p['solo'] is False and '정기 확인은 껐어요' in tx('msg'),(p,tx('msg')))
d=kd(c={'kitunk':{'NX700|LDH-PS':{'n':2,'t':now}}});opn(d);n=pg.locator('#kcB .kn b').all_inner_texts();ck('처음 보는 검사 항목은 저절로 빠지는 쪽에 한 번만',n.count('LDH')==1 and n.index('LDH')<n.index('파보'),n)
fill('LDH',per=24,box=1,one=0,exp='2912',min=3);save();ck('  저장하면 연결되고 알림이 사라짐',prod('LDH 슬라이드')['lis']=={'NX700|LDH-PS':1} and pg.is_hidden('#kitUnk'),prod('LDH 슬라이드'))
# --- 새 상자 바코드 붙이기 ---
d=kd(P={'m1':{'name':'파보','kit':True,'per':10,'unit':'개','min':0,'noOrd':True,'solo':True,'chkDays':14,'chk':now}},L={'m1l':{'pid':'m1','exp':'2029-12-31','lot':'','qty':3}});X='0'+gtin('869077700077')
start('in',d);a.scan(f'01{X}1729123110PV1{GS}21SPV0000001',900);pg.click('#dpX') if on('dpS') else None;pg.click('#qCh [data-q=kit]');pg.click('#pLisC [data-lo=m1]');btn('#ask','맞아요');pg.fill('#askN','10');btn('#ask','확인');pg.wait_for_timeout(150);ck('직접 세는 키트의 새 상자: 키트를 고르면 바코드가 붙고 입고 창',on('iSheet') and '파보' in tx('iTitle') and pg.input_value('#iPer')=='10',tx('iTitle'));pg.click('#inf button[type=submit]');a.idle();ck('  +10, 새 약이 안 생김',qty('파보')==13 and X in C()['products']['m1']['codes'] and len(C()['products'])==6,C()['products']['m1'])
# --- 바코드 없는 키트용 QR 스티커 ---
QL=json.loads(subprocess.check_output(['node','-e','console.log(JSON.stringify(require(process.argv[1]).list()))',ROOT+'/tools/make_kit_qr.js']));K=[x for x in QL if x['n']]
d=data();d['core']['products']={f'k{i}':{'name':'이름 바꾼 키트 %d'%i if x.get('k') or x.get('ms') else x['n']+(' 키트' if i%2 else ''),'kit':True,'per':10,'unit':'개','min':0,'noOrd':True,**({'lis':{x['k']:1}} if x.get('k') else {'ms':x['ms'],'mk':'BC2800|run','mt':now,'mq':5} if x.get('ms') else {'solo':True,'chk':now})} for i,x in enumerate(K)};d['core']['lots']={f'l{i}':{'pid':f'k{i}','exp':'2029-12-31','lot':'','qty':5} for i in range(len(K))}
start('in',d);r=a.js("L=>L.map(q=>(window.__t.findCode(q)||{}).pid)",[x['q'] for x in K]);ck('QR 스티커 60종: 이어 주지 않아도 앱이 맞는 키트를 찾음(이름을 바꿔도 검사 항목·용액으로)',len(K)==60 and [x['n'] for x in K if x.get('ms')]==['Diluent','Lyse','Rinse'] and r==[f'k{i}' for i in range(60)] and len({x['q'] for x in QL})==len(QL),[(x['q'],y) for x,y in zip(K,r) if y is None][:5]);ck('  빈 스티커는 아무 키트도 아님',a.js("()=>window.__t.findCode('STICKER-01')") is None)
UL=json.loads(subprocess.check_output(['node','-e','const m=require(process.argv[1]);console.log(JSON.stringify(m.list().map(x=>[x.q,m.url(x.q)])))',ROOT+'/tools/make_kit_qr.js']));ck('  스티커 안의 주소(폰 카메라용)를 앱이 글자로 되돌림 · 주소에 qr 말고 없음(병원 코드 안 넣음)',all(u.split('?',1)[1]=='qr='+q for q,u in UL) and a.js("u=>u.map(x=>(window.__t.readCode(x)||{}).gtin)",[u for q,u in UL])==[q for q,u in UL],UL[:2])
a.scan('KIT-SELF-CPV');k=r[[x['q'] for x in K].index('KIT-SELF-CPV')];ck('  찍으면 그 키트의 입고 창',on('iSheet') and '파보' in tx('iTitle') and pg.input_value('#iPer')=='10',tx('iTitle'));pg.click('#iChips button');pg.fill('#iQty','2');pg.click('#inf button[type=submit]');a.idle();ck('  2박스 입고(5 → 25)',sum(l['qty'] for l in C()['lots'].values() if l['pid']==k)==25)
a.scan('kit-self-cpv');ck('  이어서 또 찍어도 "같은 상자" 경고 없이 입고 창',on('iSheet') and not on('ask'));pg.click('#iSheet [data-close]')
start('in',{'core':{},'logs':{}});a.scan('KIT-NX700-CRE-PS');ck('등록 안 된 키트의 스티커: 이름·검사 연결이 채워진 등록 창',on('pSheet') and pg.input_value('#pName')=='CREA 슬라이드' and pg.input_value('#pLis')=='NX700|CRE-PS' and pg.input_value('#pMin')=='31',pg.input_value('#pName'));pg.click('#pSheet [data-close]')
a.scan('KIT-SELF-STT');ck('  직접 세는 키트면 정기 확인까지',pg.input_value('#pName')=='눈물량 검사' and pg.get_attribute('#pChk [data-v="1"]','aria-pressed')=='true');pg.click('#pSheet [data-close]');a.js("()=>window.__t.setMode('open')");a.scan('KIT-SELF-CPV');ck('  개봉으로 찍으면 등록 창 대신 안내',not on('pSheet') and '아직 등록 안 된 키트' in tx('msg'),tx('msg'))
opn();ck('재고조사 화면에서 인쇄본을 열 수 있음',pg.get_attribute('.kqa','href')=='kit-qr.pdf' and os.path.getsize(ROOT+'/kit-qr.pdf')>30000)
# --- 시트에서 가져오기 ---
H='검사 키트\t"1박스\n개수"\t"안 뜯은\n박스"\t"열린 박스\n남은 개수"\t"현재\n개수"\t상태\t"차감\n방식"\t"주문\n기준"\t"가장 빠른\n기한"\t제조사·구매처\t단위\t장비\t"최소 주문\n(박스)"\t메모'
SH='\n'.join(['키트 재고조사\t① 진한 노란 칸을 채워요.\t\t\t\t\t\t\t혈액가스 개봉일\t'+MD(now-5*DAY),'입력 3/32\t②\t\t\t\t\t\t\t개봉 후 유효일\t21일','주문 필요 0\t③\t\t\t\t\t\t\t폐기할 날\t',H,
 '예시\t20\t2\t5\t45\t여유\t\t30\t2029-06-30\t○○약품\t장\t\t\t이 줄은 예시','혈청화학 NX700\t슬라이드 장수로 세요.','BUN\t24\t4\t2\t98\t여유\t자동\t36\t2029-08-31\t\t장\tNX700','CREA\t24\t2\t1\t49\t여유\t자동\t31\t2029. 9. 30\t\t장\tNX700','ALP\t\t\t\t\t미입력\t자동\t27\t\t\t장\tNX700',
 'i-Smart 혈액가스·전해질\t100\t1\t60\t160\t여유\t자동\t100\t2029-10-31\t\t개\ti-Smart','파보\t10\t0\t4\t4\t여유\t직접 확인\t2\t2029-07-31\t\t개\t\t\tCPV Ag','직접 추가\t목록에 없는 키트는 이름부터','렙토\t5\t1\t0\t5\t여유\t직접 확인\t1\t2029-07-31','\t\t\t\t\t'])
opn();pg.click('[data-kcp]');pg.fill('#kcT',SH);pg.wait_for_timeout(150);ck('시트 붙여넣기: 센 것만 채움(예시·미입력은 빼고)','시트에서 5종을 채웠어요(목록에 없던 1종은 맨 아래에 추가)' in tx('kcB') and '적은 키트 5종' in tx('kcF') and len(C()['products'])==5,(tx('kcB')[:400],tx('kcF')))
ck('  이름이 조금 달라도 있던 키트를 찾음(BUN = BUN 슬라이드)',row('BUN 슬라이드').locator('[data-kf=box]').input_value()=='4' and row('BUN 슬라이드').locator('[data-kf=min]').input_value()=='36');save();c=C()
ck('  저장: 개수·기한·주문 기준',qty('BUN 슬라이드')==98 and c['products']['pKit']['min']==36 and qty('CREA 슬라이드')==49 and [l['exp'] for l in c['lots'].values() if l['pid']==pid('CREA 슬라이드')]==['2029-09-30'] and qty('파보')==4 and prod('파보')['solo'] and prod('렙토')['per']==5,c['lots'])
p=prod('i-Smart 혈액가스·전해질 키트');ck('  혈액가스 개봉일도 옮겨짐',qty('i-Smart 혈액가스·전해질 키트')==160 and abs(p['openAt']-(now-5*DAY))<DAY,p)
opn();pg.click('[data-kcp]');pg.fill('#kcT','BUN\t24\t4\t2');pg.wait_for_timeout(100);ck('  머리글 없이 붙이면 알려 줌','머리글 줄' in tx('kcB') and pg.is_hidden('#kcF'))
# --- 정리표·구글 시트 줄 ---
opn();fill('파보',one=3,exp='2912');save();pg.click('#kcX');pg.click('#rpBtn');pg.click('[data-rp=kit]');pg.wait_for_timeout(150);t=tx('rpB');ck('검사 시약표에도 직접 세는 키트로 나뉨','직접 세는 키트' in t and '파보' in t.split('직접 세는 키트')[1],t[-300:])
pg.evaluate("()=>{window.__c='';Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{window.__c=t;return Promise.resolve()}},configurable:true})}");pg.click('[data-rx=copy]');pg.wait_for_timeout(100);R=[x.split('\t') for x in pg.evaluate('window.__c').split('\n')];i=R[0].index('차감 방식');z={r[1]+r[2]:r[i:] for r in R[1:]};ck('  시트로 보내는 줄: 차감 방식·마지막으로 센 날',z['파보'][0]=='직접 확인' and z['파보'][1].startswith('20') and z['BUNBUN 슬라이드'][0]=='자동' and all(len(r)==len(R[0]) for r in R),(R[0],z['파보']))
end()
