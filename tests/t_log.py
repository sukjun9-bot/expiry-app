"""기록 탭: 약 기록과 검사 키트 기록을 나눠 보기"""
from common import *
def lg(i,pid,name,by='김수의',t=0): return {'t':now-t,'type':'open','pid':pid,'lid':'l2','d':-1,'from':9,'to':8,'name':name,'exp':'2028-01-31','grp':i,'by':by}
d=data();d['logs']={'ga1':lg('ga1','pBox','트리세프캡슐 250',t=3000),'ga2':lg('ga2','pKit','BUN 슬라이드',t=2000),'gL1':lg('gL1','pGone','지운 키트',by='LIS 자동',t=1000)}
start('in',d);a.js("()=>window.__t.setTab('log')");pg.wait_for_timeout(500);t=tx('list')
ck('처음에는 약 기록만','트리세프' in t and 'BUN' not in t and '지운 키트' not in t,t)
pg.click('[data-lgk=kit]');t=tx('list');ck('검사 키트를 누르면 키트 기록만(지운 키트의 자동 차감 포함)','BUN' in t and '지운 키트' in t and '트리세프' not in t,t)
a.js("()=>{window.__t.setTab('list');window.__t.setTab('log')}");pg.wait_for_timeout(300);ck('고른 쪽을 기억','BUN' in tx('list'))
pg.click('[data-lgk=drug]');a.js("()=>{window.__t.setTab('kit');window.__t.setTab('log')}");pg.wait_for_timeout(300);ck('검사 키트 탭에서 오면 키트 기록','BUN' in tx('list'))
pg.click('[data-lgk=drug]');a.js("()=>window.__t.changeLot('l3',-1,'open')");a.idle();a.js("()=>window.__t.setTab('log')");pg.wait_for_timeout(300);ck('키트를 방금 찍으면 키트 쪽이 열림','BUN' in tx('list'),tx('list'))
a.js("()=>window.__t.changeLot('l1',-1,'open')");a.idle();a.js("()=>window.__t.render()");pg.wait_for_timeout(300);ck('약을 방금 찍으면 약 쪽에 보임','트리세프' in tx('list'),tx('list'))
pg.click('[data-lgk=kit]');pg.click('[data-undo=ga2]');btn('#ask','기록 취소');a.idle();ck('키트 쪽에서 취소',a.get()['logs']['ga2'].get('undone') and '취소됨' in tx('list'))
d=data();d['logs']={'ga9':lg('ga9','pGone','지운 BUN 슬라이드')};start('in',d);a.js("()=>window.__t.setTab('log')");pg.wait_for_timeout(500);ck('지운 키트의 사람 기록은 키트 쪽',  '지운' not in tx('list'));pg.click('[data-lgk=kit]');ck('  키트에 보임','지운 BUN' in tx('list'))
end()
