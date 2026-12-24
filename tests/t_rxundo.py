"""처방 자동 차감 [취소]: 소수 알 · 기한이 다른 두 로트 · 재고 부족 · 사이에 다른 처방 · 여러 칸 한 번에 온 소식"""
from common import *
import random
DAY=864e5;SEQ=[0]
def base(acc=0,q=((5,'2027-05-31'),(50,'2028-05-31')),**k):
    return {'core':{'products':{'pA':{'name':'후라시닐정 250','mode':'scan','min':20,'noOrd':False,'unit':'알','pill':True,'per':100,'rx':{'Metro 250mg':1},'rxAcc':acc,'chk':now-9*DAY,'cq':sum(n for n,_ in q),'ci':0,**k}},'lots':{f'l{i+1}':{'pid':'pA','exp':e,'lot':'','qty':n} for i,(n,e) in enumerate(q)}},'logs':{}}
def plan(core,ea,t=None):
    """서버 PC(sb-recv.ps1 Rs-Plan)와 같은 계산 → 여러 칸 한 번에 쓸 것"""
    U=int(ea*100+.5);p=core['products']['pA'];a0=p.get('rxAcc',0);tot=a0+U;n=tot//100;a1=tot-n*100;left=n;rows=[];any_=None;SEQ[0]+=1;t=t or now+SEQ[0]*1000;g='gR%d%03d'%(t,SEQ[0])
    for i,l in sorted(core['lots'].items(),key=lambda x:x[1]['exp']):
        any_=any_ or (i,l)
        if left<=0 or l['qty']<=0: continue
        k=min(left,l['qty']);rows.append((i,l['exp'],k,l['qty']));left-=k
    taken=n-left
    if left>0:a1=99
    if not rows:rows=[(any_[0],any_[1]['exp'],0,any_[1]['qty'])] if any_ else [('','',0,0)]
    w={'core/products/pA/rxAcc':a1}
    for j,(i,e,k,f) in enumerate(rows):
        if k:w[f'core/lots/{i}/qty']={'.sv':{'increment':-k}}
        r={'t':t,'type':'open','pid':'pA','lid':i,'d':-k,'from':f,'to':f-k,'name':'후라시닐정 250','exp':e,'grp':g,'by':'처방 자동'}
        if not j:r.update(rxU=U,**({'rxE':taken*100+a1-a0,'rxS':left} if left>0 else {}))
        w['logs/'+(g if not j else g+'b'+i)]=r
    return g,w
def rx(ea,t=None):
    g,w=plan(C(),ea,t);a.ext('MULTI','',w);return g
