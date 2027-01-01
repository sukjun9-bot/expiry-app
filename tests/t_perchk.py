"""정수 점검: 한 통 수량이 빠졌거나 표준코드와 다른 약 찾기(보기만)"""
from common import *
d=data();P=d['core']['products'];std=int(D[P1[1:]].split('|')[3]);s2=int(D[S[1:]].split('|')[3]) if D[S[1:]].split('|')[3] else 0
P['pPill']['per']=std;P['x1']={**P['pPill'],'name':'틀린 네오펜틴','per':std+3,'rx':{}}
P['x2']={'name':'동물약 정','per':60,'pill':True,'mode':'scan','unit':'알'};P['x3']={'name':'상자로 세는 약','per':30,'mode':'scan','rx':{'Z 1mg':1}}
P['x4']={'name':'포장 둘','pill':True,'per':std,'gtin':P1,'codes':{G:{'per':7}}};P['x5']={'name':'묶음','pill':True,'per':std,'gtin':P1,'codes':{G:{'per':7,'n':10}}}
P['x6']={'name':'약과 바코드가 다름','pill':True,'per':std+1,'gtin':P1,'codes':{P1:{'per':std}}}
start('in',d);pg.click('#toolBtn');pg.click('#pchBtn');pg.wait_for_selector('#nmBox details');pg.evaluate("()=>document.querySelectorAll('#nmBox details').forEach(e=>e.open=true)")
g={x.locator('summary').inner_text():x.inner_text() for x in pg.locator('#nmBox details').all()};f=lambda k:next((v for t,v in g.items() if t.startswith(k)),'')
ck('표준코드와 다르면 둘 다 보여 줌','틀린 네오펜틴' in f('❌') and f'적힌 것 {std+3}정 · 표준코드 {std}정' in f('❌'),g)
ck('  포장 하나만 틀려도 찾음','포장 둘' in f('❌') and '적힌 것 7정' in f('❌'),f('❌'));ck('  묶음 바코드는 비교 안 함','묶음' in f('✅'),g)
ck('  약에 적힌 수와 바코드에 적힌 수가 달라도 찾음',f'약에는 {std+1}정 · 바코드에는 {std}정' in f('❌'),f('❌'));ck('같으면 통과','네오펜틴캡슐 100' in f('✅') and '네오펜틴캡슐 100' not in f('❌'),g)
ck('숫자 없는 약','소론도정' in f('❓') and '트리세프' in f('❓') and '표준코드로는' in f('❓'),f('❓'));ck('표준코드에 없는 약은 통을 보라고','동물약 정' in f('👀') and '60정' in f('👀'),f('👀'))
ck('처방에 연결됐는데 알로 안 세는 약','상자로 세는 약' in f('⚠') and '네오펜틴' not in f('⚠'),f('⚠'));ck('검사 키트는 안 나옴','BUN' not in str(g))
pg.evaluate("()=>{Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{window.__c=t;return Promise.resolve()}},configurable:true})}");btn('#nmBox','결과 복사');c=a.js('window.__c');ck('결과 복사','- 틀린 네오펜틴' in c and '정수 점검' in c,c)
pg.set_viewport_size({'width':360,'height':740});ck('360폭에서 안 넘침',a.js("()=>{const e=document.querySelector('#nmBox .nmP');return e.scrollWidth<=e.clientWidth+1}"));pg.screenshot(path=os.environ['SHOT']) if os.environ.get('SHOT') else None
pg.locator('#nmBox button',has_text='틀린 네오펜틴').click();ck('누르면 그 약 창',on('pSheet') and pg.input_value('#pName')=='틀린 네오펜틴')
ck('아무것도 안 바꿈',not [l for l in a.log() if l['m']!='GET'])
end()
