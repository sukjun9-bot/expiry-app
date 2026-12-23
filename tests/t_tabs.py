"""안약·정기 확인·혈액가스 팩·기록 취소·약장·구글 시트·삭제·저장 거절"""
from common import *
DAY=864e5
def d2():
    d=data();P=d['core']['products'];L=d['core']['lots']
    P['e1']={'name':'큐아렌점안액 10ml','min':1,'noOrd':False,'mode':'count','solo':True,'eye':'drop'};L['e1a']={'pid':'e1','exp':'2028-07-31','lot':'','qty':20};L['e1b']={'pid':'e1','exp':'2027-07-31','lot':'','qty':2}
    P['e2']={'name':'디겐타안연고 4g','min':1,'noOrd':False};L['e2a']={'pid':'e2','exp':'2028-09-30','lot':'','qty':2}
    P['kg']={'name':'혈액가스 카트리지','kit':True,'per':100,'unit':'개','min':50,'noOrd':False,'gtin':'0'+gtin('869000000001'),'packDays':21,'openAt':int(now-23*DAY),'lis':{'ISMART|run':1}};L['kg1']={'pid':'kg','exp':'2027-12-31','lot':'K1','qty':130}
    P['sol']={'name':'앤지비드서방정 40','min':1,'noOrd':False,'solo':True,'mode':'count','chkDays':7,'spot':'W-2-3'};L['s1']={'pid':'sol','exp':'2030-09-30','lot':'','qty':4}
    P['lv']={'name':'덜어쓰는연고','min':0,'lvl':True,'lvlMin':25,'solo':True,'pct':50};L['lv1']={'pid':'lv','exp':'2029-09-30','lot':'','qty':1}
    d['core']['zones']={'z1':{'name':'입원실 약장','rows':3,'cols':2,'order':1}}
    return d