val=lambda c:sum(l['qty'] for l in c['lots'].values())*100-c['products']['pA'].get('rxAcc',0)
qs=lambda:[C()['lots'][k]['qty'] for k in sorted(C()['lots'])]
def undo(g):a.js("async g=>{const t=window.__t;t.setTab('log');await new Promise(r=>setTimeout(r,250));t.undoLog(g);t.render()}",g);a.idle()
log=lambda:pg.inner_text('#list')
# --- 여러 칸 한 번에 온 소식 ---
start('in',base());a.js("()=>window.__t.setTab('order')");g=rx(6);pg.wait_for_timeout(350);x=a.js("()=>window.__t.stat('pA').tot");ck('서버 PC가 여러 칸을 한 번에 써도 화면 개수가 바로 바뀜',x==49 and qs()==[0,49],(x,qs()))
# --- 두 로트 ---
a.js("()=>window.__t.setTab('log')");pg.wait_for_timeout(500);t=log();ck('기한이 달라 두 줄로 빠진 처방도 기록은 한 줄',t.count('후라시닐정')==1 and '처방 -6' in t and '외 1' in t and '처방 6알' in t,t[:300])
pg.click(f'[data-undo="{g}"]');ck('  취소 전에 지금 → 취소 뒤 개수를 보여 줌','지금 49알 → 55알이 돼요' in tx('askP') and '맞춘 적이' not in tx('askP'),tx('askP'));btn('#ask','차감 취소');a.idle();ck('  두 로트 모두 원래대로',qs()==[5,50] and C()['products']['pA']['rxAcc']==0,qs());ck('  두 줄 다 취소됨으로',all(v.get('undone') for v in a.get()['logs'].values()) and '취소됨' in log())
# --- 소수 알 ---
start('in',base(40));g=rx(2.7);ck('2.7알(모아 둔 0.4알) → 3알 빠지고 0.1알 남음',qs()==[2,50] and C()['products']['pA']['rxAcc']==10);undo(g);ck('  취소: 3알과 모아 둔 0.4알이 돌아옴',qs()==[5,50] and C()['products']['pA']['rxAcc']==40,(qs(),C()['products']['pA']['rxAcc']))
start('in',base(10));g1=rx(.6);g2=rx(.5);ck('0.6알·0.5알: 두 번째에 1알 빠짐',qs()==[4,50] and C()['products']['pA']['rxAcc']==20);undo(g1);ck('  먼저 나간 0.6알만 취소: 1알이 돌아오고 0.6알 남음(예전엔 1알이 더 빠졌음)',qs()==[5,50] and C()['products']['pA']['rxAcc']==60,(qs(),C()['products']['pA']['rxAcc']))
start('in',base(90));g1=rx(.1);g2=rx(.99);undo(g1);ck('반대로 모아 둔 게 넘칠 때: 재고는 그대로, 모아 둔 알만 줄어듦',qs()==[4,50] and C()['products']['pA']['rxAcc']==89,(qs(),C()['products']['pA']['rxAcc']))
# --- 재고 부족 ---
start('in',base(20,((3,'2027-05-31'),)));g=rx(10);ck('재고 3알에 10알 처방: 있는 만큼만',qs()==[0] and C()['products']['pA']['rxAcc']==99);a.js("()=>window.__t.setTab('log')");pg.wait_for_timeout(400);ck('  기록에 7알 못 뺐다고 나옴','재고가 모자라 7알은 못 뺐어요' in log(),log()[:300]);undo(g);ck('  취소: 실제로 뺀 3알만 돌아옴(예전엔 엉뚱한 개수)',qs()==[3] and C()['products']['pA']['rxAcc']==20,(qs(),C()['products']['pA']['rxAcc']))
start('in',base(0,((0,'2027-05-31'),)));g=rx(2);undo(g);ck('재고 0에서 나간 처방 취소: 모아 둔 알만 0으로',qs()==[0] and C()['products']['pA']['rxAcc']==0,(qs(),C()['products']['pA']['rxAcc']))
d=base();d['core']['lots']={};start('in',d);g=rx(2);a.js("()=>window.__t.setTab('log')");pg.wait_for_timeout(400);ck('재고 줄이 아예 없던 처방도 기록에 나옴','2알은 못 뺐어요' in log(),log()[:200]);undo(g);ck('  취소해도 오류 없음',C()['products']['pA']['rxAcc']==0 and all(v.get('undone') for v in a.get()['logs'].values()))
# --- 그 뒤에 개수를 맞췄을 때 ---
start('in',base());g=rx(6,now-3600e3);a.ext('PATCH','core/products/pA',{'chk':now-600e3});a.js("()=>window.__t.setTab('log')");pg.wait_for_timeout(500);pg.click(f'[data-undo="{g}"]');ck('나간 뒤에 개수를 맞춘 약이면 알려 줌','개수를 맞춘 적이 있어요' in tx('askP'),tx('askP'));btn('#ask','아니요') if '아니요' in tx('ask') else pg.keyboard.press('Escape')
# --- 사람이 찍은 기록 취소는 그대로 ---
start('in',base());a.js("()=>window.__t.changeLot('l1',-2,'open')");a.idle();g=[k for k in a.get()['logs']][0];undo(g);ck('사람이 찍은 개봉 취소는 예전과 같음',qs()==[5,50])
# --- 마구잡이 120번: 어느 처방을 취소해도 그 처방이 바꾼 만큼만 정확히 돌아오나 ---
random.seed(7);bad=[]
for n in range(30):
    start('in',base(random.randrange(100),tuple((random.randrange(0,9),f'202{7+i}-05-31') for i in range(3))));H=[]
    for _ in range(4):
        v0=val(C());g=rx(random.choice([.25,.5,1,1.33,2.6,4.04,7,.01,3.99]));H.append((g,v0-val(C())))
    random.shuffle(H);pg.wait_for_timeout(60);a.js("async()=>{window.__t.setTab('log');await new Promise(r=>setTimeout(r,120))}")
    for g,e in H:
        v0=val(C());a.js("g=>window.__t.undoLog(g)",g);a.idle();c=C();ac=c['products']['pA']['rxAcc']
        if val(c)!=v0+e or not 0<=ac<=99 or min(qs())<0:bad.append((n,g,e,v0,val(c),ac,qs()))
ck('마구잡이 처방 120건을 아무 순서로 취소해도 정확히 돌아옴',not bad,bad[:3])
end()
