"""항목은 둘, 키트는 하나(SDMA 개·고양이): 한 줄로만 보임 · 두 항목이 늘 같이 연결됨 · 예전 QR 스티커 두 장 · 하나만 연결된 키트 이어 주기 · 둘로 나뉜 키트 합치기 · 시트에 두 줄로 적은 것"""
from common import *
import re
CA,FE='ANIKO|canine_SDMA','ANIKO|feline_SDMA';BOTH={CA:1,FE:1};NM='SDMA(개·고양이)';KN=NM+' 키트'
kit=lambda n,lis,**x:{'name':n,'kit':True,'per':10,'unit':'개','min':0,'noOrd':False,'created':1,'lis':lis,**x}
lot=lambda p,q,e='2029-12-31':{'pid':p,'exp':e,'lot':'','qty':q}
def go(P={},L={},tab=1,**c):
    start('in',{'core':{'products':P,'lots':L,**c},'logs':{}})
    if tab:a.js("()=>window.__t.setTab('kit')");pg.wait_for_timeout(100)
wr=lambda:[(l['m'],l['p'],l['body']) for l in a.log() if l['m']!='GET']
lw=lambda:len([1 for m,p,_ in wr() if p.endswith('/lis')])   # 연결만 따로 고쳐 보낸 횟수
row=lambda n:pg.locator('#kcB .kr',has=pg.locator('.kn b',has_text=re.compile('^'+re.escape(n)+'$')))
def fill(n,**k):
    for f,v in k.items():row(n).locator(f'[data-kf={f}]').fill(str(v))
qty=lambda p:sum(l['qty'] for l in C()['lots'].values() if l['pid']==p)
chips=lambda s:[t for t in pg.locator(s).all_inner_texts() if 'SDMA' in t]
# --- 처음 만들 때 ---
go();pg.evaluate("()=>document.querySelectorAll('#list details').forEach(d=>d.open=true)");ck('안 만든 검사 항목에 SDMA 는 한 번만(다른 개·고양이 키트는 그대로 둘)',chips('[data-mkit]')==[NM] and pg.locator('[data-mkit]',has_text='NT-proBNP').count()==2,chips('[data-mkit]'))
pg.locator('[data-mkit]',has_text='SDMA').click();ck('  누르면 두 항목이 다 연결된 등록 창',pg.input_value('#pName')==KN and pg.input_value('#pLis')==f'{CA}, {FE}' and pg.input_value('#pMin')=='3',(pg.input_value('#pName'),pg.input_value('#pLis'),pg.input_value('#pMin')))
b=pg.locator('#pLisC [data-lk]',has_text='SDMA');ck('  검사 항목 단추도 하나',b.count()==1 and b.get_attribute('aria-pressed')=='true');b.click();ck('  한 번 누르면 둘 다 풀림',pg.input_value('#pLis')=='' and b.get_attribute('aria-pressed')=='false',pg.input_value('#pLis'));b.click();ck('  다시 누르면 둘 다 연결',pg.input_value('#pLis')==f'{CA}, {FE}')
a.js("v=>{const e=document.querySelector('#pLis');e.value=v;e.dispatchEvent(new Event('input'))}",FE);ck('  손으로 고양이 항목만 적어도 단추는 켜진 것으로',b.get_attribute('aria-pressed')=='true');pg.fill('#pQty','0');pg.click('#pf button[type=submit]');a.idle();p=[v for v in C()['products'].values()];ck('  항목을 하나만 적어도 처음부터 둘 다 저장',len(p)==1 and p[0]['lis']==BOTH and not lw(),(p,wr()))
# --- 재고조사에서 ---
go();pg.click('[data-kcgo]');n=[x for x in pg.locator('#kcB .kn b').all_inner_texts() if 'SDMA' in x];ck('재고조사에도 한 줄, 주문 기준은 개·고양이를 더한 3개',n==[NM] and row(NM).locator('[data-kf=min]').input_value()=='3',n)
fill(NM,per=10,box=1,one=2,exp='2912');pg.click('#kcOk');a.idle();P=C()['products'];k=next(iter(P),'');ck('  저장하면 키트 하나에 두 항목 연결',len(P)==1 and P[k]['name']==KN and P[k]['lis']==BOTH and P[k]['min']==3 and qty(k)==12 and not lw(),(P,wr()));pg.click('#kcX')
t=tx('list');ck('  키트 탭에도 이름이 한 번만(🔗 SDMA 하나)',t.count('SDMA')==1 and a.js("()=>document.querySelector('#list .it .wl').textContent").strip()=='🔗 '+NM+' ·',(t[:300],a.js("()=>document.querySelector('#list .it .wl').textContent")))
# --- QR 스티커: 새 판은 한 장, 예전에 붙인 두 장도 읽힘 ---
QL=json.loads(subprocess.check_output(['node','-e','console.log(JSON.stringify(require(process.argv[1]).list()))',ROOT+'/tools/make_kit_qr.js']));ck('QR 스티커는 한 장',[(x['q'],x['n']) for x in QL if 'SDMA' in x['q']]==[('KIT-ANIKO-CANINE-SDMA',NM)])
for q in ('KIT-ANIKO-CANINE-SDMA','KIT-ANIKO-FELINE-SDMA'):
    a.scan(q);ck(f'  {q}: 같은 키트의 입고 창',on('iSheet') and KN in tx('iTitle'),tx('iTitle'));pg.click('#iChips button');pg.fill('#iQty','1');pg.click('#inf button[type=submit]');a.idle()
