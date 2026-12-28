"""📊 정리표·규칙: 약 분류표(새로 들어온 약·미분류 고르기), 검사 시약표(사용량 기준), 엑셀·복사·구글 시트 두 장, 규칙"""
from common import *
DAY=864e5
def d3():
    d=data();P=d['core']['products'];L=d['core']['lots'];P['new']={'name':'알수없는새약 10','min':1,'noOrd':False,'mode':'scan','created':int(now-DAY)};L['ln']={'pid':'new','exp':'2028-09-30','lot':'','qty':4}
    P['kg']={'name':'혈액가스 카트리지','kit':True,'per':100,'unit':'개','min':100,'packDays':21,'noOrd':False,'lis':{'ISMART|run':1}};L['lg']={'pid':'kg','exp':'2027-12-31','lot':'','qty':160};return d
def rows():return pg.eval_on_selector_all('#rpB tbody tr','l=>l.map(t=>t.innerText.replace(/\\s+/g," "))')
start('in',d3());pg.click('#rpBtn');t=tx('rpB');ck('정리표 단추 → 약 분류표',pg.is_visible('#rpBox') and '항생제' in t and '트리세프캡슐 250' in t and 'BUN' not in t,t[:300])
ck('새로 등록된 약 표시, 분류 못 한 약은 맨 위',rows()[0].startswith('알수없는새약') and '새로' in rows()[0] and pg.inner_text('#rpB h3').startswith('미분류'),rows()[:2])
pg.select_option('[data-rpc="new"]','호흡·알레르기');a.idle();ck('  그 자리에서 분류 고르기',C()['products']['new']['cat']=='호흡·알레르기' and '미분류' not in tx('rpB'))
pg.click('#rpX');a.scan(box('SN0000000001'));a.idle();ck('입고하면 들어온 날이 남음',now-1000<C()['lots']['l1'].get('inAt',0),C()['lots']['l1']);pg.click('#rpBtn');pg.click('[data-rf="new"]');ck('  "새로 들어온 약"에 모임',len(rows())==2 and any('트리세프' in x for x in rows()),rows())
pg.click('[data-rf=""]');pg.click('[data-rpid="pBox"]');ck('약 이름을 누르면 약 정보',on('pSheet'));pg.click('#pSheet [data-close]');ck('  닫으면 정리표로 돌아옴',pg.is_visible('#rpBox'))
a.scan(box('SN0000000002'));a.idle();ck('정리표를 보는 중에 찍어도 입고되고 표가 바로 바뀜',C()['lots']['l1']['qty']==5 and '5상자' in tx('rpB'),tx('rpB')[:200])
# --- 엑셀·복사 ---
pg.evaluate("()=>{window.__b=null;URL.createObjectURL=b=>{window.__b=b;return 'blob:x'};window.__c='';Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{window.__c=t;return Promise.resolve()}},configurable:true})}")
pg.click('[data-rx="csv"]');pg.wait_for_timeout(100);x=pg.evaluate("async()=>{const u=new Uint8Array(await window.__b.arrayBuffer());return [u[0],u[1],u[2],new TextDecoder().decode(u)]}");L=x[3].replace('\ufeff','').split('\r\n');ck('엑셀 파일: 한글이 안 깨지게(BOM), 약마다 한 줄',x[:3]==[239,187,191] and L[0].startswith('"분류","약 이름"') and len(L)==1+5-0 and any('트리세프캡슐 250' in y for y in L),L)
pg.click('[data-rx="copy"]');pg.wait_for_timeout(100);y=pg.evaluate("window.__c").split('\n');ck('복사: 칸이 탭으로 나뉨(시트에 붙여넣기)',y[0].split('\t')[:2]==['분류','약 이름'] and len(y)==6,y)
# --- 검사 시약표 ---
pg.click('[data-rp="kit"]');pg.wait_for_timeout(200);R=rows();ck('검사 시약표: 많이 쓰는 것부터, 등록 전 항목도',R[0].startswith('BUN 슬라이드') and '68' in R[0] and any(z.startswith('CREA') and '61' in z and '등록' in z and '추천 31개' in z for z in R),R[:3]);ck('  남은 재고와 며칠분',any(z.startswith('혈액가스') and '160개' in z and '48일분' in z for z in R),[z for z in R if '혈액가스' in z]);ck('  아직 저절로 빠진 기록이 없다고 알려 줌','아직 저절로 빠진 기록이 없어요' in tx('rpB') and '12/6~23' in tx('rpB'))
pg.click('[data-rk="BC2800|run"]');ck('  [등록]을 누르면 채워진 등록 창',on('pSheet') and pg.input_value('#pLis')=='BC2800|run' and pg.input_value('#pMin')=='23',(pg.input_value('#pLis'),pg.input_value('#pMin')));pg.click('#pSheet [data-close]')
# --- 구글 시트 두 장 ---
pg.evaluate("()=>{localStorage.setItem('exp-sheet',JSON.stringify({url:'https://script.google.com/macros/s/x/exec',key:'k',open:'https://docs.google.com/spreadsheets/d/x'}));const f=window.fetch;window.fetch=(u,q)=>String(u).includes('script.google')?(window.__s=JSON.parse(q.body),Promise.resolve(new Response('{\"ok\":true,\"n\":1,\"t\":2}'))):f(u,q)}");pg.click('[data-rp="drug"]');ck('구글 시트를 연결하면 보내기·시트 열기 단추',pg.is_visible('[data-rx="send"]') and pg.is_visible('.rpA a'));pg.click('[data-rx="send"]');btn('#nmBox','시트로 보내기');pg.wait_for_timeout(200);z=pg.evaluate('window.__s');ck('  약 현황·검사 시약 두 장을 보냄',[q['name'] for q in z['tabs']]==['약 현황','검사 시약'] and len(z['tabs'][1]['rows'])>=30 and len(z['tabs'][1]['rows'][0])==len(z['tabs'][1]['head']) and len(z['rows'][0])==len(z['head']) and '검사 시약' in tx('nmBox'),z['tabs'][1]['rows'][:2]);btn('#nmBox','닫기')
# --- 구글 시트 처음 연결 ---
start('in',d3());pg.evaluate("()=>{localStorage.removeItem('exp-sheet');window.__c='';Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{window.__c=t;return Promise.resolve()}},configurable:true})}");pg.click('#rpBtn');pg.click('[data-rx="set"]');k=pg.input_value('#nmBox [data-k=key]');ck('처음 연결: 비밀 글자를 저절로 만듦',len(k)==10,k);btn('#nmBox','붙여 넣을 글 복사');pg.wait_for_timeout(200);z=pg.evaluate('window.__c');ck('  스크립트를 비밀 글자까지 채워서 복사',f'const KEY = "{k}";' in z and 'function doPost' in z and '여기에-비밀-글자' not in z.split('const KEY')[1].split(';')[0],z[:200])
pg.fill('#nmBox [data-k=url]','https://example.com/x');btn('#nmBox','저장');ck('  엉뚱한 주소는 막음','script.google.com' in tx('nmBox'));pg.fill('#nmBox [data-k=url]','https://script.google.com/macros/s/x/exec');pg.fill('#nmBox [data-k=open]','https://docs.google.com/spreadsheets/d/abc');btn('#nmBox','저장');a.idle();ck('  시트 여는 주소만 병원 저장소에(비밀 글자는 이 기기에만)',C().get('cfg')=={'sheet':{'open':'https://docs.google.com/spreadsheets/d/abc'}},C().get('cfg'));btn('#nmBox','닫기')
pg.evaluate("()=>localStorage.removeItem('exp-sheet')");a.open();pg.click('#rpBtn');ck('  다른 기기에서도 [시트 열기]가 보임',pg.get_attribute('.rpA a','href')=='https://docs.google.com/spreadsheets/d/abc')
# --- 규칙 ---
pg.click('[data-rp="rule"]');t=tx('rpB');ck('규칙: 입고·세는 법·같은 약·분류·주문·기한',all(q in t for q in ('모두 바코드로 입고','종류마다 세는 법','같은 약인지','분류와 자리','주문','유통기한','향정 약은')) and '투명 약장 가운데칸' in t,t[:200])
# --- 실제 차감이 시작된 뒤 ---
d=d3();d['logs']={f'gL{int(now-i*DAY/4)}{i}':{'t':int(now-i*DAY/4),'type':'open','pid':'pKit','lid':'l3','d':-1,'from':9,'to':8,'name':'BUN 슬라이드','grp':'x','by':'LIS 자동'} for i in range(40)};d['logs'][f'gL{int(now-DAY)}99']={'t':int(now-DAY),'type':'open','pid':'pKit','d':-5,'undone':True,'by':'LIS 자동'}
start('in',d);pg.click('#rpBtn');pg.click('[data-rp="kit"]');pg.wait_for_timeout(500);R=rows();ck('자동 차감이 7일 넘게 쌓이면 실제 기록으로 사용량을 셈(취소한 건 빼고)','최근 10일' in tx('rpB') and any(q.startswith('BUN 슬라이드') and ' 40 ' in q for q in R),(tx('rpB')[:80],R[:2]))
end()
