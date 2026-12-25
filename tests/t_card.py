"""약을 누르면 그 자리에서 펼쳐지는 카드(약장 그림 · 개수 · 할 일)와 새 약 등록 카드"""
from common import *
DAY=864e5
def pd():
    pill=lambda n,min,**k:{'name':n,'mode':'scan','min':min,'noOrd':False,'unit':'알','pill':True,'per':100,'rx':{n:1},'chk':now-9*DAY,**k}
    pr={'a':pill('후라시닐정 250',100,spot='W-1-3',cq=420,ci=0),'b':pill('네오펜틴캡슐 100',100,spot='W-3-2',stoSpot='B-1-2',cq=560,ci=0),
     'c':{'name':'트리세프캡슐 250','mode':'scan','min':1,'noOrd':False,'spot':'W-1-3','gtin':G,'chk':now-DAY},'d':{'name':'자리없는약','mode':'scan','min':0,'noOrd':False,'chk':now-DAY},
     'e':{'name':'입원실수액','mode':'scan','min':1,'noOrd':False,'spot':'Z:z1-2-1','chk':now-DAY},'f':{'name':'글로적은약','mode':'scan','min':1,'noOrd':False,'loc':'상온 창고','chk':now-DAY},
     'g':{'name':'브로낙점안액','mode':'scan','min':2,'noOrd':False,'unit':'병','eye':'drop','spot':'F-1','chk':now-DAY},'k':{'name':'CREA 슬라이드','kit':True,'per':50,'unit':'개','min':31,'noOrd':False,'lis':{'NX700|CRE-PS':1},'chk':now-DAY},
     'l':{'name':'덜어쓰는연고','mode':'count','solo':True,'lvl':True,'lvlMin':25,'pct':50,'min':0,'noOrd':False,'spot':'W-2-1','chk':now-DAY}}
    pr.update({f'x{i}':{'name':f'시험약{i:02d}','mode':'scan','min':1,'noOrd':False,'spot':'W-2-2','chk':now-DAY} for i in range(12)})
    q={'a':[(95,'2027-08-31')],'b':[(430,'2027-03-10')],'c':[(3,'2028-03-31'),(2,'2024-01-31')],'d':[(2,'2028-03-31')],'e':[(5,'2028-03-31')],'f':[(4,'2028-03-31')],'g':[(6,'2027-06-30')],'k':[(128,'2027-04-30')],'l':[(2,'2028-03-31')],**{f'x{i}':[(5,'2028-05-31')] for i in range(12)}}
    return {'core':{'products':pr,'lots':{f'{p}{i}':{'pid':p,'exp':e,'lot':'','qty':n} for p,l in q.items() for i,(n,e) in enumerate(l)},'zones':{'z1':{'name':'입원실 약장','rows':2,'cols':2,'order':1}}},'logs':{}}
