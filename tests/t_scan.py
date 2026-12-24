"""입고·개봉·정보·다른 포장·묶음 상자·이상한 바코드"""
from common import *
# --- 입고 ---
start();a.scan(box('SN0000000001'));a.idle();c=C();ck('2D 입고: 같은 로트에 +1',c['lots']['l1']['qty']==4 and 'SN0000000001' in c['lots']['l1']['serials'])
lg=list(a.get()['logs'].values());ck('기록에 원문·상품번호·로트·일련번호가 남음',lg and lg[0].get('raw','').startswith('01'+G) and '\u241d' in lg[0]['raw'] and lg[0]['g']==G and lg[0]['lt']=='A2105' and lg[0]['sn']=='SN0000000001',lg)
a.scan(box('SN0000000001'));ck('같은 상자 다시 입고 → 막음',on('ask') and '이미 입고' in tx('askT'));btn('#ask','확인');a.idle();ck('  개수 그대로',C()['lots']['l1']['qty']==4)
start();a.scan(f'01{G}21SN00000000011727053110A2105');a.idle();ck('구분자 없이 일련번호가 먼저 와도 자동 입고',C()['lots']['l1']['qty']==4,C()['lots'])
start();a.scan(box('SNOLD00001').replace(GS,''));ck('구분자 없는 바코드로 같은 상자 → 묻기(추가 가능)',on('ask') and '같아요' in tx('askT'),tx('ask'));btn('#ask','다른 상자예요');a.idle();ck('  다른 상자라고 하면 추가',C()['lots']['l1']['qty']==4)
start();a.scan(box('SN9',e='240131',lot='OLD1'));ck('기한 지난 상자 입고 → 경고',on('ask') and '기한이 지난' in tx('askT'));btn('#ask','입고하지 않기');a.idle();ck('  입고 안 함',len(C()['lots'])==3)
# --- 다른 포장 / 이름으로 등록한 약 ---
start();a.scan('0'+B,700);ck('같은 약 다른 포장 → 같은 약인지 물어봄',on('ask') and '트리세프캡슐 250' in tx('ask'),tx('ask') if on('ask') else tx('msg'));btn('#ask','같은 약이에요');ck('  바코드 추가 뒤 기한 입력 창',on('iSheet'));a.idle();ck('  약은 하나, 바코드는 둘',len(C()['products'])==5 and '0'+B in C()['products']['pBox'].get('codes',{}),C()['products']['pBox'])
start();a.scan(f'01{S}17280630'+'10S77'+GS+'21SS00000001',700);ck('이름만 등록한 약의 바코드 → 같은 약인지 물어봄',on('ask') and '소론도정 5mg' in tx('ask'),tx('ask') if on('ask') else tx('msg'));btn('#ask','같은 약이에요');a.idle();c=C();ck('  이어서 자동 입고 + 바코드 기억',c['products']['pMan']['gtin']==S and any(l['pid']=='pMan' and l['qty']==1 and l['lot']=='S77' for l in c['lots'].values()),c)
start();a.scan('0'+B,700);btn('#ask','다른 약이에요');ck('  다른 약이라고 하면 새 등록 창',on('pSheet'));
# --- 묶음 상자 ---
K=g14(1,A);start();a.scan(f'01{K}1727053110A2105{GS}21BX001');ck('묶음 상자 → 몇 통인지 물어봄',on('ask') and '묶음' in tx('askT'));pg.fill('#askN','10');btn('#ask','기억하고 입고');a.idle();ck('  10통 입고',C()['lots']['l1']['qty']==13,C()['lots']);a.scan(f'01{K}1727053110A2105{GS}21BX002');a.idle();ck('  다음부터 묻지 않고 10통',C()['lots']['l1']['qty']==23 and not on('ask'))
# --- 개봉 ---
start('open');a.scan(box('SN0000000001'));a.idle();ck('개봉 −1',C()['lots']['l1']['qty']==2);a.scan(box('SN0000000001'));ck('같은 상자 또 개봉 → 막음',on('ask') and '이미 개봉' in tx('askT'));btn('#ask','확인');a.idle();ck('  개수 그대로',C()['lots']['l1']['qty']==2)
gid=[k for k,g in a.get()['logs'].items() if g['type']=='open'][0];a.js("()=>window.__t.setTab('log')");pg.wait_for_timeout(300);pg.click(f'[data-undo="{gid}"]');btn('#ask','기록 취소');a.idle();a.js("()=>window.__t.setTab('list')");a.scan(box('SN0000000001'));a.idle();ck('개봉 취소하면 다시 개봉할 수 있음',C()['lots']['l1']['qty']==2)
start('open');a.scan(f'01{P1}17280131'+'10N1');ck('낱알 약 개봉: 앞 통 남은 알 확인',on('ask') and '45알' in tx('ask'),tx('ask') if on('ask') else tx('toast'));btn('#ask','아직 알이 남아');a.idle();c=C();ck('  알 수는 그대로, 연 날짜만 기록',c['lots']['l2']['qty']==245 and c['products']['pPill'].get('openAt'),c['lots'])
start('open');a.scan(f'01{P1}17280131'+'10N1');btn('#ask','비었어요');a.idle();ck('  앞 통이 비었으면 45알 정리(200알)',C()['lots']['l2']['qty']==200)
# --- 정보 ---
start('info');a.scan(box('SNOLD00001'));t=tx('nSheet');ck('정보: 입고된 상자·한 통 수량·재고·자리',on('nSheet') and '입고되어 있는' in t and 'A2105' in t and '3상자' in t,t);a.idle();ck('  재고·기록은 안 바뀜',C()['lots']['l1']['qty']==3 and not [g for g in a.get()['logs'].values() if g['type']!='scan'])
a.scan(box('SNEW000001'));ck('정보 창을 안 닫아도 이어서 찍힘',on('nSheet') and '아직 입고를 안' in tx('nSheet'));pg.click('#nSheet [data-nf=in]');a.idle();ck('  정보 창에서 바로 입고',C()['lots']['l1']['qty']==4)
start('info');a.scan('0'+B,700);ck('정보: 등록 안 된 바코드도 이름을 보여 줌',on('nSheet') and '트리세프' in tx('nSheet') and '바코드 추가' in tx('nSheet'),tx('nSheet'))
pg.click('#nSheet [data-nf=x]')
# --- 이상한 바코드 ---
start();a.scan('https://nedrug.mfds.go.kr/pbp/CCBBB01/getItemDetail?itemSeq=200001234');ck('설명서 QR → 안내만',on('ask') and 'QR' in tx('askT') and not on('pSheet'));btn('#ask','확인');a.idle();ck('  원문은 따로 남김(기록 목록과 안 섞임)',any(k.startswith('c') and g['w']=='qr' for k,g in a.get()['logs'].items()))
a.scan(A[:-1]+'0');ck('검증번호 틀린 바코드 → 다시 찍기',on('ask') and '잘못 읽힌' in tx('askT'));btn('#ask','다시 찍을게요')
end()
