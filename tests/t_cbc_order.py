"""🔢 CBC 용액: 잰 것으로 언제 주문할지 · 새 통 열기 · 통 수 맞추기 · 어림 · 주문서"""
from cbc import *
def rec(n,q,used,runs,dd,new):   # q통으로 시작해 dd일 동안 used통으로 runs번 → 방금 new통 들어온 상태
    begin(n,q);ago(n,dd);run(runs);inn(n);left(q-used);put(new)
def order(n,yes):return need(n)==yes and ('지금 주문하세요' in card(n))==yes and ('주문 필요' in card(n))==yes
def tapn(n):pg.click(f'[data-mkop="{pid(n)}"]');a.idle()
def openc(n):pg.click(f'.mkc [data-opx="{pid(n)}"]');pg.wait_for_timeout(80)
def okc():pg.click('#list .op [data-ckk]');a.idle();tab()
# --- 잰 것으로 날짜 · 알림 ---
kit();rec(H,3,3,150,60,3);w=when(50,150,60,3.5);ck('주문할 날짜: 한 통 50번, 3통 들어온 날',order(H,False) and dt(w[0])+' 주문하면 돼요' in card(H) and dt(w[1])+' 떨어져요' in card(H),(w,card(H)))
ago(H,48);a.log('clear');run(120);w=when(50,270,108,3.5-120/50);ck('  48일 동안 120번(남은 양이 한 통 조금 넘음): 아직',order(H,False) and 1<w[0]<5 and dt(w[0])+' 주문하면 돼요' in card(H),(w,card(H)));run(6);ck('  마지막 통을 열 때가 되면 주문 필요',order(H,True) and '주문 2' in tx('tabKit') and dt(when(50,276,108,3.5-126/50)[1])+' 떨어져요' in card(H),card(H));ck('  알림은 셈으로만, 저장하는 것은 없음(트래픽)',not [l for l in a.log() if l['m']!='GET'],a.log())
ck('  안 뜯은 통이 3개로 적혀 있으니 세어 보라고 함','안 뜯은 통이 정말 3개 있나요' in card(H) and pg.locator('[data-mkc]').count()==1,card(H));pg.click('[data-mkc]');ck('  지금 수가 채워져 있음',pg.input_value('#askN')=='3');btn('#askBtns','저장');a.idle();p=pr(H);ck('  정말 3개면 알림이 꺼지고 지금부터 다시 셈함(재던 것은 그대로)',order(H,False) and p['mo']['q']==3 and p['mo']['b']==p['mn']+126 and p['mq']==3 and '126번' in card(H),p)
ago(H,100);run(126);ck('  또 그만큼 쓰면 다시 뜸',order(H,True));pg.click('[data-mkc]');pg.fill('#askN','1');btn('#askBtns','저장');a.idle();ck('  1개로 고치면 재고도 1, 쓰던 통이 남아 알림은 꺼짐',qty(H)==1 and order(H,False) and '1개로 맞췄어요' in tx('toastT'),card(H));run(20);ck('  쓰던 통(반 통)을 다 쓸 무렵까지',order(H,False),card(H));run(6);ck('  다시 주문 필요',order(H,True) and '정말 1개 있나요' in card(H),card(H))
pg.click('#ordMk');t=tx('oRows').replace('\n',' ');ck('주문서: 왜 떴는지 남은 날로',H in t and '안 뜯은 1통' in t and '일 뒤 떨어져요' in t and '기준' not in t.split(H)[1][:40],t);pg.click('#oCancel')
pg.click(f'[data-ordq="{pid(H)}"]');a.idle();ck('카드에서 바로 주문함','주문했어요' in card(H) and not need(H) and '주문 취소' in card(H),card(H));inn(H);left(1);put(2);ck('  들어오면 풀리고 새 날짜',not pr(H).get('ordAt') and '주문하면 돼요' in card(H),card(H))
ck('다른 약·키트에는 셈이 안 붙음',a.js("()=>['pBox','pPill','pMan','pKit'].every(k=>window.__t.stat(k).mkw===null)"))
# --- 새 통을 열 때마다 누르면 ---
kit();begin(H,4);run(30);tapn(H);p=pr(H);ck('첫 통을 연 때를 적어 둠',p['mo']['f']==1 and p['mo']['q']==3 and p['mo']['k']==1 and p['mo']['b']==37 and '앞 통으로' not in tx('toastT') and '재는 중' in card(H),p);run(48);tapn(H)
ck('두 번째 통부터 한 통에 몇 번인지 바로 나옴','앞 통으로 48번 검사' in tx('toastT') and '한 통에 평균 48번' in card(H) and not hs(H),(tx('toastT'),card(H)));ago(H,31);p=pr(H);w=when(48,78,31,3);ck('  새 통이 꽉 찬 것으로 셈(남은 3통)',p['mo']['q']==2 and p['mo']['f']==1 and dt(w[0])+' 주문하면' in card(H) and dt(w[1])+' 떨어져요' in card(H),(w,card(H)))
pg.click('#toastU');a.idle();q=pr(H);ck('  취소하면 앞 통을 연 때로 돌아감',q['mo']['b']==37 and q['mo']['q']==3 and q['mo']['k']==1 and qty(H)==3 and '재는 중' in card(H),q);tapn(H);run(52);tapn(H);ck('  세 번째: 두 통으로 100번','한 통에 평균 50번' in card(H) and pr(H)['mo']['k']==3,card(H))
ago(H,52);inn(H);ck('  들어올 때 남은 통 수가 채워져 있음',pg.input_value('#askN')=='1');btn('#askBtns','확인하고 입고');put(2);p=pr(H);ck('  들어온 만큼만 더하고, 새 통을 연 때는 그대로',p['mo']['q']==3 and p['mo']['f']==1 and p['mq']==3 and hs(H)[0]['q']-hs(H)[0]['l']==3,p);ck('  기록 + 연 통을 같이 평균((130+100)÷(3+2))','한 통에 평균 46번' in card(H),card(H))
pg.click(f'[data-mkv="{pid(H)}"]');t=tx('nmBox');ck('  기록 화면에도','새 통을 열며 잰 2통으로 100번 → 한 통에 50번' in t and '5통으로 계산' in t,t);pg.locator('.mkr',has_text='새 통을 열며').locator('button').click();a.idle();ck('  빠뜨린 적이 있으면 지울 수 있음',pr(H)['mo']['k']==1 and pr(H)['mo']['q']==3 and '한 통에 평균 43번' in tx('nmBox'),tx('nmBox'));btn('#nmBox','닫기')
# --- [맞아요] · 폐기 ---
ago(H,24);run(60);ck('한 통을 평균보다 오래 써도 안 뜯은 통이 넉넉하면 조용함',order(H,False));openc(H);okc();p=pr(H);ck('  [맞아요]: 센 통 수와 셈이 어긋나면 지금부터 다시 셈함',p['mo']['f']==.5 and p['mo']['q']==3 and qty(H)==3,p);b0=p['mo'];run(5);openc(H);okc();ck('  안 어긋나면 그대로',pr(H)['mo']==b0,pr(H))
l=[i for i,v in C()['lots'].items() if v['pid']==pid(H) and v['qty']>0][0];g=a.js("l=>window.__t.changeLot(l,-1,'dis')",l);a.idle();ck('버린 통은 남은 양에서도 빠짐',pr(H)['mo']['q']==2 and pr(H)['mo']['b']==b0['b'],pr(H));a.js("g=>window.__t.undoLog(g)",g);a.idle();ck('  취소하면 되돌림',pr(H)['mo']['q']==3)
a.ext('PUT','core/lots/lOld',{'pid':pid(H),'exp':'2020-01-31','lot':'','qty':1});pg.wait_for_timeout(80);p0=pr(H);a.js("()=>window.__t.changeLot('lOld',-1,'dis')");a.idle();ck('  재기 전부터 기한이 지나 있던 통은 버려도 셈에 안 걸림',pr(H)['mq']==p0['mq'] and pr(H)['mo']==p0['mo'],pr(H))
# --- 한 통으로 며칠쯤(어림) ---
kit();begin(H,2,60);ck('어림을 적으면 저장, 세기 전에는 날짜를 안 말함',pr(H)['mg']==60 and '주문하면' not in card(H),card(H));run(1);a.idle();t=card(H);ck('  첫날부터 날짜가 나옴(2.5통 × 60일에서 마지막 한 통 60일을 뺌)',any(dt(x)+' 주문하면' in t for x in (90,89.6)) and '60일쯤(적어 준 어림)' in t,t);pg.click(f'[data-mkv="{pid(H)}"]');pg.locator('.mkr',has_text='60일쯤').locator('button').click();pg.fill('#askN','20');btn('#askBtns','저장');a.idle();ck('  기록에서 고침',pr(H)['mg']==20 and '20일쯤' in tx('nmBox'));btn('#nmBox','닫기')
ago(H,40);run(100);ck('  어림으로도 주문 필요가 뜸',order(H,True),card(H));inn(H);left(0);put(3);ck('  잰 것이 생기면 어림은 안 씀','한 통에 평균 51번' in card(H) and '어림' not in card(H),card(H))
# --- 작은 통 · 주문 기준 · 알림 끔 ---
kit();rec(Y,4,4,100,40,4);ago(Y,21);run(50);w=when(25,150,61,2.5);ck('한 통이 2주도 못 가면 떨어지기 2주 전에',w[1]-w[0]>13.9 and w[0]>1 and dt(w[0])+' 주문하면' in card(Y) and not need(Y),(w,card(Y)));run(28);ck('  2주치만 남으면 주문 필요',need(Y) and '지금 주문하세요' in card(Y),card(Y))
kit();rec(Y,3,3,150,60,3);a.ext('PATCH','core/products/'+pid(Y),{'min':1});ago(Y,29);run(70);w=when(50,220,89,3.5-70/50,1);ck('주문 기준을 1통으로 정하면 한 통 더 일찍',1<w[0]<4 and dt(w[0])+' 주문하면' in card(Y),(w,card(Y)));run(6);ck('  안 뜯은 통이 1개 남을 무렵',order(Y,True),card(Y));a.ext('PATCH','core/products/'+pid(Y),{'noOrd':True});pg.wait_for_timeout(80);ck('  알림을 끄면 안 뜨고 그렇다고 적힘',not need(Y) and '알림을 꺼 뒀어요' in card(Y),card(Y))
# --- 시작한 날 통 수를 잘못 적었을 때 ---
kit();begin(H,2);run(1);a.idle();openc(H);pg.click('#list .op [data-ckm][data-v="1"]');okc();ck('시작한 날 늘려 고치면 시작 통 수도 같이',pr(H)['mq']==3 and qty(H)==3,pr(H));pg.click('#toastU');a.idle();ck('  취소하면 둘 다 돌아감',pr(H)['mq']==2 and qty(H)==2,pr(H))
openc(H);pg.click('#list .op [data-ckm][data-v="-1"]');okc();ck('  줄인 것은 쓴 통일 수 있어 시작 통 수는 그대로',pr(H)['mq']==2 and qty(H)==1 and pr(H)['mo']['q']==1,pr(H))
end()
