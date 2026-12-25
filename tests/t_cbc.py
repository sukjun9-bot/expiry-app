"""🔢 CBC 용액 횟수 재기: 들어온 때부터 다음에 들어올 때까지 CBC를 몇 번 했는지 → 한 통에 몇 번 · 취소·고치기 · 바코드·QR 입고 · 다른 키트와 겹치지 않게"""
from common import *
DAY=864e5;K='BC2800|run';CN='core/kitunk/'+K
pg.set_default_timeout(5000)
def cd(run=7,P=None,L=None,**c):
    d=data();c0=d['core'];c0['products'].update(P or {});c0['lots'].update(L or {});c0.update(c)
    if run is not None:c0['kitunk']={K:{'n':run,'t':now}}
    return d
def kit(d=None):start('in',d or cd());a.js("()=>window.__t.setTab('kit')");pg.wait_for_timeout(120)
pid=lambda n:next((k for k,v in C()['products'].items() if v['name']==n),None)
pr=lambda n:C()['products'][pid(n)]
qty=lambda n:sum(l['qty'] for l in C()['lots'].values() if l['pid']==pid(n))
hs=lambda n:sorted((pr(n).get('mh') or {}).values(),key=lambda h:h['b'])
def begin(n,q,exp=None):
    pg.locator('#list [data-mkgo]').first.click();pg.fill('#mName',n);pg.fill('#mQty',str(q));pg.click('#mf .pri');a.idle()
