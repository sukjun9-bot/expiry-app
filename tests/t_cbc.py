"""🔢 CBC 용액(Diluent·Lyse·Rinse) 재기: 들어온 때부터 다음에 들어올 때까지 CBC를 몇 번 했는지 → 한 통에 몇 번 · 취소·고치기 · 그만두기"""
from cbc import *
# --- 켜기 전에는 그대로 ---
kit();ck('켜기 전: 단추만 있고 아무것도 저장 안 함',pg.locator('#list [data-mkgo]').count()==1 and pg.locator('.mkc').count()==0 and not [l for l in a.log() if l['m']!='GET'],a.log())
ck('  새 검사 항목 알림은 그대로',pg.is_visible('#kitUnk') and '1개' in tx('kitUnk'));pg.click('#kitUnk');ck('  알림에서도 재기를 시작할 수 있음',pg.is_visible('#kMk'));pg.click('#kMk');pg.wait_for_timeout(80);ck('  시작 창이 열림',on('mSheet') and not on('kSheet'))
t=tx('mRows').replace('\n',' ');ck('  세 용액이 통에 적힌 이름으로 한 화면에',all(x in t for x in ('Diluent 희석액','Lyse 용혈제','Rinse 세척액')) and pg.locator('#mRows .mr').count()==3 and '오류나 세척' in tx('mSheet'),t)
pg.click('#mf .pri');ck('빈칸이면 알려 줌','없으면 0' in tx('mH') and not pid(H));pg.fill('#mgLYSE','30');pg.click('#mf .pri');ck('  날수만 적어도','Lyse의 안 뜯은 통 수' in tx('mH') and not pid(Y),tx('mH'));pg.fill('#mgLYSE','')
# --- 시작 ---
pg.fill('#mqDILUENT','3');pg.click('#mf .pri');a.idle();p=pr(H);ck('시작: 통으로 세는 키트, 그때의 횟수를 적어 둠',p['kit'] and p['unit']=='통' and p['per']==1 and p['mk']==K and p['mn']==7 and p['mq']==3 and p['mw']==1 and p['ms']=='DILUENT' and 'lis' not in p and qty(H)==3,p);ck('  비워 둔 용액은 안 만듦',not pid(Y) and not pid(R) and 'Lyse·Rinse도 재기' in tx('list'))
ck('  다른 알림에서 빠짐(두 번 안 물어봄)',pg.is_hidden('#kitUnk'));ck('  카드','안 뜯은 3통' in card(H) and '아직 세기 전' in card(H) and '세기 시작하면 그날부터' in card(H),card(H))
run(1);run(1);a.idle();ck('CBC를 할 때마다 바로 늘어남','2번 검사했어요' in card(H) and '언제 주문할지 재는 중' in card(H) and '두 번째 통부터' in card(H) and 'mw' not in pr(H),card(H));a.log('clear');run(1);run(-1);a.idle();ck('  그 뒤로는 검사마다 앱이 저장하는 것이 없음(트래픽)',not [l for l in a.log() if l['m']!='GET'],a.log())
inn(H);ck('같은 날 이어서 들어온 통은 안 물어봄',on('iSheet') and not on('ask') and '통 수' in tx('inf') and pg.is_hidden('#iPerB'));put(1);ck('  시작 통 수에 더해짐',pr(H)['mq']==4 and not hs(H) and qty(H)==4,pr(H))
# --- 다음에 들어올 때 ---
ago(H,56);run(130);ck('56일 뒤','132번 검사했어요' in card(H) and not need(H),card(H))
inn(H);ck('입고 전에 남은 통 수를 물어봄',on('ask') and '안 뜯은 통이 몇 개' in tx('askT') and '4통으로 시작해서 CBC를 132번' in tx('askP') and pg.input_value('#askN')=='',tx('askP'))
btn('#askBtns','확인하고 입고');ck('  안 적으면 넘어가지 않음',on('ask'));btn('#askBtns','취소');ck('  취소하면 아무것도 안 바뀜',not on('iSheet') and qty(H)==4 and not hs(H))
inn(H);left(1);ck('  남은 통 수로 재고도 맞춤(4 → 1)',on('iSheet') and qty(H)==1 or (a.idle() or qty(H)==1),qty(H));put(2);h=hs(H);ck('기록: 3통으로 132번',len(h)==1 and h[0]['q']==4 and h[0]['l']==1 and h[0]['e']-h[0]['m']==132,h)
ck('  새로 재기 시작(남은 1 + 새 2)',pr(H)['mq']==3 and pr(H)['mn']==139 and qty(H)==3,pr(H));ck('  한 통에 44번이라고 알려 줌','지난번 3통으로 CBC 132번(한 통에 44번)' in tx('toastT'),tx('toastT'))
ck('  카드에 평균과 지난번','한 통에 평균 44번' in card(H) and '3통으로 132번 (10/30~12/25)' in card(H).replace(MDS,'10/30~12/25'),card(H))
w=when(132/3.5,132,56,3.5);ck('  언제 주문하고 언제 떨어지는지',dt(w[0])+' 주문하면 돼요' in card(H) and dt(w[1])+' 떨어져요' in card(H) and 35<w[0]<45 and 50<w[1]<60,(w,card(H)))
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
kit();begin(H,0);ck('안 뜯은 통이 0이면 바로 주문 필요','안 뜯은 통이 없어요' in card(H) and '지금 주문하세요' in card(H) and need(H),card(H));ago(H,9);run(20);inn(H);ck('  들어올 때 안 물어봄',on('iSheet') and not on('ask'));put(2);ck('  그때부터 잼',pr(H)['mn']==27 and pr(H)['mq']==2 and not hs(H),pr(H))
a.ext('DELETE',CN);pg.wait_for_timeout(80);run(3);ck('서버 횟수가 0부터 다시 시작해도 음수가 안 됨','3번 검사했어요' in card(H),card(H))
# --- 서버 PC가 시험 모드일 때 시작해도 숫자가 맞게 ---
kit(cd(run=None));begin(H,3);k=pid(H);a.ext('PATCH','core/products/'+k,{'mt':now-14*DAY,'mi':now-14*DAY});pg.wait_for_timeout(80);ck('시험 모드라 2주째 횟수가 안 오면 알려 줌',pr(H)['mn']==0 and '아직 한 번도 안 왔어요' in card(H) and '시험 모드' in card(H),card(H))
inn(H);ck('  그사이 들어와도 남은 통을 안 물어보고 기록도 안 남김',on('iSheet') and not on('ask'));put(1);ck('  통 수만 맞춤',pr(H)['mq']==4 and not hs(H) and pr(H)['mw']==1,pr(H));tapn(H)
run(1);a.idle();p=pr(H);ck('첫 횟수가 온 때부터, 그때 안 뜯은 통 수로 잼','mw' not in p and p['mt']>now-1000 and p['mq']==3 and p['mn']==0 and '1번 검사했어요' in card(H) and '시험 모드' not in card(H),p)
kit();begin(H,2);ago(H,6);ck('세던 것이 며칠째 0번이면 연결을 보라고 알려 줌','일째 CBC가 안 세어졌어요' not in card(H),card(H));a.ext('PATCH',CN,{'t':now-5*DAY});pg.wait_for_timeout(80);ck('  마지막 검사가 5일 전','5일째 CBC가 안 세어졌어요' in card(H),card(H));ago(H,20);inn(H);left(0);put(2);ck('  한 번도 안 세어진 기간은 기록으로 안 남김',not hs(H) and pr(H)['mq']==2,pr(H))
# --- 새 통 열기 · 폐기 ---
kit();begin(H,3);k=pid(H);tapn(H);ck('새 통 열기: 안 뜯은 통만 줄고 재는 것은 그대로',qty(H)==2 and pr(H)['mq']==3 and '2개 남음' in tx('toastT'));tapn(H);pg.click('#toastU');a.idle();ck('  취소',qty(H)==2)
ago(H,14);run(40);inn(H);ck('  열 때마다 눌렀으면 남은 통 수가 채워져 있음',pg.input_value('#askN')=='2');btn('#askBtns','확인하고 입고');put(1);ck('  1통으로 40번',hs(H)[0]['q']-hs(H)[0]['l']==1 and pr(H)['mq']==3)
l=[i for i,v in C()['lots'].items() if v['pid']==k and v['qty']>0][0];g=a.js("l=>window.__t.changeLot(l,-1,'dis')",l);a.idle();ck('버린 통은 검사에 쓴 통으로 안 셈',pr(H)['mq']==2 and qty(H)==2,pr(H));a.js("g=>window.__t.undoLog(g)",g);a.idle();ck('  폐기를 취소하면 되돌림',pr(H)['mq']==3)
for _ in range(3):tapn(H)
ck('다 열면 주문 필요',a.js("k=>window.__t.stat(k).need",k) and '주문 필요' in card(H));pg.click(f'[data-mkop="{k}"]');ck('  0개인데 또 열면 입고부터 하라고 알려 주지만 막지는 않음','0통으로 적혀 있었으니' in tx('askP') and '[입고]를 빠뜨린' in tx('askP') and pg.input_value('#askN')=='0',tx('askP'));btn('#askBtns','뜯었어요');a.idle();ck('  재고는 0 그대로, 연 것은 기록',qty(H)==0 and pr(H)['mo']['f']==1 and '새 통을 뜯었어요' in tx('toastT'),pr(H));pg.click('#toastU');a.idle();ck('  취소하면 그대로',qty(H)==0,qty(H))
# --- 그만두기 ---
kit();begin(H,2);pg.click(f'[data-mkv="{pid(H)}"]');btn('#nmBox','재기 그만두기');btn('#askBtns','그만두기');a.idle();p=pr(H);ck('그만두면 재던 것만 지워지고 통 수는 남음',not [x for x in p if x in ('mk','mw','mt','mn','mq','mh','mo','mg')] and qty(H)==2,p);run(1);ck('  CBC는 다시 새 항목 알림으로',pg.is_visible('#kitUnk'));k=pid(H);pg.locator('#list [data-mkgo]').first.click();ck('  다시 재면 같은 용액으로 이어짐(두 개가 안 됨)',pg.input_value('#mqDILUENT')=='2');pg.fill('#mqDILUENT','3');pg.click('#mf .pri');a.idle();ck('  통 수도 맞춤',pid(H)==k and pr(H)['mk']==K and pr(H)['mq']==3 and qty(H)==3 and sum(v['name']==H for v in C()['products'].values())==1,pr(H))
# --- 예전에 CBC를 연결한 키트가 있을 때 ---
kit(cd(run=None,P={'pC':{'name':'CBC 시약','kit':True,'per':100,'unit':'개','min':23,'noOrd':False,'lis':{K:1}}},L={'lC':{'pid':'pC','exp':'2099-12-31','qty':180}}));pg.click('[data-kcgo]');ck('재고조사의 CBC 줄에서도 시작',pg.locator('#kcB [data-mkgo]').count()==1);pg.click('#kcB [data-mkgo]');ck('  이미 연결된 키트가 있으면 미리 알려 줌',on('mSheet') and "'CBC 시약'" in tx('mNote'),tx('mNote'));pg.fill('#mqDILUENT','2');pg.click('#mf .pri');a.idle();c=C()['products']['pC'];ck('  연결을 풀어 서버 PC가 횟수를 쌓게 함, 개수는 그대로','lis' not in c and c['noOrd'] is True and C()['lots']['lC']['qty']==180 and pr(H)['mk']==K,c)
kit(cd(P={'pC':{'name':'CBC 시약','kit':True,'per':100,'unit':'개','lis':{K:1}}}));ck('재지 않고 연결만 한 병원은 예전 그대로',pg.locator('#list h3.rg').count()==0 and 'CBC 시약' in tx('list') and pg.locator('.mkc').count()==0)
end()
