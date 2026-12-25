"""재고 확인 필요: 언제 뜨나 · 안 뜨나 · 맞아요/고치기 · 오차율 배우기 · 입고·취소·합치기에서 쓴 양이 안 틀어지나"""
from common import *
DAY=864e5
st=lambda pid:a.js("id=>{const x=window.__t.stat(id);return {tot:x.tot,used:x.used,need:x.need,ck:x.ck,early:x.early,ordd:x.ordd}}",pid)
def mk(prod=None,lots=None,**k):
    d=data();c=d['core']
    c['products']={'pA':{'name':'소론도정 5mg','mode':'scan','min':100,'noOrd':False,'unit':'알','pill':True,'per':100,'rx':{'Prednisolone 5mg':1},'chk':now-9*DAY,'cq':600,'ci':0,'spot':'W-1-2',**(prod or {})},
     'pB':{'name':'후라시닐정 250','mode':'scan','min':1,'noOrd':False,'chk':now-9*DAY,'cq':10,'ci':0}};c['lots']=lots or {'l1':{'pid':'pA','exp':'2027-05-31','lot':'','qty':k.get('q',150)},'l2':{'pid':'pB','exp':'2028-01-31','lot':'','qty':k.get('b',5)}}
    return d
# --- 언제 뜨나 ---
start('in',mk(q=400));x=st('pA');ck('넉넉히 남은 약은 안 뜸(6통에서 2통 씀, 4통 남음)',x['ck']=='' and not x['need'],x)
start('in',mk(q=150));x=st('pA');ck('4.5통 쓰고 1.5통 남음(기준 1통): 재고 확인 필요',x['used']==450 and x['ck']=='near' and not x['need'],x)
start('in',mk({'cq':300},q=120));x=st('pA');ck('1.8통만 쓰고 1.2통 남음: 세지 않고 일찍 주문 필요',x['need'] and x['early'] and x['ck']=='',x);ck('  목록에 왜 일찍 떴는지 보임','오차를 생각해 조금 일찍' in tx('list'),tx('list')[:200])
start('in',mk({'cq':300},q=140));x=st('pA');ck('  아직 여유가 있으면 둘 다 안 뜸',not x['need'] and x['ck']=='',x)
start('in',mk(q=90));x=st('pA');ck('기준 아래면 확인 없이 주문 필요',x['need'] and x['ck']=='' and not x['early'],x)
start('in',mk({'ordAt':now-1*DAY},q=150));x=st('pA');ck('주문함으로 표시한 약은 확인을 안 띄움(주문 하루 뒤)',x['ck']=='',x)
start('in',mk({'ordAt':now-6*DAY,'ordQty':300},q=150));x=st('pA');ck('주문 6일째 입고가 없으면: 입고를 안 찍었는지 확인',x['ck']=='in',x)
start('in',mk({'rxAcc':99},q=0));x=st('pA');ck('앱은 0알인데 처방이 나감: 확인 필요',x['ck']=='zero',x)
start('in',mk({'chk':None,'cq':None,'ci':None},q=150));x=st('pA');ck('처방에 연결됐는데 한 번도 안 센 알약: 처음 한 번',x['ck']=='first',x)
start('in',mk({'solo':True},q=150));ck('정기 확인 약은 따로(여기 안 뜸)',st('pA')['ck']=='')
start('in',mk({'eye':'drop'},q=150));ck('안약도 따로',st('pA')['ck']=='')
start('in',mk(b=2));x=st('pB');ck('상자 약: 8상자 쓰고 2상자 남음 → 아직(여유 1상자 안 됨)',x['used']==8 and x['ck']=='',x)
d=mk(b=2);d['core']['products']['pB']['cq']=12;start('in',d);x=st('pB');ck('  10상자 쓰고 2상자 남음(기준 1) → 확인 필요',x['ck']=='near',x)
d=mk();d['core']['products']['pB'].pop('cq');start('in',d);ck('기준값이 없는 옛 약은 갑자기 안 뜸',st('pB')=={**st('pB'),'used':0,'ck':'','need':False});a.log('clear');a.js("()=>window.__t.render()");pg.wait_for_timeout(200);ck('  앱을 열기만 해서는 아무것도 저장 안 함',not [l for l in a.log() if l['m']!='GET'],a.log())
# --- 화면 ---
d=mk(q=150);d['core']['products']['pA']['stoLoc']='상온 창고';start('in',d);ck('첫 화면 숫자 칸: 재고 확인 필요 1',tx('nCk')=='1' and '재고 확인' in tx('band'),tx('band'));ck('  약 목록에도 꼬리표',pg.locator('#list .t-ck').count()==1)
pg.click('#band [data-f=ck]');pg.wait_for_timeout(150);t=tx('ckBox');ck('  누르면 확인 카드(이유·자리·통 수·열린 통)','450알(4.5통) 썼어요. 기록은 150알인데 실제는 114알쯤' in t and '주문 기준 100알' in t and '벽 선반 왼쪽 2단' in t and '보관: 상온 창고' in t and '안 뜯은 통' in t and '절반' in t and '맞아요' in t,t)
ck('  정기 확인 약이 없으면 지도는 안 보임',pg.is_hidden('#mapBox'));ck('  짐작한 값이 미리 채워짐(150 − 오차 → 1통 + 조금)',pg.inner_text('#ckBox .ln1 b')=='1' and pg.inner_text('#ckBox .gg [aria-pressed=true]').split()==['¼','25알'],t)
pg.click('[data-ckk=pA]');a.idle();c=C();p=c['products']['pA'];q=c['lots']['l1']['qty'];ck('[맞아요] 한 번: 짐작한 값으로 맞추고 카드가 사라짐',q==114 and p['cq']==114 and p['ci']==0 and p['chk']>now-1000 and pg.locator('.ckc').count()==0,(q,p));ck('  오차율은 그대로(배운 값 = 8%)',abs(a.js("()=>window.__t.ckRate(window.__t.P.pA)")-.08)<.002);ck('  기록에 실사 조정',[g['type'] for g in a.get()['logs'].values()]==['adj'])
ck('  다시 확인 필요가 안 뜨고, 확인할 약 없음 안내',st('pA')['ck']=='' and '지금 확인할 약이 없어요' in tx('ckBox') and tx('nCk')=='0')
pg.locator('#toastU').click();a.idle();p=C()['products']['pA'];ck('  [되돌리기]: 개수도 확인 필요도 전으로',C()['lots']['l1']['qty']==150 and p['cq']==600 and st('pA')['ck']=='near',p)
pg.click('[data-ckm=pA][data-v="-1"]');pg.click('[data-ckg=pA][data-v="3"]');ck('다르면 통 수와 눈대중을 고침 → 버튼이 [저장]',pg.inner_text('#ckBox .ln1 b')=='0' and pg.inner_text('[data-ckk=pA]')=='저장' and C()['lots']['l1']['qty']==150);pg.click('[data-ckk=pA]');a.idle();p=C()['products']['pA'];ck('  0통 + ¾ = 75알로 맞추고 주문 필요에 올림',C()['lots']['l1']['qty']==75 and st('pA')['need'] and '주문 필요에 올렸어요' in tx('toastT'),(C()['lots'],tx('toastT')))
ck('  많이 틀린 약은 다음에 더 일찍 뜸(오차율 올라감)',a.js("()=>window.__t.ckRate(window.__t.P.pA)")>.095 and p['cw']==4.5 and p['ce']==.75,p)
start('in',mk(q=150));a.js("()=>window.__t.setCount('pA',150)");a.idle();p=C()['products']['pA'];ck('딱 맞으면 오차율이 내려가 덜 뜸',p['ce']==0 and a.js("()=>window.__t.ckRate(window.__t.P.pA)")<.06,p)
start('in',mk(q=150));a.js("()=>window.__t.setCount('pA',250)");a.idle();p=C()['products']['pA'];ck('한 통 차이(입고 빠뜨림)로는 오차율을 안 바꿈',p.get('cw') is None and p['cq']==250,p)
start('in',mk({'ordAt':now-6*DAY,'ordQty':300},q=150));a.js("()=>window.__t.setTab('chk')");pg.wait_for_timeout(100);ck('입고 확인 카드','주문한 지 6일' in tx('ckBox'),tx('ckBox'));btn('#ckBox','아직 안 왔어요');a.idle();ck('  [아직 안 왔어요]: 재고·주문함은 그대로, 7일 뒤에 다시',st('pA')['ck']=='' and st('pA')['ordd'] and C()['lots']['l1']['qty']==150 and C()['products']['pA']['cq']==600)
start('in',mk({'ordAt':now-6*DAY,'ordQty':300},q=150));a.js("()=>window.__t.setTab('chk')");pg.wait_for_timeout(100);btn('#ckBox','들어왔어요');ck('  [들어왔어요] → 입고 창',on('iSheet') and '소론도정' in tx('iTitle'));pg.click('#iSheet [data-close]')
start('in',mk({'cq':700},q=240));x=st('pA');ck('기준 1통인데 2.4통 남으면 아직',x['ck']=='',x)
start('in',mk({'rxAcc':99},q=0));a.js("()=>window.__t.setTab('chk')");pg.wait_for_timeout(100);pg.click('[data-ckm=pA][data-v="1"]');pg.click('[data-ckk=pA]');pg.wait_for_timeout(100);ck('재고 0이던 약을 1통으로: 유통기한이 필요해서 개수 창을 엶',on('cSheet') and pg.input_value('#cBox')=='1');pg.click('#cSheet [data-close]')
start('in',mk({'rxAcc':99},q=0));a.js("()=>window.__t.setTab('chk')");pg.wait_for_timeout(100);pg.click('[data-ckk=pA]');a.idle();ck('  정말 0이면 [맞아요] → 주문 필요만 남음',st('pA')['ck']=='' and st('pA')['need'] and C()['products']['pA']['rxAcc']==0)
d=mk(q=150)
for i in range(7):d['core']['products'][f'x{i}']={**d['core']['products']['pA'],'name':f'시험약{i}'};d['core']['lots'][f'x{i}']={'pid':f'x{i}','exp':'2027-05-31','lot':'','qty':150}
start('in',d);a.js("()=>window.__t.setTab('chk')");pg.wait_for_timeout(100);ck('한 번에 5개까지만 보여 줌',pg.locator('.ckc').count()==5 and '나머지 3개' in tx('ckBox') and tx('nCk')=='8');pg.click('[data-ckall]');ck('  더 보기',pg.locator('.ckc').count()==8)
a.js("()=>window.__t.setTab('order')");pg.wait_for_timeout(100);ck('주문 탭 맨 위에서 먼저 보라고 안내','재고 확인 필요 8개' in tx('list'));pg.click('[data-goto=chk]');ck('  [보기] → 확인 카드',pg.locator('.ckc').count()==5)
def g_of(t,per=100):
    start('in',mk({'per':per,'chk':None,'cq':None,'ci':None},q=t));a.js("()=>window.__t.setTab('chk')");pg.wait_for_timeout(80);return pg.inner_text('#ckBox .ln1 b')+' '+pg.inner_text('#ckBox .gg [aria-pressed=true]').split('\n')[0]