ck('  두 장으로 한 박스씩 넣으면 한 키트에 모임(12 → 32)',qty(k)==32 and len(C()['products'])==1,C()['lots'])
go(tab=0);a.scan('KIT-ANIKO-FELINE-SDMA');ck('  등록 전에 예전 고양이 스티커를 찍어도 한 키트로 등록',on('pSheet') and pg.input_value('#pName')==KN and pg.input_value('#pLis')==f'{CA}, {FE}',pg.input_value('#pName'));pg.click('#pSheet [data-close]')
# --- 예전에 하나만 연결해 둔 키트 ---
for one,no in ((FE,CA),(CA,FE)):
    go({'k1':kit('SDMA 키트',{one:1}),'k2':kit('cPL 키트',{'ANIKO|canine_cPL':1})},{'l1':lot('k1',7)},kitunk={no:{'n':2,'t':now}});a.idle();w=wr();ck(f'하나({one[6:12]})만 연결된 키트: 열면 나머지도 이어 줌(한 번만 보냄, 다른 키트는 그대로)',C()['products']['k1']['lis']==BOTH and C()['products']['k2']['lis']=={'ANIKO|canine_cPL':1} and [x[:2] for x in w]==[('PATCH','core/products/k1/lis')] and qty('k1')==7,w)
    for _ in range(3):a.js("()=>window.__t.render()")
    a.open();a.idle();ck('  다시 열어도 더 보내지 않고, 새 검사 알림도 안 뜸',len(wr())==1 and pg.is_hidden('#kitUnk'),wr())