def run(n):a.ext('PATCH',CN,{'n':{'.sv':{'increment':n}},'t':int(time.time()*1000)});pg.wait_for_timeout(80)   # 서버 PC가 CBC를 센 것처럼
def ago(n,d):a.ext('PATCH','core/products/'+pid(n),{'mt':now-d*DAY,'mi':now-d*DAY,'mw':0});pg.wait_for_timeout(80)
card=lambda n:pg.locator('.mkc',has=pg.locator('b',has_text=re.compile('^'+re.escape(n)+'$'))).inner_text().replace('\n',' ')
def inn(n):pg.click(f'[data-opin="{pid(n)}"]');pg.wait_for_timeout(120)
def left(v):pg.fill('#askN',str(v));btn('#askBtns','확인하고 입고')
def put(q):pg.click('#iChips [data-e="2099-12-31"]');pg.fill('#iQty',str(q));pg.click('#inf .pri');a.idle()
def tab():a.js("()=>window.__t.setTab('kit')");pg.wait_for_timeout(100)
import re
H='CBC 희석액';MD=lambda t:f"{time.localtime(t/1000).tm_mon}/{time.localtime(t/1000).tm_mday}";MDS=MD(now-56*DAY)+'~'+MD(now)
# --- 켜기 전에는 그대로 ---
kit();ck('켜기 전: 단추만 있고 아무것도 저장 안 함',pg.locator('#list [data-mkgo]').count()==1 and pg.locator('.mkc').count()==0 and not [l for l in a.log() if l['m']!='GET'],a.log())
ck('  새 검사 항목 알림은 그대로',pg.is_visible('#kitUnk') and '1개' in tx('kitUnk'));pg.click('#kitUnk');ck('  알림에서도 재기를 시작할 수 있음',pg.is_visible('#kMk'));pg.click('#kMk');pg.wait_for_timeout(80);ck('  시작 창이 열림',on('mSheet') and not on('kSheet'))
pg.click('#mf .pri');ck('빈칸이면 알려 줌: 이름','어떤 용액인지' in tx('mExpH'));pg.click('#mChips [data-n="CBC 희석액"]');pg.click('#mf .pri');ck('  통 수','없으면 0' in tx('mExpH') and not pid(H))
# --- 시작 ---
pg.fill('#mQty','3');pg.click('#mf .pri');a.idle();p=pr(H);ck('시작: 통으로 세는 키트, 그때의 횟수를 적어 둠',p['kit'] and p['unit']=='통' and p['per']==1 and p['mk']==K and p['mn']==7 and p['mq']==3 and p['mw']==1 and 'lis' not in p and qty(H)==3,p)
ck('  다른 알림에서 빠짐(두 번 안 물어봄)',pg.is_hidden('#kitUnk'));ck('  카드','안 뜯은 3통' in card(H) and '0번 검사했어요' in card(H) and '세기 시작하면 그날부터' in card(H),card(H))
run(1);run(1);a.idle();ck('CBC를 할 때마다 바로 늘어남','2번 검사했어요' in card(H) and '다음에 들어올 때' in card(H) and 'mw' not in pr(H),card(H));a.log('clear');run(1);run(-1);a.idle();ck('  그 뒤로는 검사마다 앱이 저장하는 것이 없음(트래픽)',not [l for l in a.log() if l['m']!='GET'],a.log())
inn(H);ck('같은 날 이어서 들어온 통은 안 물어봄',on('iSheet') and not on('ask') and '통 수' in tx('inf') and pg.is_hidden('#iPerB'));put(1);ck('  시작 통 수에 더해짐',pr(H)['mq']==4 and not hs(H) and qty(H)==4,pr(H))
# --- 다음에 들어올 때 ---
ago(H,56);run(130);ck('56일 뒤: 하루 몇 번','132번' in card(H) and '하루 2.4번쯤' in card(H),card(H))
inn(H);ck('입고 전에 남은 통 수를 물어봄',on('ask') and '안 뜯은 통이 몇 개' in tx('askT') and '4통으로 시작해서 CBC를 132번' in tx('askP') and pg.input_value('#askN')=='',tx('askP'))
btn('#askBtns','확인하고 입고');ck('  안 적으면 넘어가지 않음',on('ask'));btn('#askBtns','취소');ck('  취소하면 아무것도 안 바뀜',not on('iSheet') and qty(H)==4 and not hs(H))
inn(H);left(1);ck('  남은 통 수로 재고도 맞춤(4 → 1)',on('iSheet') and qty(H)==1 or (a.idle() or qty(H)==1),qty(H));put(2);h=hs(H);ck('기록: 3통으로 132번',len(h)==1 and h[0]['q']==4 and h[0]['l']==1 and h[0]['e']-h[0]['m']==132,h)
ck('  새로 재기 시작(남은 1 + 새 2)',pr(H)['mq']==3 and pr(H)['mn']==139 and qty(H)==3,pr(H));ck('  한 통에 44번이라고 알려 줌','지난번 3통으로 CBC 132번(한 통에 44번)' in tx('toastT'),tx('toastT'))
ck('  카드에 평균과 남은 날','한 통에 평균 44번' in card(H) and '3통으로 132번 (10/30~12/25)' in card(H).replace(MDS,'10/30~12/25') and '약 56일 더' in card(H),card(H))
# --- 취소 ---
pg.click('#toastU');a.idle();p=pr(H);ck('그 입고를 취소하면 기록이 되살아나 이어서 잼',not hs(H) and p['mq']==4 and p['mn']==7 and abs(p['mt']-(now-56*DAY))<1000 and qty(H)==1 and '132번' in card(H),p)
inn(H);left(0);put(1);ck('다시: 다 썼으면 4통으로 계산',hs(H)[0]['q']-hs(H)[0]['l']==4 and '한 통에 33번' in tx('toastT') and pr(H)['mq']==1,tx('toastT'));inn(H);ck('  이어서 온 두 번째 통은 안 물어봄',on('iSheet') and not on('ask'));put(1);ck('  통 수만 늘고 기록은 하나',pr(H)['mq']==2 and len(hs(H))==1)
pg.click('#toastU');a.idle();ck('  두 번째 통만 취소하면 기록은 그대로',pr(H)['mq']==1 and len(hs(H))==1 and qty(H)==1)
# --- 두 번째 바퀴: 평균 ---
ago(H,30);run(50);ck('30일 뒤',card(H).count('50번')==1);inn(H);left(0);put(3);ck('두 번 잰 평균은 통 수로 나눔((132+50)÷5)','한 통에 평균 36번' in card(H) and '1통으로 50번' in card(H),card(H))
# --- 기록 보기·고치기 ---
pg.click(f'[data-mkv="{pid(H)}"]');t=tx('nmBox');ck('기록 화면','4통으로 132번 → 한 통에 33번' in t and '1통으로 50번 → 한 통에 50번' in t and '5통으로 계산' in t,t)
pg.locator('.mkr',has_text='132번').locator('button',has_text='고치기').click();pg.fill('#askN','9');btn('#askBtns','저장');ck('  말이 안 되는 숫자는 안 받음','3통까지만' in tx('toastT') and hs(H)[0]['l']==0,tx('toastT'))
pg.locator('.mkr',has_text='132번').locator('button',has_text='고치기').click();pg.fill('#askN','2');btn('#askBtns','저장');a.idle();ck('  예전 기록을 고치면 평균만 바뀜','2통으로 132번 → 한 통에 66번' in tx('nmBox') and pr(H)['mq']==3,tx('nmBox'))
pg.locator('.mkr',has_text='132번').locator('button',has_text='지우기').click();btn('#askBtns','지우기');a.idle();ck('  지우기',len(hs(H))==1 and '한 통에 평균 50번' in tx('nmBox'),tx('nmBox'))
pg.locator('.mkr').first.locator('button').click();ck('  지금부터 다시: 지금 통 수가 채워져 있음',pg.input_value('#askN')=='3');btn('#askBtns','다시 재기');a.idle();ck('  횟수가 0부터',pr(H)['mn']==189 and pr(H)['mq']==3 and '지금 0번' in tx('nmBox') and len(hs(H))==1);btn('#nmBox','닫기')
# --- 마지막 기록을 고치면 지금 통 수도 ---
kit();begin(H,2);ago(H,20);run(30);inn(H);left(0);put(2);pg.click(f'[data-mkv="{pid(H)}"]');pg.locator('.mkr').nth(1).locator('button',has_text='고치기').click();pg.fill('#askN','1');btn('#askBtns','저장');a.idle();ck('방금 끝낸 기록의 남은 통을 고치면 지금 시작 통 수도 맞춤',hs(H)[0]['l']==1 and pr(H)['mq']==3,pr(H));btn('#nmBox','닫기')
# --- 잴 수 없는 경우 ---
kit();begin(H,2);ago(H,20);run(30);inn(H);btn('#askBtns','잘 몰라요');put(2);ck('잘 몰라요: 기록 없이 지금부터 다시',not hs(H) and pr(H)['mn']==37 and pr(H)['mq']==4 and pr(H)['mt']>now-1000,pr(H))
ago(H,20);run(5);inn(H);left(4);put(1);ck('한 통도 안 열었으면 끝내지 않고 이어서 잼',not hs(H) and pr(H)['mn']==37 and pr(H)['mq']==5 and '5번 검사했어요' in card(H),pr(H))
ago(H,20);inn(H);left(7);put(1);ck('처음보다 많이 남았다고 하면 기록 없이 다시 시작',not hs(H) and pr(H)['mn']==42 and pr(H)['mq']==8 and qty(H)==8,pr(H))
kit();begin(H,0);ck('안 뜯은 통이 0이면',' 다음에 들어오면 그때부터' in card(H) and '주문 필요' in card(H),card(H));ago(H,9);run(20);inn(H);ck('  들어올 때 안 물어봄',on('iSheet') and not on('ask'));put(2);ck('  그때부터 잼',pr(H)['mn']==27 and pr(H)['mq']==2 and not hs(H),pr(H))
a.ext('DELETE',CN);pg.wait_for_timeout(80);run(3);ck('서버 횟수가 0부터 다시 시작해도 음수가 안 됨','3번 검사했어요' in card(H),card(H))
# --- 서버 PC가 시험 모드일 때 시작해도 숫자가 맞게 ---
kit(cd(run=None));begin(H,3);k=pid(H);a.ext('PATCH','core/products/'+k,{'mt':now-14*DAY,'mi':now-14*DAY});pg.wait_for_timeout(80);ck('시험 모드라 2주째 횟수가 안 오면 알려 줌',pr(H)['mn']==0 and '아직 한 번도 안 왔어요' in card(H) and '시험 모드' in card(H),card(H))
inn(H);ck('  그사이 들어와도 남은 통을 안 물어보고 기록도 안 남김',on('iSheet') and not on('ask'));put(1);ck('  통 수만 맞춤',pr(H)['mq']==4 and not hs(H) and pr(H)['mw']==1,pr(H));pg.click(f'[data-mkop="{k}"]');a.idle()
run(1);a.idle();p=pr(H);ck('첫 횟수가 온 때부터, 그때 안 뜯은 통 수로 잼','mw' not in p and p['mt']>now-1000 and p['mq']==3 and p['mn']==0 and '1번 검사했어요' in card(H) and '시험 모드' not in card(H),p)
kit();begin(H,2);ago(H,3);ck('세던 것이 며칠째 0번이면 연결을 보라고 알려 줌','며칠째 한 번도' in card(H),card(H));ago(H,20);inn(H);left(0);put(2);ck('  한 번도 안 세어진 기간은 기록으로 안 남김',not hs(H) and pr(H)['mq']==2,pr(H))
# --- 새 통 열기 · 폐기 ---
kit();begin(H,3);k=pid(H);pg.click(f'[data-mkop="{k}"]');a.idle();ck('새 통 열기: 안 뜯은 통만 줄고 재는 것은 그대로',qty(H)==2 and pr(H)['mq']==3 and '2개 남음' in tx('toastT'));pg.click(f'[data-mkop="{k}"]');a.idle();pg.click('#toastU');a.idle();ck('  취소',qty(H)==2)
ago(H,14);run(40);inn(H);ck('  열 때마다 눌렀으면 남은 통 수가 채워져 있음',pg.input_value('#askN')=='2');btn('#askBtns','확인하고 입고');put(1);ck('  1통으로 40번',hs(H)[0]['q']-hs(H)[0]['l']==1 and pr(H)['mq']==3)
l=[i for i,v in C()['lots'].items() if v['pid']==k and v['qty']>0][0];g=a.js("l=>window.__t.changeLot(l,-1,'dis')",l);a.idle();ck('버린 통은 검사에 쓴 통으로 안 셈',pr(H)['mq']==2 and qty(H)==2,pr(H));a.js("g=>window.__t.undoLog(g)",g);a.idle();ck('  폐기를 취소하면 되돌림',pr(H)['mq']==3)
for _ in range(3):pg.click(f'[data-mkop="{k}"]');a.idle()
ck('다 열면 주문 필요',a.js("k=>window.__t.stat(k).need",k) and '주문 필요' in card(H));pg.click(f'[data-mkop="{k}"]');ck('  더 없으면 알려 줌','안 뜯은 통이 없는' in tx('toastT') and qty(H)==0)
# --- 바코드 ---
kit();begin(H,2);X='0'+gtin('869000000009');a.scan(X,2800);ck('모르는 바코드: 등록 창에서 이 용액에 붙일 수 있음',on('pSheet'));pg.locator('#pKind [data-v=kit]').evaluate('b=>b.click()');pg.wait_for_timeout(80)
ck('  CBC는 다른 키트에 연결할 수 없음(횟수가 끊기지 않게)',pg.locator('#pLisC [data-lk="BC2800|run"]').count()==0 and pg.locator('#pLisC [data-lk="NX700|CRE-PS"]').count()==1);pg.locator('#pLisC [data-lo]',has_text=H).click();btn('#askBtns','맞아요');ck('  몇 통짜리인지 한 번 물어봄','몇 통 들어 있나요' in tx('askT'));btn('#askBtns','기억하기');put(1);ck('  붙으면서 입고',qty(H)==3 and pr(H)['mq']==3 and not hs(H),pr(H))
ago(H,40);run(90);a.scan(f'01{X}17290831');ck('다음부터는 찍기만: 남은 통 수를 묻고',on('ask') and '90번' in tx('askP'),tx('askP'));left(0);a.idle();ck('  기한이 든 바코드는 바로 입고 + 기록',qty(H)==1 and hs(H)[0]['e']-hs(H)[0]['m']==90 and '한 통에 30번' in tx('toastT'),tx('toastT'));a.scan(f'01{X}17290831');btn('#askBtns','다른 상자예요');a.idle();ck('  이어서 찍은 통은 남은 수를 안 물어봄',qty(H)==2 and pr(H)['mq']==2 and not on('ask') and len(hs(H))==1,pr(H))
a.js("()=>window.__t.setMode('open')");a.scan(f'01{X}17290831');a.idle();ck('  [개봉]으로 찍어도 한 통 빠짐',qty(H)==1 and pr(H)['mq']==2,qty(H));a.js("()=>window.__t.setMode('in')")
# --- QR 스티커 ---
a.scan('KIT-BC2800-RUN');ck('QR 스티커: 용액이 하나면 바로 그 입고',on('iSheet') and H in tx('iTitle'));pg.click('#inf [data-close]');begin('CBC 용혈제',1);ck('둘째 용액은 따로 잼',pr('CBC 용혈제')['mn']==pr(H)['mn'] and pg.locator('.mkc').count()==2);pg.locator('#list [data-mkgo]').click();ck('  이미 만든 이름은 고르는 칸에서 빠짐',pg.locator('#mChips [data-n="CBC 희석액"]').count()==0 and pg.locator('#mChips [data-n="CBC 세척액"]').count()==1);pg.fill('#mName','cbc희석액');pg.fill('#mQty','1');pg.click('#mf .pri');ck('  같은 이름은 안 만들어짐','같은 이름' in tx('mExpH'));pg.click('#mf [data-close]')
a.scan('KIT-BC2800-RUN');ck('  둘이면 어느 용액인지 물어봄',on('ask') and '어느 용액' in tx('askT'));btn('#askBtns','CBC 용혈제');ck('  고른 것의 입고',on('iSheet') and 'CBC 용혈제' in tx('iTitle'));pg.click('#inf [data-close]');n0=pr(H)['mn'];run(4);ck('CBC 한 번이 두 용액에 다 세어짐',all('4번 검사했어요' in card(x) for x in (H,'CBC 용혈제')),card(H))
# --- 다른 화면 ---
t=tx('list');ck('키트 탭: 따로 모이고 다른 키트는 그대로','횟수 재는 용액 2종' in t.replace('\n',' ') and 'BUN 슬라이드' in t and '저절로 빠져요' in t and pg.locator('[data-mkit="BC2800|run"]').count()==0,t[:500])
pg.click(f'.mkc [data-opx="{pid(H)}"]');ck('  누르면 펼쳐져 자리·개수를 고침',pg.locator('#list .op').count()==1 and '안 뜯은 통' in pg.inner_text('#list .op'),pg.locator('#list .op').count());pg.click('#list .op [data-opd]');ck('  자세히: 헷갈리는 칸은 안 보임',on('pSheet') and pg.is_hidden('#pHowB') and pg.is_hidden('#pKitBox'));pg.click('#pOk');a.idle();ck('  저장해도 재던 것은 그대로',pr(H)['mn']==n0 and pr(H)['mk']==K and pr(H)['per']==1,pr(H))
a.js("()=>window.__t.openP('pKit',null)");ck('  다른 키트의 창은 예전 그대로',pg.is_visible('#pHowB') and pg.is_visible('#pKitBox'));pg.click('#pf [data-close]');tab()
pg.click('[data-kcgo]');t=tx('kcB').replace('\n',' ');ck('재고조사: 재는 용액은 빠지고 안내만','CBC · BC-2800' not in t and 'CBC 용액 2종은' in t and H not in t and '저절로 빠지는 키트 30종' in t,t[:500]);pg.click('#kcX')
a.js("()=>document.querySelectorAll('button').forEach(b=>/정리표/.test(b.textContent)&&b.click())");pg.wait_for_timeout(100);pg.click('[data-rp=kit]');pg.wait_for_timeout(100);t=tx('rpB').replace('\n',' ');ck('정리표에도 통으로 나옴',H in t and '1통' in t and '30번' in t,t[-700:]);pg.click('[data-rp=rule]');ck('  직원 규칙에 한 줄','CBC 용액' in tx('rpB'))
# --- 그만두기 ---
kit();begin(H,2);pg.click(f'[data-mkv="{pid(H)}"]');btn('#nmBox','재기 그만두기');btn('#askBtns','그만두기');a.idle();p=pr(H);ck('그만두면 재던 것만 지워지고 통 수는 남음',not [x for x in p if x in ('mk','mw','mt','mn','mq','mh')] and qty(H)==2,p);run(1);ck('  CBC는 다시 새 항목 알림으로',pg.is_visible('#kitUnk'))
# --- 예전에 CBC를 연결한 키트가 있을 때 ---
kit(cd(run=None,P={'pC':{'name':'CBC 시약','kit':True,'per':100,'unit':'개','min':23,'noOrd':False,'lis':{K:1}}},L={'lC':{'pid':'pC','exp':'2099-12-31','qty':180}}));pg.click('[data-kcgo]');ck('재고조사의 CBC 줄에서도 시작',pg.locator('#kcB [data-mkgo]').count()==1);pg.click('#kcB [data-mkgo]');ck('  이미 연결된 키트가 있으면 미리 알려 줌',on('mSheet') and "'CBC 시약'" in tx('mNote'),tx('mNote'));pg.fill('#mName',H);pg.fill('#mQty','2');pg.click('#mf .pri');a.idle();c=C()['products']['pC'];ck('  연결을 풀어 서버 PC가 횟수를 쌓게 함, 개수는 그대로','lis' not in c and c['noOrd'] is True and C()['lots']['lC']['qty']==180 and pr(H)['mk']==K,c)
kit(cd(P={'pC':{'name':'CBC 시약','kit':True,'per':100,'unit':'개','lis':{K:1}}}));ck('재지 않고 연결만 한 병원은 예전 그대로',pg.locator('#list h3.rg').count()==0 and 'CBC 시약' in tx('list') and pg.locator('.mkc').count()==0)
end()