ck('눈대중 구간(100알 통): 12알까지 거의 없음 · 13알부터 ¼ · 38알부터 절반 · 63알부터 ¾ · 88알부터 가득',[g_of(t) for t in (112,113,137,138,162,163,187,188,199)]==['1 거의 없음','1 ¼','1 ¼','1 절반','1 절반','1 ¾','1 ¾','1 가득','1 가득'],[g_of(t) for t in (112,113,137,138,162,163,187,188,199)])
ck('  30알 통은 3알까지 거의 없음',[g_of(t,30) for t in (33,34)]==['1 거의 없음','1 ¼']);ck('  눌렀을 때 적히는 알 수가 보임','8알' in tx('ckBox') and '15알' in tx('ckBox') and '30알' in tx('ckBox'),tx('ckBox'))
# --- 쓴 양이 안 틀어지나 ---
start('in',mk(q=400));a.js("()=>{const t=window.__t;t.changeLot('l1',100,'in')}");a.idle();p=C()['products']['pA'];ck('입고는 쓴 양에 안 들어감',p['ci']==100 and st('pA')['used']==200,p);gid=[k for k,g in a.get()['logs'].items() if g['type']=='in'][0];a.js("g=>window.__t.undoLog(g)",gid);a.idle();ck('  입고를 취소해도 그대로',C()['products']['pA']['ci']==0 and st('pA')['used']==200,C()['products']['pA'])
a.js("()=>window.__t.changeLot('l1',-100,'dis')");a.idle();ck('폐기도 쓴 양이 아님',st('pA')['used']==200 and C()['products']['pA']['ci']==-100,C()['products']['pA'])
a.ext('PATCH','core/lots/l1',{'qty':{'.sv':{'increment':-40}}});pg.wait_for_timeout(300);ck('서버 PC가 처방대로 빼면 쓴 양이 늘어남',st('pA')['used']==240,st('pA'))
d=mk();d['core']['products']['pB'].update({'cq':None});d['core']['products']['pB'].pop('cq');start('in',d);a.js("()=>window.__t.changeLot('l2',-1,'open')");a.idle();p=C()['products']['pB'];ck('옛 약은 첫 개봉 때 기준값이 생김',p['cq']==5 and st('pB')['used']==1,p)
start('in',mk(q=400));a.js("()=>window.__t.convUnit('pB','pill',50)");a.idle();p=C()['products']['pB'];ck('상자 → 알로 바꾸면 기준값을 비움(처음 세기부터)',p.get('cq') is None and p.get('chk') is None and p['pill'],p)
start('in',mk(q=400));a.js("()=>{const t=window.__t;t.P.pB.pill=true;t.P.pB.per=100;t.mergeP('pB','pA')}");a.idle();p=C()['products']['pA'];ck('약을 합치면 합친 개수가 새 기준',p['cq']==405 and st('pA')['used']==0,p)
# --- 키트 ---
d=mk(q=400);d['core']['products']['pK']={'name':'BUN 슬라이드','kit':True,'per':24,'unit':'개','min':36,'noOrd':False,'lis':{'NX700|BUN-PS':1},'cq':240,'ci':0,'chk':now-DAY};d['core']['lots']['lk']={'pid':'pK','exp':'2028-01-31','lot':'','qty':50};start('in',d);x=st('pK');ck('검사 키트도 같은 규칙(190개 쓰고 50개 남음)',x['ck']=='near',x);ck('  약 숫자 칸에는 안 섞이고 키트 탭에 표시',tx('nCk')=='0' and '확인 1' in pg.text_content('#tabKit'),pg.text_content('#tabKit'))
start('in',{**mk(),'core':{**mk()['core'],'products':{'pI':{'name':'i-Smart','kit':True,'per':100,'packDays':21,'openAt':now,'min':100,'noOrd':False,'cq':900,'ci':0}},'lots':{'li':{'pid':'pI','exp':'2028-01-31','lot':'','qty':120}}}});ck('  21일 팩은 따로 보는 방법이 있어서 빠짐',st('pI')['ck']=='')
end()