# --- 안약 ---
start('in',d2());a.js("()=>window.__t.setTab('eye')");pg.wait_for_timeout(100);pg.click('.ec [data-ey=m]');a.idle();ck('안약 −: 기한 빠른 것부터',C()['lots']['e1b']['qty']==1 and C()['lots']['e1a']['qty']==20);pg.click('.ec [data-ey=p]');a.idle();ck('안약 +: 가장 늦은 기한분에',C()['lots']['e1a']['qty']==21);pg.click('.ec [data-cnt]');ck('숫자 눌러 개수 적기',on('cSheet') and pg.is_hidden('#cOneB'));pg.fill('#cBox','15');pg.click('#cf button[type=submit]');a.idle();c=C()['lots'];ck('  22 → 15: 기한 빠른 것부터 빠짐',c['e1b']['qty']==0 and c['e1a']['qty']==15,c)
btn('#toast','취소');a.idle();c=C()['lots'];ck('  취소하면 되돌아옴',c['e1b']['qty']==1 and c['e1a']['qty']==21,c)
pg.click('[data-eimp=open]');pg.wait_for_timeout(100);t=tx('list');ck('시트 기준 불러오기: 큐아렌·디겐타도 매칭','큐아렌점안액 10ml → 점안액 · 10 이하' in t and '디겐타안연고' in t,t[:400]);pg.click('[data-eimp=go]');a.idle();p=C()['products'];ck('  적용',p['e1']['min']==10 and p['e1']['ordUnit']==10 and p['e2']['eye']=='oint',(p['e1'],p['e2']))
# --- 정기 확인 ---
a.js("()=>window.__t.setTab('chk')");pg.wait_for_timeout(100);pg.click('[data-ck=p][data-pid=sol]');a.idle();ck('정기 확인 +',C()['lots']['s1']['qty']==5 and C()['products']['sol'].get('chk'));pg.click('[data-ck=lv][data-v="10"]');a.idle();ck('잔량 10% → 주문 필요',C()['products']['lv']['pct']==10 and '주문 필요' in pg.inner_text('.ck:has([data-pid=lv])'))
# --- 혈액가스 팩 ---
a.js("()=>window.__t.setTab('kit')");pg.wait_for_timeout(100);t=tx('list');ck('혈액가스: 21일 지난 팩 폐기 알림','21일 지남' in t and '30개' in t,t[:300]);a.js("()=>window.__t.setMode('open')");a.scan('0'+gtin('869000000001'));ck('  개봉 찍으면 남은 30개 폐기 확인',on('ask') and '30개' in tx('ask'));btn('#ask','폐기하고 새 팩 열기');a.idle();c=C();ck('  130 → 100, 연 날짜 새로',c['lots']['kg1']['qty']==100 and now-c['products']['kg']['openAt']<60000,c['lots']['kg1'])
a.js("()=>window.__t.setMode('in')");a.scan('0'+gtin('869000000001'));ck('  입고: 한 박스 100개씩',on('iSheet') and pg.input_value('#iPer')=='100' and '100개이 더해져요' in tx('iPerHint').replace('개가','개이'),tx('iPerHint'));pg.click('#iChips button');pg.click('#inf button[type=submit]');a.idle();ck('  +100',sum(l['qty'] for l in C()['lots'].values() if l['pid']=='kg')==200,C()['lots'])
# --- LIS 연결 키트(팩 유효일 없음) 개봉 ---
start('open',d2());a.js("()=>{window.__t.P.pKit.gtin='X'}");d=d2();d['core']['products']['pKit']['gtin']='0'+gtin('869000000002');start('open',d);a.scan('0'+gtin('869000000002'));
if on('ask'):btn('#ask','아직')
a.idle();ck('LIS가 빼는 키트는 개봉을 찍어도 개수 그대로',C()['lots']['l3']['qty']==5,C()['lots']['l3'])
# --- 서버가 남긴 처방 기록 취소 ---
d=d2();d['core']['products']['pPill']['rxAcc']=80;g='gR%d'%now;d['logs'][g]={'t':now,'type':'open','pid':'pPill','lid':'l2','d':-1,'from':246,'to':245,'name':'네오펜틴캡슐 100','exp':'2028-01-31','grp':g,'by':'처방 자동','rxU':150};start('in',d);a.js("()=>window.__t.setTab('log')");pg.wait_for_timeout(400);ck('기록 탭에 처방 자동이 보임','처방 자동' in tx('list') and '1.5알' in tx('list'),tx('list')[:200]);pg.click(f'[data-undo="{g}"]');btn('#ask','기록 취소');a.idle();c=C();ck('  취소: 1알 되돌리고 모아 둔 0.3알 복원',c['lots']['l2']['qty']==246 and c['products']['pPill']['rxAcc']==30,(c['lots']['l2'],c['products']['pPill'].get('rxAcc')))
# --- 약장 ---
a.js("()=>window.__t.setTab('map')");pg.wait_for_timeout(100);pg.click('[data-zedit=z1]');pg.fill('#zRows','2');pg.click('#zf button[type=submit]');a.idle();ck('약장 수정',C()['zones']['z1']['rows']==2)
pg.click('[data-spot="W-2-3"]');pg.wait_for_timeout(100);ck('칸을 누르면 들어 있는 약과 분류','앤지비드' in tx('list') and '심장·이뇨 1' in tx('mapBox'),tx('mapBox')[:200])
# --- 구글 시트 줄 ---
r=pg.evaluate("()=>{const o=[];const f=window.fetch;window.__sent=null;localStorage.setItem('exp-sheet',JSON.stringify({url:'https://script.google.com/macros/s/x/exec',key:'k'}));window.fetch=(u,q)=>String(u).includes('script.google')?(window.__sent=JSON.parse(q.body),Promise.resolve(new Response('{\"ok\":true,\"n\":1}'))):f(u,q);return 1}");pg.click('#toolBtn');pg.click('#shBtn');btn('#nmBox','시트로 보내기');pg.wait_for_timeout(200);rows=pg.evaluate('()=>window.__sent.rows');x=[r for r in rows if r[1].startswith('앤지비드')][0];ck('구글 시트: 지도에서 고른 자리도 나감',x[6]=='벽 선반 가운데 3단',x)
btn('#nmBox','닫기')
# --- 삭제 ---
a.js("()=>window.__t.setTab('list')");a.js("()=>window.__t.openP('sol',null)");pg.click('#pDel');btn('#ask','삭제');a.idle();ck('약 삭제',('sol' not in C()['products']) and 's1' not in C()['lots'])
# --- 서버 거절 알림 ---
a.cfg(fail={'path':'products/lv','code':400});a.js("()=>window.__t.setTab('map')");pg.click('[data-spot="W-2-3"]');a.js("()=>window.__t.setTab('chk')");pg.wait_for_timeout(100);pg.click('[data-ck=lv][data-v="75"]');pg.wait_for_timeout(500);ck('서버가 거절하면 조용히 버리지 않고 알림','저장하지 못한' in tx('toast'),tx('toast'));a.cfg()
# --- 새 버전 알림 ---
start();a.js("()=>window.__t.verChk(1)");ck('지금 앱이 최신이면 알림 없음',pg.is_hidden('#verBar'));a.cfg(newer=3600000);a.js("()=>window.__t.verChk(1)");ck('새 앱이 올라가면 새로고침 알림',pg.is_visible('#verBar'));a.cfg()
end()
