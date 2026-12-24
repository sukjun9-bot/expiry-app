// 약장 앱 시험용 가짜 Firebase (REST + SSE) + 앱 화면 제공. 실제 서버에는 닿지 않아요.
const http=require('http'),fs=require('fs'),path=require('path');
const ROOT=process.env.APP||path.join(__dirname,'..'),PORT=+process.env.PORT||18990;
let DB={},cfg={sse:0,resp:0,fail:null},LOG=[],ES=[];
const clone=o=>o===undefined?null:JSON.parse(JSON.stringify(o));
const get=p=>{let o=DB;for(const k of p){if(!o||typeof o!=='object'||!(k in o))return null;o=o[k]}return o===undefined?null:o};
const sv=(v,cur)=>{if(v&&typeof v==='object'&&!Array.isArray(v)){if('.sv' in v){const s=v['.sv'];return s==='timestamp'?Date.now():(+cur||0)+s.increment}const o={};for(const k in v){const r=sv(v[k],cur&&cur[k]);if(r!==null)o[k]=r}return o}return v};
const set=(p,v)=>{let o=DB;for(const k of p.slice(0,-1)){if(!o[k]||typeof o[k]!=='object')o[k]={};o=o[k]}const k=p[p.length-1];if(v===null||(typeof v==='object'&&!Array.isArray(v)&&!Object.keys(v).length))delete o[k];else o[k]=v};
const BAD=/[.$#\[\]\/\x00-\x1f\x7f]/;
const send=(kind,p,data)=>{for(const e of ES){const b=e.p;let rel;if(p.length>=b.length&&b.every((k,i)=>p[i]===k))rel='/'+p.slice(b.length).join('/');else continue;const msg=`event: ${kind}\ndata: ${JSON.stringify({path:rel,data})}\n\n`;setTimeout(()=>{try{e.res.write(msg)}catch{}},cfg.sse)}};
const json=(res,o,c=200)=>{const b=JSON.stringify(o);res.writeHead(c,{'content-type':'application/json','access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'});res.end(b)};
const srv=http.createServer((q,res)=>{
  let body='';q.on('data',d=>body+=d);q.on('end',()=>{
    const u=q.url;
    if(q.method==='OPTIONS')return json(res,{});
    if(u.startsWith('/__set')){DB={expiry:{testroom:JSON.parse(body)}};LOG=[];return json(res,1)}
    if(u.startsWith('/__get'))return json(res,get(['expiry','testroom']));
    if(u.startsWith('/__cfg')){cfg={...{sse:0,resp:0,fail:null},...JSON.parse(body)};return json(res,1)}
    if(u.startsWith('/__log')){const l=LOG;if(body==='clear')LOG=[];return json(res,l)}
    if(u.startsWith('/__ext')){const {m,p,v}=JSON.parse(body),pp=['expiry','testroom'].concat(p.split('/'));  // 다른 기기·서버 PC가 쓴 것처럼
      if(m==='MULTI'){const R={};for(const k in v){const q=['expiry','testroom'].concat(k.split('/')),r=v[k]===null?null:sv(v[k],get(q));set(q,r);R[k]=r}   // 여러 칸 한 번에: 소식은 core 를 보는 쪽에 긴 열쇠 그대로
        for(const e of ES){const b=e.p.slice(2).join('/')+'/',d={};for(const k in R)if(k.startsWith(b))d[k.slice(b.length)]=R[k];if(Object.keys(d).length)e.res.write(`event: patch\ndata: ${JSON.stringify({path:'/',data:d})}\n\n`)}return json(res,1)}
      if(m==='PATCH'){const c=get(pp)||{},r=sv(v,c);set(pp,{...c,...r});send('patch',pp,r)}else{set(pp,m==='DELETE'?null:sv(v,get(pp)));send('put',pp,clone(get(pp)))}return json(res,1)}
    if(u.includes('accounts:signUp'))return json(res,{localId:'U1',idToken:'TOK',refreshToken:'RT',expiresIn:'3600'});
    if(u.includes('/v1/token'))return json(res,{user_id:'U1',id_token:'TOK',refresh_token:'RT',expires_in:'3600'});
    if(u.startsWith('/expiry/')){
      const [pp,qs]=u.split('?');let seg;
      try{seg=pp.replace(/\.json$/,'').split('/').filter(Boolean).map(decodeURIComponent)}catch(e){LOG.push({m:q.method,u,bad:1});return json(res,{error:'Invalid path'},400)}
      if(!/\.json$/.test(pp)){LOG.push({m:q.method,u,bad:1});return json(res,{error:'404'},404)}
      if(seg.some(k=>BAD.test(k))){LOG.push({m:q.method,u,bad:1});return json(res,{error:'Invalid path'},400)}
      const P=new URLSearchParams(qs||'');LOG.push({m:q.method,p:seg.slice(2).join('/'),b:body.length,body:body.slice(0,400),q:qs&&qs.replace(/auth=[^&]*&?/,'')});
      if(q.method==='GET'){
        if((q.headers.accept||'').includes('event-stream')){res.writeHead(200,{'content-type':'text/event-stream','cache-control':'no-cache','access-control-allow-origin':'*'});res.write(`event: put\ndata: ${JSON.stringify({path:'/',data:clone(get(seg))})}\n\n`);const e={p:seg,res};ES.push(e);res.on('close',()=>{ES=ES.filter(x=>x!==e)});return}
        let o=clone(get(seg));
        if(o&&P.get('orderBy')==='"$key"'){let ks=Object.keys(o).sort();const s=P.get('startAt'),e=P.get('endAt');if(s)ks=ks.filter(k=>k>=JSON.parse(s));if(e)ks=ks.filter(k=>k<=JSON.parse(e));const n=+P.get('limitToLast')||0;if(n)ks=ks.slice(-n);o=Object.fromEntries(ks.map(k=>[k,o[k]]))}
        LOG[LOG.length-1].r=JSON.stringify(o||null).length;return setTimeout(()=>json(res,o),cfg.resp)}
      if(cfg.fail&&seg.join('/').includes(cfg.fail.path))return json(res,{error:'fail'},cfg.fail.code);
      let r=null;
      if(q.method==='DELETE'){set(seg,null);send('put',seg,null)}
      else{const v=JSON.parse(body);
        const bad=o=>o&&typeof o==='object'&&Object.keys(o).some(k=>(k!=='.sv'&&BAD.test(k))||bad(o[k]));
        if(bad(v))return json(res,{error:'Invalid data; couldn\'t parse JSON object'},400);
        if(q.method==='PUT'){r=sv(v,get(seg));set(seg,r);send('put',seg,r)}
        else{const c=get(seg)||{};r={};for(const k in v)r[k]=v[k]===null?null:sv(v[k],c[k]);const n={...c};for(const k in r)if(r[k]===null)delete n[k];else n[k]=r[k];set(seg,n);send('patch',seg,r)}}
      return setTimeout(()=>json(res,r),cfg.resp)}
    // 앱 파일
    let f=decodeURIComponent(u.split('?')[0]).replace(/^\/app\/?/,'')||'index.html';
    const full=path.join(ROOT,f);if(!full.startsWith(ROOT)||!fs.existsSync(full)){res.writeHead(404);return res.end()}
    let b=fs.readFileSync(full);
    if(f==='index.html'){b=b.toString('utf8').replace(/https:\/\/handoff-[^']+firebasedatabase\.app/,'http://127.0.0.1:'+PORT).replace(/https:\/\/(securetoken|identitytoolkit)\.googleapis\.com/g,'http://127.0.0.1:'+PORT).replace(/<link[^>]+fonts\.g[^>]+>/g,'');
      const i=b.lastIndexOf('}\n</script>');b=b.slice(0,i)+(process.env.HOOK||'window.__t={P,L,G,Z,STF,stat,lotsOf,total,readCode,gs1,handleRaw,render,setMode,setTab,syncAll,changeLot,openP,ask};window.__q=()=>Q.length;window.__T=()=>T;')+b.slice(i)}
    res.writeHead(200,{'last-modified':new Date(fs.statSync(full).mtimeMs+(cfg.newer||0)).toUTCString(),'content-type':f.endsWith('.html')?'text/html; charset=utf-8':f.endsWith('.json')?'application/json':f.endsWith('.js')?'text/javascript':f.endsWith('.wasm')?'application/wasm':'application/octet-stream'});res.end(b)})});
srv.listen(PORT,'127.0.0.1',()=>console.log('ready '+PORT));
