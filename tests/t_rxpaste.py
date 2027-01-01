"""처방 이름 한꺼번에 연결: 서버 PC 기록 붙여 넣기 → 하나씩 묻기"""
from common import *
M='번  🧪 (시험 중) 약장 앱에 연결 안 된 처방 이름이에요 → 실제로는 새 처방 약 알림으로 올라가요: '
TX='\r\n'.join(['기록 1245줄 / 처방 받음 80장','','[EA 뜻]','01-01 12:26:23  🔎 EA 뜻 확인: 이번 처방 전체 알 수 6줄','[연결 안 된 약]','2'+M+'Furosemide 40mg','14'+M+'Metronidazole 250mg','4'+M+'Phenobarbital 30mg(향정)','5'+M+'Gabapentin 100mg','3'+M+'Tamsulosin 0_2mg','1'+M+'Fludrocortisone  (냉장)','[확인과 오류]','4번  🧪 한꺼번에 빼기 확인: 약장 앱이 받아 줘요'])
d=data();d['core']['products']['pLoc']['per']=100;start('in',d);pg.click('#toolBtn');pg.click('#rxpBtn');go=pg.locator('#nmBox button.pri');ck('처음에는 시작을 못 누름',go.is_disabled())
pg.fill('#rxpT',TX);t=tx('nmBox');ck('읽은 수: 연결된 것·향정은 뺌','연결할 약 4종' in t and '이미 연결됨 1종' in t and '향정 1종' in t,t);ck('  아직 저장 안 함',not [l for l in a.log() if l['m']!='GET'])
go.click();a.idle();u=C()['rxunk'];ck('이름을 글자 그대로(가운데 띄어쓰기까지), 횟수도',{k:v['n'] for k,v in u.items()}=={'Metronidazole 250mg':14,'Tamsulosin 0_2mg':3,'Furosemide 40mg':2,'Fludrocortisone  (냉장)':1},u)
ck('많이 나간 것부터 묻고 비슷한 약이 골라져 있음',on('rSheet') and 'Metronidazole 250mg' in tx('rSub') and pg.input_value('#rSel')=='pLoc',tx('rSub'));pg.click('#rf button[type=submit]');a.idle();ck('  연결되고 목록에서 빠짐',C()['products']['pLoc']['rx']=={'Metronidazole 250mg':1} and 'Metronidazole 250mg' not in C()['rxunk'])
start('in',data());pg.click('#toolBtn');pg.click('#rxpBtn');pg.fill('#rxpT','10번 Cephalexin 500mg\nOmeprazole 20mg\n\n');ck('이름만 적어도 됨','연결할 약 2종' in tx('nmBox'),tx('nmBox'))
S=lambda k,n:a.js("([k,n])=>window.__t.rxScore(k,{name:n})",[k,n]);ck('추천: 처방전에 찍히는 글자대로',S('USDA 200mg','우르사정 우르소데옥시콜산 200')>=5 and S('Bromhexin 8mg','브롬헥신정 8mg')>=5 and S('SAMe 200mg','사메정 200')>=5 and S('SID Prednisolone 5mg (PDS)','소론도정 5mg')>=5 and S('*Gabapentin 300mg','가바펜틴 300mg')>=5 and S('Furosemide 40mg','사메정 200')==0)
pg.set_viewport_size({'width':360,'height':740});ck('360폭에서 안 넘침',a.js("()=>{const e=document.querySelector('#nmBox .nmP');return e.scrollWidth<=e.clientWidth+1}"))
end()
