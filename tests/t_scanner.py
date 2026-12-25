"""바코드 리더기(키보드 방식) 입력"""
from common import *
kb=pg.keyboard
def typ(t,enter=True,tab=False):
    # 리더기 흉내: 실제 키 이벤트를 빠르게
    for ch in t:
        if ch==GS:kb.down('Control');kb.press(']');kb.up('Control')
        elif ch.isupper():kb.down('Shift');kb.press(ch);kb.up('Shift')
        else:kb.press(ch)
    if enter:kb.press('Enter')
    if tab:kb.press('Tab')
    pg.wait_for_timeout(200)
X=box('SN0000000001')
start();typ(X);a.idle();c=C();ck('리더기(엔터): GS(Ctrl+])까지 읽어 정확히 나눔',c['lots']['l1']['qty']==4 and c['lots']['l1']['serials'][-1]=='SN0000000001',(c['lots'],tx('msg'),on('ask')))
start();typ(X,enter=False);pg.wait_for_timeout(600);a.idle();ck('엔터를 안 붙이는 리더기도 저절로 입력',C()['lots']['l1']['qty']==4)
start();typ(X,enter=False,tab=True);a.idle();ck('탭을 붙이는 리더기',C()['lots']['l1']['qty']==4)
# Caps Lock 켜짐(대소문자 뒤집힘)은 눌린 키 기준이라 영향 없음 → 소문자로 와도 대문자로 저장
start();typ(X.lower());a.idle();ck('소문자로 들어와도 같은 로트·일련번호',C()['lots']['l1']['qty']==4 and C()['lots']['l1']['serials'][-1]=='SN0000000001')
# 한글 자판
start();pg.evaluate("""([t])=>{const f=(type,o)=>(document.activeElement||document.body).dispatchEvent(new KeyboardEvent(type,{bubbles:true,cancelable:true,...o}));document.querySelector('#scanIn').focus();
 for(const ch of t){let o;if(ch==='\\x1d')o={key:']',code:'BracketRight',ctrlKey:true};else if(/\\d/.test(ch))o={key:ch,code:'Digit'+ch};else o={key:'Process',code:'Key'+ch.toUpperCase(),shiftKey:ch!==ch.toLowerCase()};f('keydown',o)}
 document.querySelector('#scanIn').value='01...ㅁ2105';f('keydown',{key:'Enter',code:'Enter'})}""",[X]);pg.wait_for_timeout(200);a.idle();ck('한글 자판 상태(칸에는 ㅁ2105로 보여도) → A2105',C()['lots']['l1']['qty']==4 and C()['lots']['l1']['lot']=='A2105',C()['lots'])
# 스캐너 모드 꺼짐 + 단추에 초점
a.js("()=>localStorage.setItem('exp-scan','0')");a.set(data());a.open();a.js("()=>{window.__t.setMode('in');document.querySelector('#tabs button').focus()}");typ(X);a.idle();ck('스캐너 모드가 꺼져 있고 다른 단추에 초점이 있어도 입고',C()['lots']['l1']['qty']==4,(C()['lots'],tx('msg')))
# 확인 창이 떠 있을 때 다음 상자를 찍으면 엔터가 단추를 누르지 않게
start();P13='0'+A;typ(P13);pg.wait_for_timeout(300);pg.click('#iSheet [data-close]');typ(P13);ck('같은 바코드 연속 → 확인 창',on('ask'));typ(P13);ck('  그 상태로 또 찍어도 "추가"가 저절로 눌리지 않음',on('ask') and not on('iSheet'),(on('ask'),on('iSheet')));ck('  안내',('먼저' in tx('toast')),tx('toast'))
# 등록 창 이름 칸에 커서가 있을 때 찍기
start();a.js("()=>window.__t.openP('pBox',null)");pg.click('#pName');pg.keyboard.press('End');typ(X);ck('등록 창이 열린 채 찍어도 이름이 망가지거나 저장되지 않음',on('pSheet') and pg.input_value('#pName')=='트리세프캡슐 250',pg.input_value('#pName'));a.idle();ck('  재고 그대로',C()['lots']['l1']['qty']==3)
# 검색 칸에서 찍기
start();pg.click('#q');typ(X);ck('검색 칸에서 찍으면 정보만',on('nSheet') and pg.input_value('#q')=='' );a.idle();ck('  재고 그대로',C()['lots']['l1']['qty']==3)
# 사람이 천천히 치는 것은 리더기로 보지 않음
start();ck('리더기를 안 쓰는 휴대폰은 입력 칸을 숨김',pg.is_hidden('#scanIn'));pg.click('#toolBtn');pg.click('#numBtn');ck('  ⚙ 설정 → 번호 직접 적기로 나옴',pg.is_visible('#scanIn') and pg.is_hidden('#toolBox') and a.js("()=>document.activeElement.id")=='scanIn');pg.click('#scanIn');kb.type(A,delay=70);pg.wait_for_timeout(600);ck('손으로 치면 엔터를 눌러야 처리',not on('iSheet') and pg.input_value('#scanIn')==A);kb.press('Enter');pg.wait_for_timeout(200);ck('  엔터 → 처리',on('iSheet'))
end()
