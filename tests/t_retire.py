"""폐기한 뒤 '주문 필요'에 남는 약: 주문 끄기 · 목록에서 지우기 · 다시 입고하면 알림 복귀"""
from common import *
def d():
    n=lambda name,**k:{'name':name,'mode':'scan','min':0,'noOrd':False,'created':1,**k}
    return {'core':{'products':{'a':n('옛제약 시메티딘'),'b':n('둘째약'),'c':n('셋째약'),'e':n('남은약',min=1)},
      'lots':{'a0':{'pid':'a','exp':'2024-01-31','lot':'','qty':2},'b0':{'pid':'b','exp':'2024-01-31','lot':'','qty':1},'c0':{'pid':'c','exp':'2024-01-31','lot':'','qty':1},
              'e0':{'pid':'e','exp':'2024-01-31','lot':'','qty':1},'e1':{'pid':'e','exp':'2028-01-31','lot':'','qty':1}}}}
P_=lambda:C()['products']
def tab(t):a.js("t=>window.__t.setTab(t)",t);pg.wait_for_timeout(150)
def dis(name):
    tab('list');pg.locator('#list .it',has_text=name).first.click();pg.wait_for_timeout(450);pg.click('.op [data-opdis]');btn('#ask','폐기');a.idle()
need=lambda:pg.inner_text('#nOrd')
start('in',d());dis('옛제약')
ck('다 폐기해서 남은 게 없으면 계속 주문하는지 물어봄',on('ask') and '계속 주문하나요' in pg.inner_text('#askT'),pg.inner_text('#askT'))
btn('#ask','주문 끄기');a.idle();p=P_()['a'];ck('  주문 끄기: 주문 필요에서 빠지고 약은 남음',p['noOrd'] is True and p.get('offAt') and need()=='3',(p,need()))
pg.click('#toastU');a.idle();p=P_()['a'];ck('  [취소]하면 다시 주문 필요',p['noOrd'] is False and 'offAt' not in p and need()=='4',(p,need()))
pg.click('#toastU') if on('toast') else None
tab('order');pg.locator('#list .it',has_text='옛제약').first.click();pg.wait_for_timeout(450);pg.click('.op [data-opoff]');a.idle()
ck('이미 폐기해 둔 약: 카드의 [주문 안 함]으로 빠짐',P_()['a']['noOrd'] is True and need()=='3',need())
tab('list');pg.locator('#list .it',has_text='옛제약').first.click();pg.wait_for_timeout(450);pg.click('.op [data-opin]');pg.wait_for_timeout(300)
ck('  입고 창이 열림',on('iSheet'))
a.js("()=>{document.getElementById('iExp').value='2028-05-31';document.getElementById('inf').requestSubmit()}");a.idle()
p=P_()['a'];ck('  다시 입고하면 알림이 저절로 켜짐',p['noOrd'] is False and 'offAt' not in p,p)
start('in',d());dis('둘째약');btn('#ask','목록에서 지우기');ck('지우기는 한 번 더 확인',on('ask') and '되돌릴 수 없어요' in pg.inner_text('#askP'));btn('#ask','삭제');a.idle()
ck('  약과 재고가 목록에서 사라짐',P_().get('b') is None or 'name' not in P_().get('b',{}),P_().get('b'))
start('in',d());dis('셋째약');btn('#ask','계속 주문해요');a.idle();ck('계속 주문: 그대로 주문 필요',P_()['c']['noOrd'] is False and 'offAt' not in P_()['c'])
start('in',d());dis('남은약');ck('쓸 수 있는 재고가 남아 있으면 안 물어봄',not on('ask'))
end()