# --- 새 검사 알림 ---
U=lambda:{CA:{'n':1,'t':now-9},FE:{'n':2,'t':now}}
go(kitunk=U());ck('두 항목이 다 와도 알림은 하나','새 검사 1개' in tx('kitUnk'),tx('kitUnk'));pg.click('#kitUnk');ck('  온 횟수는 더해서',f'"{NM}"' in tx('kSub') and '3번' in tx('kSub') and pg.input_value('#kName')==KN and pg.input_value('#kMin')=='3',tx('kSub'));pg.click('#kf button[type=submit]');a.idle();c=C();ck('  새 키트로 등록하면 둘 다 연결되고 알림이 비워짐',[v['lis'] for v in c['products'].values()]==[BOTH] and not c.get('kitunk') and pg.is_hidden('#kitUnk') and not lw(),(c,wr()))
go({'k1':kit('SDMA',{},solo=True,chkDays=7)},kitunk={FE:{'n':2,'t':now}});pg.click('#kitUnk');pg.select_option('#kSel','k1');pg.click('#kf button[type=submit]');a.idle();c=C();ck('  있던 키트에 이어도 둘 다(고양이 것만 왔을 때)',c['products']['k1']['lis']==BOTH and not c.get('kitunk') and c['products']['k1']['solo'] is False and lw()==1,(c,wr()))
go(kitunk=U());pg.click('#kitUnk');pg.click('#kIgn');a.idle();ck('  다시 묻지 않기도 둘 다',{k:v.get('ign') for k,v in C()['kitunk'].items()}==BOTH and pg.is_hidden('#kitUnk'),C()['kitunk'])
# --- 새 상자 바코드를 찍고 SDMA 를 고르면 ---
X='0'+gtin('869077700077')
def newbox():go({'k1':kit(KN,dict(BOTH))},{'l1':lot('k1',7)},tab=0);a.scan(f'01{X}1729123110PV1{GS}21SPV0000001',900);pg.click('#dpX') if on('dpS') else None;pg.click('#qCh [data-q=kit]');pg.click(f'#pLisC [data-lk="{CA}"]')
newbox();ck('새 상자를 찍고 SDMA 를 고르면 있는 키트를 알아봄',on('ask') and '이미 있는 키트예요' in tx('askT') and KN in tx('askP'),tx('ask'));btn('#ask','다른 키트예요');ck('  다른 키트라고 해도 두 항목을 같이',pg.input_value('#pLis')==f'{CA}, {FE}',pg.input_value('#pLis'))
newbox();btn('#ask','같은 키트예요');pg.fill('#askN','10');btn('#ask','확인');a.idle();c=C();ck('  같은 키트면 바코드만 붙이고 그 키트에 입고(7 → 17)',list(c['products'])==['k1'] and X in c['products']['k1']['codes'] and qty('k1')==17,c)
# --- 이미 둘로 등록해 둔 병원 ---
P2=lambda:{'d1':kit('SDMA(개) 키트',{CA:1},min=1),'c1':kit('SDMA(고양이) 키트',{FE:1},min=2,gtin='0'+gtin('869000000050'))};L2=lambda:{'a':lot('d1',3,'2029-06-30'),'b':lot('c1',5)}
go(P2(),L2());a.idle();ck('키트가 둘이면 저절로는 아무것도 안 바꾸고 물어봄',not wr() and '2개로 나뉘어' in tx('list') and pg.locator('[data-kjoin]').count()==1,(wr(),tx('list')[:200]))
pg.fill('#q','SDMA');pg.wait_for_timeout(250);ck('  찾는 중에는 안내를 안 띄움',pg.locator('[data-kjoin]').count()==0 and '고양이' in tx('list'));pg.fill('#q','');pg.wait_for_timeout(250)
pg.set_viewport_size({'width':360,'height':740});ck('  360폭에서 옆으로 안 넘침',a.js("()=>document.documentElement.scrollWidth<=innerWidth"));pg.click('[data-kjoin]');t=tx('ask');ck('  누르면 무엇을 합치는지 보여 줌',on('ask') and all(x in t for x in ('"SDMA(고양이) 키트" 5개','"SDMA(개) 키트" 3개',f'"{KN}" 하나로','되돌릴 수 없어요')),t);pg.set_viewport_size({'width':390,'height':844})
a.idle();ck('  누르기 전에는 그대로',not wr() and len(C()['products'])==2);btn('#ask','합치기');a.idle();c=C();P=c['products'];ck('  합치면 하나로: 재고가 많던 쪽에 모이고 이름·연결·주문 기준·바코드가 맞음',list(P)==['c1'] and P['c1']['name']==KN and P['c1']['lis']==BOTH and P['c1']['min']==3 and P['c1']['noOrd'] is False and P['c1']['gtin']=='0'+gtin('869000000050') and {k:(v['pid'],v['qty'],v['exp']) for k,v in c['lots'].items()}=={'a':('c1',3,'2029-06-30'),'b':('c1',5,'2029-12-31')},c)
ck('  바로 실제 개수를 확인하는 창',on('cSheet') and KN in tx('cTitle') and '8개' in tx('cSub'),tx('cSub'));pg.fill('#cBox','0');pg.fill('#cOne','6');pg.click('#cSheet button[type=submit]') if pg.locator('#cSheet button[type=submit]').count() else btn('#cSheet','저장');a.idle();ck('  세어서 6개로 맞추면 기한 빠른 것부터 줄어듦',qty('c1')==6 and C()['lots']['a']['qty']==1,C()['lots']);ck('  안내가 사라지고 기록에 남음',pg.locator('[data-kjoin]').count()==0 and any(g['type']=='merge' for g in a.get()['logs'].values()))
for q in ('KIT-ANIKO-CANINE-SDMA','KIT-ANIKO-FELINE-SDMA'):a.scan(q);ck(f'  합친 뒤 {q[10:16]} 스티커',on('iSheet') and KN in tx('iTitle'),tx('iTitle'));pg.click('#iSheet [data-close]')
d=P2();d['c1'].update(name='애니코 신장 키트',noOrd=True);go(d,L2());pg.click('[data-kjoin]');btn('#ask','합치기');a.idle();p=C()['products'];ck('  이름을 손으로 지었으면 그대로, 알림을 끈 쪽의 기준은 안 더함',p['c1']['name']=='애니코 신장 키트' and p['c1']['min']==1 and p['c1']['noOrd'] is False,p)
d=P2();[x.update(noOrd=True) for x in d.values()];go(d,L2());pg.click('[data-kjoin]');btn('#ask','합치기');a.idle();p=C()['products'];ck('  둘 다 알림을 껐으면 꺼진 채로',p['c1']['noOrd'] is True and not a.js("()=>window.__t.stat('c1').need"),p)
go(P2(),L2());pg.click('[data-kjoin]');a.ext('PATCH','core/lots/a',{'pid':'c1'});a.ext('DELETE','core/products/d1');pg.wait_for_timeout(200);btn('#ask','합치기');a.idle();ck('  묻는 사이에 다른 기기가 먼저 합쳤으면 아무것도 안 함',list(C()['products'])==['c1'] and qty('c1')==8 and not any(g.get('type')=='merge' for g in (a.get().get('logs') or {}).values()) and not on('cSheet') and not a.errs,(C(),a.errs))
# --- 시트에 두 줄로 적어 둔 것 ---
H='검사 키트\t1박스 개수\t안 뜯은 박스\t열린 박스 남은 개수\t현재 개수\t상태\t차감 방식\t주문 기준\t가장 빠른 기한'
def paste(*r):
    go();pg.click('[data-kcgo]');pg.click('[data-kcp]');pg.fill('#kcT','\n'.join((H,)+r));pg.wait_for_timeout(150);return {f:row(NM).locator(f'[data-kf={f}]').input_value() for f in ('per','box','one','min','exp')}