row=lambda t:pg.locator('#list .it',has_text=t).first
op=lambda:pg.locator('.op')
def tab(t):a.js("t=>window.__t.setTab(t)",t);pg.wait_for_timeout(120)
def tap(t):row(t).click();pg.wait_for_timeout(450)
def hide():a.js("()=>document.getElementById('toast').classList.remove('on')")
Q=lambda i:sum(l['qty'] for l in C()['lots'].values() if l['pid']==i)
# --- 펼치기 ---
start('in',pd());tab('order');tap('후라시닐');t=op().inner_text()
ck('주문 필요에서 약을 누르면 새 창 없이 그 자리에서 펼쳐짐',op().count()==1 and not on('pSheet') and '벽 선반 왼쪽 3단' in t and '남은 95알' in t,t)
ck('  보관 자리가 따로 없으면 같은 칸이라고 적음','새 통 보관: 같은 칸' in t,t);ck('  약장 그림에 그 칸만 표시',pg.locator('.op .mm i.a').count()==1 and pg.locator('.op .mm i.b').count()==0)
ck('  할 일: 주문함 · 주문 안 함 · 입고 · 자세히',[b.strip() for b in pg.locator('.op .go button').all_inner_texts()]==['주문함','주문 안 함','입고','자세히'],pg.locator('.op .go button').all_inner_texts())
ck('  95알 (95알)처럼 두 번 쓰지 않음','95알 (' not in t);pg.click('.op .oh');pg.wait_for_timeout(200);ck('  이름을 다시 누르면 접힘',op().count()==0)
tab('list');tap('네오펜틴');ck('새 통 보관 자리도 함께 표시',pg.locator('.op .mm i.b').count()==1 and '새 통 보관: 하부장 왼쪽 서랍 2번째' in op().inner_text(),op().inner_text())
r=row('시험약02');r.scroll_into_view_if_needed();pg.evaluate("()=>window.scrollBy(0,0)");y=r.bounding_box()['y'];r.click();pg.wait_for_timeout(60);y2=op().bounding_box()['y'];pg.wait_for_timeout(500)
ck('다른 약을 누르면 앞의 것은 접히고, 누른 약은 손가락 밑에 그대로',op().count()==1 and '시험약02' in op().inner_text() and abs(y-y2)<40,(y,y2));b=op().bounding_box();ck('  카드가 화면 안에 다 보임',b['y']>=0 and b['y']+b['height']<=844+1,b)
tab('order');ck('탭을 옮기면 접힘',op().count()==0)
tab('list');tap('입원실수액');ck('추가한 약장은 그 약장만 그려 줌','입원실 약장' in pg.inner_text('.op .mb') and pg.locator('.op .mm').count()==0 and pg.locator('.op .mz i.a').count()==1,pg.inner_text('.op .mb'))
tap('글로적은약');ck('지도에 없는 자리는 글로','상온 창고' in op().inner_text() and pg.locator('.op .mb').count()==0)
# --- 자리 바꾸기 ---
tap('자리없는약');ck('자리가 없으면 자리 정하기','아직 자리가 없어요' in op().inner_text() and '자리 정하기' in op().inner_text());n0=len(C()['products']['d'])
pg.click('.op .ot [data-opmv=use]');pg.wait_for_timeout(300);ck('  누르면 큰 지도',pg.locator('.op .oe .cell').count()>30);pg.click('.op .oe [data-spot="W-2-3"]');a.idle();ck('  칸을 누르면 바로 저장',C()['products']['d'].get('spot')=='W-2-3' and '벽 선반 가운데 3단' in tx('toastT'),(C()['products']['d'],tx('toastT')))
pg.click('#toastU');a.idle();ck('  [취소]를 누르면 되돌아감','spot' not in C()['products']['d'],C()['products']['d'])
tap('네오펜틴');pg.click('.op .ot [data-opmv=use]');pg.wait_for_timeout(200);v=C()['products']['b'];pg.click('.op .oe [data-spot="W-3-2"]');a.idle();ck('지금 칸을 다시 누르면 아무것도 안 바뀜',C()['products']['b']==v and pg.locator('.op .oe').count()==0)
pg.click('.op .ot [data-opmv=use]');pg.click('.op .oe [data-opmv=sto]');pg.wait_for_timeout(100);pg.click('.op .oe [data-spot="M-1"]');a.idle();p=C()['products']['b'];ck('새 통 보관 자리만 바꾸기',p['spot']=='W-3-2' and p['stoSpot']=='M-1',p);hide()
pg.click('.op .ot [data-opmv=use]');pg.click('.op .oe [data-opmv=sto]');pg.wait_for_timeout(100);pg.click('.op .oe [data-spot="W-3-2"]');a.idle();ck('  쓰는 곳과 같은 칸을 고르면 보관 자리 없음','stoSpot' not in C()['products']['b'],C()['products']['b']);hide()
pg.click('.op .ot [data-opmv=use]');pg.wait_for_timeout(100);pg.click('.op .oe [data-opmv=""]');ck('안 바꾸고 닫기',pg.locator('.op .oe').count()==0 and op().count()==1)
# --- 개수 ---
tap('트리세프');pg.click('.op .ot [data-opmv=use]');pg.wait_for_timeout(150);ck('자리 바꾸기 지도: 같은 분류가 있는 칸과 안내','지금 칸이 항생제가 가장 많은 칸' in op().inner_text() and '항생제 1' in ' '.join(pg.inner_text('.op .oe [data-spot="W-1-3"]').split()),op().inner_text()[:160]);pg.click('.op .oe [data-opmv=""]');tap('트리세프') if op().count()==0 else None
t=op().inner_text();ck('상자로 세는 약: 눈대중 없이 개수만',pg.locator('.op .gg').count()==0 and pg.inner_text('.op .ln1 b')=='3' and '기한 지난 2상자' in t,t)
pg.click('.op [data-ckm][data-v="1"]');pg.wait_for_timeout(80);ck('  고치면 [저장]으로 바뀌고, 누르기 전에는 그대로',pg.inner_text('.op [data-ckk]')=='저장' and Q('c')==5);pg.click('.op [data-ckk]');a.idle();ck('  저장하면 +1, 카드는 접힘',Q('c')==6 and op().count()==0,Q('c'));pg.click('#toastU');a.idle();ck('  취소하면 되돌아감',Q('c')==5)
tap('트리세프');c0=C()['products']['c']['chk'];pg.click('.op [data-ckk]');a.idle();ck('안 고치고 [맞아요]: 개수 그대로, 확인한 날만',Q('c')==5 and C()['products']['c']['chk']>c0)
tap('트리세프');pg.click('.op .ln1 b');pg.wait_for_timeout(120);ck('숫자를 누르면 정확한 개수로 적기',on('cSheet') and '트리세프' in tx('cTitle'));pg.click('#cSheet [data-close]')
pg.click('.op [data-opdis]');ck('기한 지난 것 폐기: 한 번 물어봄',on('ask') and '2024-01-31 2상자' in tx('askP'),tx('ask'));btn('#ask','폐기');a.idle();ck('  지난 것만 0',C()['lots']['c1']['qty']==0 and C()['lots']['c0']['qty']==3);pg.click('#toastU');a.idle();ck('  취소하면 되돌아감',C()['lots']['c1']['qty']==2)
tab('list');tap('덜어쓰는연고');pg.click('.op [data-ck=lv][data-v="25"]');a.idle();ck('잔량 약: 카드에서 %',C()['products']['l']['pct']==25)
# --- 할 일 ---
tab('order');tap('후라시닐');pg.click('.op [data-ordq]');a.idle();ck('[주문함]: 표시되고 접힘',C()['products']['a'].get('ordAt') and op().count()==0)
tap('후라시닐');ck('  주문한 약은 [주문 취소]·[입고]','주문 취소' in op().inner_text() and 'pri' in pg.get_attribute('.op [data-opin]','class'));pg.click('.op [data-opin]');pg.wait_for_timeout(100);ck('  [입고]는 입고 창',on('iSheet') and '후라시닐' in tx('iTitle'));pg.click('#iSheet [data-close]')
pg.click('.op [data-opmin]');pg.wait_for_timeout(100);ck('주문 기준 바꾸기: 한 통 수량에 맞춘 단추',on('ask') and '200알' in tx('askNC'),tx('ask'));pg.click('#askNC [data-n="200"]');btn('#ask','저장');a.idle();ck('  바로 저장',C()['products']['a']['min']==200 and '200알' in op().inner_text())
pg.click('.op [data-opmin]');pg.wait_for_timeout(100);btn('#ask','주문 알림 끄기');a.idle();ck('  알림 끄기',C()['products']['a']['noOrd'] is True)
tab('list');tap('후라시닐');pg.click('.op [data-opd]');pg.wait_for_timeout(120);ck('[자세히]는 예전 창 그대로',on('pSheet') and pg.is_visible('#pName') and pg.is_visible('#pMin') and pg.is_visible('#pKind') and tx('pOk')=='저장');v=C()['products']['a'];pg.click('#pOk');a.idle();w=C()['products']['a'];ck('  안 고치고 저장하면 적어 둔 값 그대로',all(w.get(i)==j for i,j in v.items()),(v,w))
# --- 다른 탭 ---
tab('kit');tap('CREA');ck('검사 키트도 같은 카드',op().count()==1 and '안 뜯은 박스' in op().inner_text() and '128개 (2박스+28개)' in op().inner_text(),op().inner_text())
tab('eye');pg.click('[data-epid=g]');pg.wait_for_timeout(300);ck('안약관리에서 이름을 눌러도 같은 카드',op().count()==1 and '냉장고 냉장' in op().inner_text() and '주문 기준' in op().inner_text())
tab('map');pg.click('#mapBox [data-spot="W-1-3"]');pg.wait_for_timeout(100);tap('트리세프');ck('약장 지도에서도 같은 카드',op().count()==1)
d=pd();d['core']['products']['b'].update(cq=560);d['core']['lots']['b0']['qty']=148;d['core']['products']['b']['cq']=640;start('in',d);tab('chk');pg.click('#ckBox .oh');pg.wait_for_timeout(300);t=op().inner_text();ck('재고 확인 카드에서 이름을 누르면 약장 그림까지','벽 선반 오른쪽 2단' in t and pg.locator('#ckBox .op .mm i.a').count()==1 and 'pri' in pg.get_attribute('.op [data-ckk]','class'),t)
# --- 다른 기기에서 바뀔 때 ---
start('in',pd());tab('list');tap('네오펜틴');a.ext('PATCH','core/lots/b0',{'qty':330});pg.wait_for_timeout(500);ck('펼친 채로 다른 기기에서 바뀌어도 그대로 펼쳐져 있음',op().count()==1 and '330알' in op().inner_text(),op().inner_text() if op().count() else '')
a.ext('DELETE','core/products/b');pg.wait_for_timeout(500);ck('  그 약이 지워지면 조용히 접힘',op().count()==0)
# --- 새 약 등록 카드 ---
NG='0'+[k for k,v in D.items() if v.startswith('에이목스캡슐250') and v.split('|')[3]=='30'][0];start('in',pd());a.scan(box('SNEW00001',g=NG),900);t=tx('pf')
ck('새 약: 채워진 것은 단추로, 정할 것만 보임','에이목스' in tx('qNm') and '기한 27.05.31' in t and '한 통 30알' in t and not pg.is_visible('#pName') and not pg.is_visible('#pKind') and pg.is_visible('#pMap'),t)
ck('  같은 분류가 모인 칸을 지도에 표시','항생제는 주로 벽 선반 왼쪽 3단' in tx('pLocL') and pg.locator('#pMap .cell.hl').get_attribute('data-spot')=='W-1-3',tx('pLocL'));ck('  자리를 안 고르면 단추가 알려 줌',tx('pOk')=='자리 없이 등록')
n=a.js("()=>[...document.querySelectorAll('#pSheet input,#pSheet select,#pSheet button,#pSheet summary')].filter(e=>e.getBoundingClientRect().height&&!e.closest('#pMap')).length");ck('  지도 말고 누를 것 20개 이하(예전 51개)',n<=20,n)
pg.click('#pMap [data-spot="W-1-3"]');ck('  칸을 누르면 단추에 자리 이름',tx('pOk')=='벽 선반 왼쪽 3단에 등록',tx('pOk'));pg.click('#qMin [data-v="2"]');pg.click('[data-qs="1"]');pg.click('#pOk');a.idle();c=C();k=[i for i,p in c['products'].items() if '에이목스' in p['name']];p=c['products'][k[0]] if k else {}
ck('  등록: 자리·주문 기준·2상자·한 통 수량 저장',p.get('spot')=='W-1-3' and p.get('min')==2 and p.get('noOrd') is False and p.get('per')==30 and Q(k[0])==2 and list(p['codes'].values())[0]['per']==30,p)
start('in',pd());a.scan(box('SNEW00001',g=NG),900);pg.click('#qCh [data-q=kind]');btn('#ask','알로 세기');ck('알로 세기로 바꾸면 통 단위로 묻고','몇 통 남으면' in tx('qMinL') and '들어온 통 수' in tx('pQtyL'),tx('pf'));pg.click('#qMin [data-v="3"]');ck('  지도 바로 위에 쓰는 곳 · 새 통 보관',pg.is_visible('#pTgt') and '쓰는 곳과 같음' in tx('pTgt') and '새 통 보관' in tx('pTgt'),tx('pTgt'));pg.click('#pMap [data-spot="W-1-4"]');pg.click('#pTgt [data-tgt=sto]');ck('  새 통 보관 자리 고르기','새 통은 어디에 보관할까요' in tx('pLocL'),tx('pLocL'));pg.click('#pMap [data-spot="B-1-2"]');pg.click('#pMap [data-spot="B-1-1"]');ck('  두 자리가 파랑·초록으로 함께 보임',pg.locator('#pMap .cell.on').get_attribute('data-spot')=='W-1-4' and pg.locator('#pMap .cell.on2').get_attribute('data-spot')=='B-1-1' and '하부장 왼쪽 서랍 1번째' in tx('pTgt'),tx('pTgt'));pg.click('#pOk');a.idle();c=C();k=[i for i,p in c['products'].items() if '에이목스' in p['name']][0];p=c['products'][k]
ck('  주문 기준은 알 수로(3통=90알), 자리 두 곳 저장',p['min']==90 and p['pill'] and p['spot']=='W-1-4' and p['stoSpot']=='B-1-1' and Q(k)==30,p)
start('in',pd());a.scan('0'+gtin('869012345678'),900);ck('모르는 번호: 이름 칸과 [검사 키트예요]',pg.is_visible('#pName') and a.js("()=>document.activeElement.id")=='pName' and pg.is_visible('#qCh [data-q=kit]') and '기한 고르기' in tx('qCh'));pg.fill('#pName','새이름정 100');pg.click('#pLocL');pg.wait_for_timeout(400);ck('  이름을 적으면 접힘',tx('qNm')=='새이름정 100' and not pg.is_visible('#pName'))
pg.click('#qCh [data-q=kind]');btn('#ask','알로 세기');ck('  한 통 수량을 모르면 바로 물어봄',on('ask') and '한 통에 몇 알' in tx('askT'),tx('askT'));pg.fill('#askN','50');btn('#ask','확인');pg.click('#qMin [data-v=""]');pg.click('#pOk');ck('  기한 없이 누르면 달력',on('dpS'));pg.click('#dpM [data-m="5"]');pg.click('#dpOk');ck('  고른 기한이 단추에','기한 ' in tx('qCh') and '기한 고르기' not in tx('qCh'),tx('qCh'));pg.click('#pOk');a.idle();c=C();p=[(i,p) for i,p in c['products'].items() if p['name']=='새이름정 100'][0]
ck('  저장: 50알 · 알림 없음',p[1]['noOrd'] is True and p[1]['per']==50 and Q(p[0])==50,p)
start('in',pd());a.scan(box('SNEW00001',g=NG),900);pg.click('#pMap [data-spot="W-1-3"]');pg.click('#qMore');pg.wait_for_timeout(100);ck('[더 적기]: 예전 칸이 다 보이고 고른 값 유지',pg.is_visible('#pAlias') and pg.is_visible('#pKind') and pg.is_visible('#pName') and pg.input_value('#pExp')=='2027-05-31' and pg.locator('#pMap .cell.on').get_attribute('data-spot')=='W-1-3' and tx('pOk')=='등록');pg.fill('#pAlias','amoxi');pg.fill('#pMin','4');pg.click('#pOk');a.idle();p=[p for p in C()['products'].values() if '에이목스' in p['name']][0];ck('  거기서 적은 값이 저장됨',p['alias']=='amoxi' and p['min']==4 and p['spot']=='W-1-3',p)
start('in',pd());pg.click('#manualBtn');pg.wait_for_timeout(200);ck('바코드 없는 약: 이름부터',pg.is_visible('#pName') and a.js("()=>document.activeElement.id")=='pName');pg.fill('#pName','독시사이클린정 100');pg.keyboard.press('Enter');pg.wait_for_timeout(400);ck('  이름 칸에서 엔터를 쳐도 바로 등록되지 않음',on('pSheet') and not on('dpS') and tx('qNm')=='독시사이클린정 100');ck('  이름을 적으면 분류에 맞는 칸 추천','항생제는 주로' in tx('pLocL'),tx('pLocL'));pg.click('#pSheet [data-close]')
pg.click('#manualBtn');pg.wait_for_timeout(200);pg.fill('#pName','새로운점안액 5ml');pg.keyboard.press('Enter');pg.wait_for_timeout(400);ck('안약으로 보이면 안약관리에 넣기(누르면 빠짐)','✓ 안약관리에 넣기' in tx('qCh'),tx('qCh'));pg.click('#qCh [data-q=eye]');ck('  빼기','✓' not in tx('qCh') and '안약관리에 넣기' in tx('qCh'));pg.click('#qCh [data-q=eye]');pg.click('[data-qs="-1"]');pg.click('#pOk');a.idle();p=[p for p in C()['products'].values() if p['name']=='새로운점안액 5ml'][0];ck('  안약관리 탭에 나옴',p.get('eye')=='drop');tab('eye');ck('  ',('새로운점안액' in tx('list')))
a.js("()=>window.__t.openP('c',null)");pg.wait_for_timeout(100);ck('등록된 약 수정 창에는 등록 카드가 안 나옴',not pg.is_visible('#qCh') and not pg.is_visible('#qMinB') and tx('pOk')=='저장');pg.click('#pSheet [data-close]')
end()
