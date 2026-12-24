"""약장 앱 시험 공통 준비: 가짜 Firebase(mockfb.js)를 띄우고 크로미움으로 앱을 열어요. 실제 저장소에는 닿지 않아요.
준비물: node, python3 -m pip install playwright && playwright install chromium"""
import json,subprocess,time,urllib.request,os,sys,glob
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
class App:
    def __init__(s,root,port=18990,w=390,h=844,hook=None,dev='p',scan='1',touch=False,**kw):
        env=dict(os.environ,APP=root,PORT=str(port));
        if hook:env['HOOK']=hook
        s.port=port;import atexit;s.pr=subprocess.Popen(['node',os.path.join(HERE,'mockfb.js')],env=env,stdout=subprocess.PIPE);s.pr.stdout.readline();atexit.register(s.pr.kill)
        s.pw=sync_playwright().start();s.b=s.pw.chromium.launch(args=kw.pop('args',[]));s.ctx=s.b.new_context(viewport={'width':w,'height':h},has_touch=touch,**kw);s.pg=s.ctx.new_page();s.errs=[];s.pg.on('pageerror',lambda e:s.errs.append(str(e)))
        s.ctx.add_init_script(f"try{{localStorage.setItem('exp-dev','{dev}');localStorage.setItem('exp-asked','1');localStorage.setItem('exp-me','김수의');localStorage.setItem('exp-last',String(Date.now()));if(!localStorage.getItem('exp-scan'))localStorage.setItem('exp-scan','{scan}')}}catch(e){{}}")
        s.pg.route(lambda u:not u.startswith('http://127.0.0.1'),lambda r:r.abort())
    def _(s,p,o):
        r=urllib.request.Request(f'http://127.0.0.1:{s.port}/__{p}',data=(o if isinstance(o,str) else json.dumps(o)).encode(),method='POST');return json.loads(urllib.request.urlopen(r).read())
    def set(s,o):return s._('set',o)
    def get(s):return s._('get','')
    def cfg(s,**k):return s._('cfg',k)
    def log(s,c=''):return s._('log',c)
    def ext(s,m,p,v=None):return s._('ext',{'m':m,'p':p,'v':v})
    def open(s,q=''):s.pg.goto(f'http://127.0.0.1:{s.port}/app/index.html?r=testroom'+q);s.pg.wait_for_timeout(500)
    def js(s,e,a=None):return s.pg.evaluate(e,a)
    def scan(s,t,wait=250):s.pg.evaluate("t=>window.__t.handleRaw(t)",t);s.pg.wait_for_timeout(wait)
    def idle(s,ms=4000):
        for _ in range(ms//50):
            if s.js('window.__q()')==0:break
            s.pg.wait_for_timeout(50)
        s.pg.wait_for_timeout(120)
    def close(s):
        s.b.close();s.pw.stop();s.pr.terminate();s.pr.wait()
def gtin(d13):
    b=d13[:12];x=sum(int(c)*(3 if i%2 else 1) for i,c in enumerate(b));return b+str((10-x%10)%10)
def g14(ind,d13):
    b=str(ind)+d13[:12];x=sum(int(c)*(1 if i%2 else 3) for i,c in enumerate(b));return b+str((10-x%10)%10)
GS='\x1d';now=int(time.time()*1000)
HOOK="window.__t={P,L,G,Z,STF,stat,lotsOf,total,readCode,gs1,handleRaw,render,setMode,setTab,syncAll,changeLot,openP,ask,openCnt,catOf,kinOf,sameName,rxScore,qTxt,unitsOf,perOf,convUnit,mergeP,findCode,verChk,ckRate,ckUsed,setCount,undoGroup,undoLog};window.__q=()=>Q.length;window.__T=()=>T;"
a=App(ROOT,hook=HOOK);pg=a.pg;bad=0
def ck(n,ok,x=''):
    global bad
    bad+=not ok;print('PASS' if ok else 'FAIL',n,'' if ok else x)
on=lambda i:a.js(f"document.querySelector('#{i}').classList.contains('on')")
tx=lambda i:pg.inner_text('#'+i)
C=lambda:a.get()['core']
def btn(s,t):pg.locator(f'{s} button',has_text=t).first.click(timeout=5000);pg.wait_for_timeout(120)
A='8806437023139';G='0'+A                       # 트리세프캡슐 250 (국제약품) 포장 3
D={}
for p in glob.glob(ROOT+'/codes/[0-9]*.json'):D.update(json.load(open(p)))
base=[k for k in D if k[:11]==A[:11]]
B=[k for k in base if k!=A][0]
P1='0'+[k for k,v in D.items() if '네오펜틴캡슐100' in v][0]
S='0'+[k for k,v in D.items() if v.startswith('소론도정(')][0]
def data():return {'core':{'products':{
  'pBox':{'name':'트리세프캡슐 250','gtin':G,'mode':'scan','min':1,'noOrd':False,'unit':'','created':1},
  'pPill':{'name':'네오펜틴캡슐 100','gtin':P1,'mode':'scan','min':30,'noOrd':False,'unit':'알','pill':True,'per':100,'rx':{'Gabapentin 100mg':1}},
  'pMan':{'name':'소론도정 5mg','gtin':'','mode':'scan','min':1,'noOrd':False},
  'pKit':{'name':'BUN 슬라이드','kit':True,'per':24,'unit':'개','min':10,'noOrd':False,'gtin':'','lis':{'NX700|BUN-PS':1}},
  'pLoc':{'name':'후라시닐정 250','gtin':'','min':1,'noOrd':False,'spot':'T-2'}},
 'lots':{'l1':{'pid':'pBox','exp':'2027-05-31','lot':'A2105','qty':3,'serials':['SNOLD00001']},'l2':{'pid':'pPill','exp':'2028-01-31','lot':'','qty':245},'l3':{'pid':'pKit','exp':'2028-01-31','lot':'','qty':5}}},'logs':{}}
def start(m='in',d=None):
    a.set(d or data());a.open();a.js("m=>window.__t.setMode(m)",m)
box=lambda sn,lot='A2105',e='270531',g=G:f'01{g}17{e}10{lot}{GS}21{sn}'
def end():
    print('화면 오류',a.errs,'· 실패',bad);a.close();sys.exit(1 if bad or a.errs else 0)
