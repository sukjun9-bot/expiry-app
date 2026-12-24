"""묶음(10병 등) 바코드와 낱개 바코드: 구분해서 세기, 처음 한 번만 묻기, 묶음과 낱개를 섞어 찍었을 때"""
from common import *
G1='0'+A;K=g14(1,A);U='0'+gtin('869055500001')          # 낱개 / 앞자리 1이 붙은 묶음 / 전혀 다른 번호
def ed(solo=True,**x):
    d=data();P=d['core']['products'];L=d['core']['lots'];del P['pBox'];del L['l1']
    P['e1']={'name':'트리세프점안액 5ml','gtin':G1,'min':10,'noOrd':False,'mode':'count' if solo else 'scan','solo':solo,'eye':'drop','unit':'병',**x};L['e1a']={'pid':'e1','exp':'2028-07-31','lot':'AB12','qty':3};return d
Q=lambda:sum(l['qty'] for l in C()['lots'].values() if l['pid']=='e1')
two=lambda g,sn='':f'01{g}17280731'+'10AB12'+((GS+'21'+sn) if sn else '')
go=lambda:(pg.click('#inf button[type=submit]'),a.idle())
# --- 앞자리가 붙은 묶음 번호(14자리) ---
start('in',ed());a.scan(two(K,'BOX0000001'));ck('묶음 바코드 → 몇 병인지 한 번 물어봄',on('ask') and '몇 병 들어' in tx('ask'),tx('ask'));pg.click('#askNC [data-n="10"]');btn('#ask','기억하고 입고')
ck('  입고 창에 묶음이라고 알려 줌',on('iSheet') and tx('iQtyL')=='묶음 수' and '10병 묶음' in tx('iBun') and '3 → 13병' in tx('iBun'),(tx('iQtyL'),tx('iBun')));pg.fill('#iQty','2');ck('  묶음 2개면 20병이라고 바로 보여 줌','20병 더해져요' in tx('iBun'),tx('iBun'));pg.fill('#iQty','1');go();ck('  +10병',Q()==13,Q())
a.scan(two(K,'BOX0000002'));ck('다음부터는 안 물어보고 바로 묶음으로',on('iSheet') and '13 → 23병' in tx('iBun'));go();ck('  +10병',Q()==23,Q())
a.scan(two(G1,'ONE0000001'));ck('묶음을 찍고 그 안의 낱개를 또 찍으면 물어봄',on('ask') and '묶음 안에 든' in tx('askT'),tx('ask'));btn('#ask','묶음에 든 거예요');a.idle();ck('  추가 안 함',Q()==23 and not on('iSheet'))
a.scan(two(G1,'ONE0000002'));btn('#ask','따로 온 거예요');ck('  따로 온 거면 낱개로 입고',on('iSheet') and tx('iQtyL')=='병 수' and pg.is_hidden('#iBun'));go();ck('  +1병',Q()==24,Q());a.scan(two(G1,'ONE0000003'));ck('  한 번 답하면 이어서 안 물어봄',on('iSheet') and not on('ask'));go();ck('  +1병',Q()==25,Q())
# --- 낱개를 먼저 찍고 묶음을 찍음 ---
D2=lambda:ed(codes={K:{'n':10}})
start('in',D2())
for i in (1,2,3):a.scan(two(G1,f'ONE000000{i}'));go()
ck('낱개 3병 입고',Q()==6);a.scan(two(K,'BOX0000009'));ck('낱개 뒤에 묶음을 찍으면 겹치는지 물어봄',on('ask') and '3병을 넣었어요' in tx('ask'),tx('ask'));btn('#ask','묶음에서 꺼낸 거예요');ck('  입고 창까지는 낱개 기록 그대로',on('iSheet') and Q()==6);go();c=C();ck('  낱개 3건은 취소되고 묶음 10병만',Q()==13 and sum(1 for g in a.get()['logs'].values() if g.get('undone'))==3 and 'ONE0000001' not in c['lots']['e1a'].get('serials',[]),(Q(),c['lots']))
start('in',D2());a.scan(two(G1,'ONE0000001'));go();a.scan(two(K,'BOX0000009'));btn('#ask','묶음에서 꺼낸 거예요');pg.click('#iSheet [data-close]');a.idle();ck('  입고 창에서 취소하면 낱개 기록도 그대로',Q()==4 and not any(g.get('undone') for g in a.get()['logs'].values()),Q())
# --- 포장 번호만 다른 13자리 묶음 ---
start('in',ed());a.scan('0'+B,700);btn('#ask','같은 약이에요');ck('포장 번호만 다른 묶음 → 같은 약인지 + 몇 병인지',on('ask') and '몇 병 들어' in tx('askT'),tx('ask'));pg.click('#askNC [data-n="10"]');btn('#ask','기억하기');ck('  입고 창(묶음)',on('iSheet') and '10병 묶음' in tx('iBun'));pg.click('#iChips button');go();c=C();ck('  +10병, 다음을 위해 기억',Q()==13 and c['products']['e1']['codes']['0'+B]['n']==10,(Q(),c['products']['e1']))
start();a.scan('0'+B,700);btn('#ask','같은 약이에요');ck('정·캡슐은 몇 개인지 묻지 않고 바로 입고 창',on('iSheet') and not on('ask'))
# --- 번호가 전혀 다른 묶음 ---
start('in',ed());a.scan(two(U,'BOX0000001'),900);ck('전혀 다른 번호: 등록 창에 "이름을 쳐서 고르기" 안내',on('pSheet') and pg.is_visible('#pSame'),tx('pSame'));pg.click('#dpX') if on('dpS') else None;pg.click('#pName');pg.keyboard.type('트리세프점',delay=60);pg.wait_for_timeout(400);pg.click('#sug [data-pid=e1]');pg.wait_for_timeout(150);ck('  등록된 약을 고르면 몇 병인지 물어봄',on('ask') and '몇 병 들어' in tx('askT'),tx('ask'));pg.click('#askNC [data-n="10"]');btn('#ask','기억하기');go();ck('  +10병',Q()==13 and len(C()['products'])==5,Q());a.scan(two(U,'BOX0000002'));ck('  다음부터 바로 묶음으로',on('iSheet') and '10병 묶음' in tx('iBun'))
# --- 묶음 바코드로 처음 등록 ---
d=ed();del d['core']['products']['e1'];del d['core']['lots']['e1a'];start('in',d);a.scan(two(U,'BOX0000001'),900);pg.click('#dpX') if on('dpS') else None;pg.fill('#pName','새로운점안액 5ml');pg.wait_for_timeout(200);ck('안약을 새로 등록할 때 낱개인지 묶음인지 고르는 칸',pg.is_visible('#pBunB'));pg.click('#pBunC [data-n="10"]');ck('  10개 입고된다고 보여 줌','= 10개 입고' in tx('pBunH'),tx('pBunH'));pg.click('#pf button[type=submit]');a.idle();c=C();n=[(k,p) for k,p in c['products'].items() if p['name'].startswith('새로운')];ck('  묶음 1개 = 10개',n and n[0][1]['codes'][U]['n']==10 and sum(l['qty'] for l in c['lots'].values() if l['pid']==n[0][0])==10,(n,c['lots']))
start('in',d);a.scan(two(U,'BOX0000001'),900);pg.click('#dpX') if on('dpS') else None;pg.fill('#pName','새약정 5mg');pg.wait_for_timeout(200);ck('  정·캡슐이면 그 칸이 안 보임',pg.is_hidden('#pBunB'))
# --- 정보·개봉·고치기 ---
start('info',D2());a.scan(two(K,'BOX0000001'));ck('정보: 묶음인지 낱개인지',on('nSheet') and '10병 묶음' in tx('nBody') and '한 통에' not in tx('nBody'),tx('nBody'));a.scan(two(G1,'ONE1'));ck('  낱개는 낱개로','낱개 (1병)' in tx('nBody'),tx('nBody'));pg.click('#nSheet [data-nf=x]')
start('open',ed(solo=False,codes={K:{'n':10}}));a.scan(two(K,'BOX0000001'));a.idle();ck('개봉에서 묶음을 찍으면 낱개를 찍으라고 안내',Q()==3 and '묶음 상자' in tx('msg'),tx('msg'))
start('in',ed(solo=False,codes={K:{'n':10}}));a.scan(two(K,'BOX0000001'));a.idle();ck('기한이 든 묶음은 찍기만 하면 +10병',Q()==13 and '+10병' in tx('toast'),(Q(),tx('toast')))
start('in',D2());a.js("()=>window.__t.openP('e1',null)");pg.wait_for_timeout(100);ck('약 정보의 바코드 목록: 묶음·낱개 표시','10병 묶음' in tx('pCodes') and '낱개 (1병)' in tx('pCodes'),tx('pCodes'));pg.click(f'[data-cbun="{K}"]');pg.click('#askNC [data-n="20"]');btn('#ask','저장');a.idle();ck('  묶음 수 고치기',C()['products']['e1']['codes'][K]['n']==20);pg.click(f'[data-cbun="{K}"]');pg.click('#askNC [data-n="1"]');btn('#ask','저장');a.idle();ck('  낱개로 되돌리기','n' not in C()['products']['e1']['codes'][K],C()['products']['e1']['codes'])
end()
