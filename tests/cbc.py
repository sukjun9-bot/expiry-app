"""CBC 용액 시험(t_cbc.py · t_cbc_order.py · t_cbc_scan.py)이 같이 쓰는 도우미"""
from common import *
DAY=864e5;K='BC2800|run';CN='core/kitunk/'+K
pg.set_default_timeout(5000)
def cd(run=7,P=None,L=None,**c):
    d=data();c0=d['core'];c0['products'].update(P or {});c0['lots'].update(L or {});c0.update(c)
    if run is not None:c0['kitunk']={K:{'n':run,'t':now}}
    return d
def kit(d=None):start('in',d or cd());a.js("()=>window.__t.setTab('kit')");pg.wait_for_timeout(120)
pid=lambda n:next((k for k,v in C()['products'].items() if v['name']==n),None)
pr=lambda n:C()['products'][pid(n)]
qty=lambda n:sum(l['qty'] for l in C()['lots'].values() if l['pid']==pid(n))
hs=lambda n:sorted((pr(n).get('mh') or {}).values(),key=lambda h:h['b'])
MS={'CBC Diluent(희석액)':'DILUENT','CBC Lyse(용혈제)':'LYSE','CBC Rinse(세척액)':'RINSE'}
def begin(n,q,g=''):
    pg.locator('#list [data-mkgo]').first.click();pg.fill('#mq'+MS[n],str(q));pg.fill('#mg'+MS[n],str(g));pg.click('#mf .pri');a.idle()
def run(n):a.ext('PATCH',CN,{'n':{'.sv':{'increment':n}},'t':int(time.time()*1000)});pg.wait_for_timeout(80)   # 서버 PC가 CBC를 센 것처럼
def ago(n,d):a.ext('PATCH','core/products/'+pid(n),{'mt':now-d*DAY,'mi':now-d*DAY,'mw':0});pg.wait_for_timeout(80)
card=lambda n:pg.locator('.mkc',has=pg.locator('b',has_text=re.compile('^'+re.escape(n)+'$'))).inner_text().replace('\n',' ')
def inn(n):pg.click(f'[data-opin="{pid(n)}"]');pg.wait_for_timeout(120)
def left(v):pg.fill('#askN',str(v));btn('#askBtns','확인하고 입고')
def put(q):pg.click('#iChips [data-e="2099-12-31"]');pg.fill('#iQty',str(q));pg.click('#inf .pri');a.idle()
def tapn(n,left=None):   # [새 통 열기] → 남은 통 수 확인
    pg.click(f'[data-mkop="{pid(n)}"]');pg.wait_for_timeout(80)
    if left is not None:pg.fill('#askN',str(left))
    btn('#askBtns','새 통 열기');a.idle()
def tab():a.js("()=>window.__t.setTab('kit')");pg.wait_for_timeout(100)
import re,math,datetime
H,Y,R='CBC Diluent(희석액)','CBC Lyse(용혈제)','CBC Rinse(세척액)'
# 앱과 따로 셈해 보는 날짜: a 한 통에 몇 번, n·d 요즘 횟수와 날수, rem 남은 통(쓰던 통 포함), 하루 몇 번에는 12월 기록(18일 45번)을 2주치 섞어요
def when(a,n,d,rem,min=0):v=(n+35)/(d+14);return max(0,(rem*a-max((min+1)*a,14*v))/v),rem*a/v
def dt(d):
    t=datetime.datetime.now()+datetime.timedelta(days=d);return '오늘' if d<1 else f'{t.month}/{t.day}쯤' if d<=14 else f'{t.year}년 {t.month}월쯤' if d>300 else f"{t.month}월 {'초' if t.day<=10 else '중순' if t.day<=20 else '말'}쯤"
need=lambda n:a.js("k=>window.__t.stat(k).need",pid(n))
MD=lambda t:f"{time.localtime(t/1000).tm_mon}/{time.localtime(t/1000).tm_mday}";MDS=MD(now-56*DAY)+'~'+MD(now)
