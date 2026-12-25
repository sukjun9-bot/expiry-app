"""📷 폰 기본 카메라: QR 스티커 안의 주소(…/?qr=KIT-…)로 앱이 열리면 그 창이 뜨는지 · 앱 안에서 찍어도 같은지 · 주소에서 지워지는지(새로고침해도 안 뜸) · 병원 주소를 모르는 브라우저 · 새 휴대폰"""
from common import *
APP='https://sukjun9-bot.github.io/expiry-app/'
U=lambda q,more='':APP+'?qr='+q+more
def d0():
    d=data();c=d['core']
    c['products']['c1']={'name':'CBC Lyse(용혈제)','ms':'LYSE','mode':'scan','unit':'통','kit':True,'per':1,'min':0,'noOrd':False,'created':1,'mk':'BC2800|run','mt':now,'mn':0,'mq':2}
    c['lots']['lc']={'pid':'c1','exp':'2028-07-31','lot':'','qty':2}
    return d
qty=lambda p:sum(l['qty'] for l in C()['lots'].values() if l['pid']==p)
writes=lambda:[l for l in a.log() if l['m']!='GET']
tabnow=lambda:a.js("()=>document.querySelector('#tabs button[aria-selected=true]').dataset.t")
def shut():a.js("()=>document.querySelectorAll('.sheet').forEach(s=>s.classList.remove('on'))")
def via(q,more='',wait=700,d=None):   # 폰 카메라가 주소를 열듯이
    a.set(d or d0());a.log('clear');a.open('&qr='+q+more);pg.wait_for_timeout(wait)
start('in',d0())
# --- 앱 안에서(카메라·리더기) 주소 QR을 찍어도 같은 것 ---
a.scan(U('KIT-NX700-BUN-PS'));ck('앱 안에서 주소 QR을 찍어도 그 키트 입고 창',on('iSheet') and 'BUN 슬라이드' in tx('iTitle'),tx('iTitle'));shut()
a.scan(U('kit-nx700-bun-ps','&v=1'));ck('  소문자·뒤에 다른 것이 붙어도',on('iSheet') and 'BUN 슬라이드' in tx('iTitle'));shut()
a.scan('https://example.com/?qr=abc',300);ck('  다른 곳의 주소 QR은 예전처럼 "설명서용"',on('ask') and '설명서용' in tx('askT'));shut()
# --- 주소로 열기 ---
via('KIT-NX700-BUN-PS');ck('주소로 열면 바로 그 키트의 입고 창',on('iSheet') and 'BUN 슬라이드 입고' in tx('iTitle') and tabnow()=='kit',(tx('iTitle'),tabnow()));ck('  주소에서 qr 가 지워짐',not a.js("()=>location.search").count('qr='),a.js("()=>location.search"));ck('  창만 뜨고 아무것도 저장 안 함',not writes(),writes())
pg.reload();pg.wait_for_timeout(900);ck('  새로고침해도 다시 안 뜸',not on('iSheet') and not on('ask'))
via('KIT-BC2800-LYSE');ck('CBC 용액: "새 통을 뜯었나요?" 창',on('ask') and tx('askT')=='Lyse 새 통을 뜯었나요?' and pg.input_value('#askN')=='1' and tabnow()=='kit' and qty('c1')==2 and not writes(),(tx('askT'),qty('c1')));btn('#askBtns','뜯었어요');a.idle();ck('  눌러야 빠짐',qty('c1')==1,qty('c1'))
a.js("()=>localStorage.setItem('expiry-inv-v2-mode','open')");via('KIT-NX700-BUN-PS');ck('[개봉] 모드였어도 입고로 바꿔서 열고, 저절로 안 빠짐',on('iSheet') and not a.js("()=>document.body.classList.contains('open')") and qty('pKit')==5 and not writes(),(qty('pKit'),writes()));shut()
via('KIT-SELF-STT');ck('아직 안 만든 키트면 채워진 등록 창',on('pSheet') and pg.input_value('#pName')=='눈물량 검사',pg.input_value('#pName'));shut()
for bad in ('abc','KIT-%3Cimg%3E','https%3A%2F%2Fx','KIT-'+'A'*80):
    via(bad);ck(f'  이상한 값은 무시: {bad[:14]}',not on('iSheet') and not on('pSheet') and not on('ask') and 'qr=' not in a.js("()=>location.search") and not writes())
via('KIT-NX700-BUN-PS',d={'core':{},'logs':{}});ck('  등록 전 병원도 등록 창이 뜸',on('pSheet') and pg.input_value('#pName')=='BUN 슬라이드',pg.input_value('#pName'));shut()
# --- 새 휴대폰(처음이라 기기·이름을 먼저 물음) ---
a.ctx.add_init_script("try{localStorage.setItem('exp-dev','')}catch(e){}")
via('KIT-BC2800-LYSE');ck('처음 쓰는 폰: 기기 종류를 먼저 묻고, 그 뒤로 미룸',a.js("()=>!document.getElementById('nmBox').hidden") and '어떤 기기' in tx('nmBox') and not on('ask'));btn('#nmBox','내 개인 폰');pg.wait_for_timeout(700);ck('  답하면 이어서 "새 통을 뜯었나요?"',on('ask') and '새 통을 뜯었나요' in tx('askT'),tx('askT'));shut()
# --- 병원 주소를 모르는 브라우저 ---
a.js("()=>localStorage.removeItem('exp-room')");a.log('clear');pg.goto(f'http://127.0.0.1:{a.port}/app/index.html?qr=KIT-BC2800-LYSE');pg.wait_for_timeout(700)
ck('병원 주소를 모르면: 무엇을 해야 하는지 알려 주고 아무것도 안 함',on('ask') and '받은 링크로 열어' in tx('askT') and '카카오톡' in tx('askP') and not a.log() and 'qr=' not in a.js("()=>location.search") and pg.locator('#askBtns button').count()==1,(tx('askT'),a.log()));btn('#askBtns','확인')
pg.goto(f'http://127.0.0.1:{a.port}/app/index.html');pg.wait_for_timeout(500);ck('  주소 없이 열면 창은 안 뜨고 예전 경고',not on('ask') and '병원 코드' in tx('warnStore'),tx('warnStore'))
end()