v=paste('SDMA(고양이)\t10\t1\t2\t12\t여유\t자동\t2\t2029-08-31','SDMA(개)\t\t1\t3\t\t여유\t자동\t1\t2029-06-30');ck('시트에 개·고양이 두 줄로 적은 것은 한 줄로 더함(기한은 빠른 것)',v=={'per':'10','box':'2','one':'5','min':'3','exp':'2029-06-30'} and '1종을 채웠어요. 맞는지' in tx('kcB'),(v,tx('kcB')[:300]))
v=paste('SDMA(고양이)\t10\t1\t\t\t여유\t자동\t2\t2029-08-31','SDMA(개)\t\t\t\t\t미입력\t자동\t1');ck('  한 줄만 적었으면 그것만',(v['box'],v['one'],v['min'],v['exp'])==('1','0','2','2029-08-31'),v)
v=paste(f'{NM}\t10\t2\t4\t24\t여유\t자동\t3\t2029-08-31');ck('  한 줄로 적은 것도 그대로',(v['box'],v['one'])==('2','4') and '목록에 없던' not in tx('kcB'),v)
# --- 정리표: 한 줄, 그리고 실제로 빠지기 시작하면 '시험 중'이 아니라고 알려 줌 ---
RK=lambda:[r.inner_text().replace('\n',' ') for r in pg.locator('#rpB tbody tr').all() if 'SDMA' in r.inner_text()]
go({'k1':kit(KN,dict(BOTH),min=3)},{'l1':lot('k1',9)});pg.click('#rpBtn');pg.click('[data-rp=kit]');pg.wait_for_timeout(200);ck('검사 시약표에도 한 줄, 쓴 개수는 개 1 + 고양이 2',len(RK())==1 and re.search(r'\b3\b.*9개',RK()[0]),RK());ck('  빠진 기록이 없으면 없다고','아직 저절로 빠진 기록이 없어요' in tx('rpB'))
start('in',{'core':{'products':{'k1':kit(KN,dict(BOTH),min=3)},'lots':{'l1':lot('k1',9)}},'logs':{f'gL{now-864e5:.0f}1':{'t':now-864e5,'type':'open','pid':'k1','lid':'l1','d':-1,'from':10,'to':9,'name':KN,'exp':'2029-12-31','grp':'x','by':'LIS 자동'}}});pg.click('#rpBtn');pg.click('[data-rp=kit]');pg.wait_for_timeout(300);t=tx('rpB');ck('  하나라도 빠지면 저절로 빠지고 있다고(쓴 개수는 일주일까지 12월 기록)','저절로 빠지고 있어요' in t and '12/6~23' in t and '아직' not in t.split('기준이에요')[0],t[:200])
end()
