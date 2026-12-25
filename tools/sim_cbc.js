#!/usr/bin/env node
/* CBC 용액 주문 알림이 떨어지기 전에 오는지 가짜 병원으로 돌려 보는 도구.
   index.html 의 셈(mkWhen·mkDue·mkMo·mkAdd …)을 그대로 떼어 와서, 병원마다 하루 CBC 수·한 통의 양·세척과 오류로 쓰는 양·주문하는 통 수·배송 날수를 다르게 하고 2년씩 돌려요.
   쓰는 법: node tools/sim_cbc.js [병원 수=400]      셈하는 법을 고치면 다시 돌려서 '못 알림'이 늘지 않는지 보세요 */
const fs = require('fs'), path = require('path'), src = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const cut = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b); if (i < 0 || j < i) throw new Error('index.html 에서 못 찾았어요: ' + a); return src.slice(i, j) };
const body = cut('const MKS=', '/* 새로 들어온 통을 넣기 전에 한 번만 물어요') + cut('/* 통이 들어왔어요: 지난번 것을 끝내고', '/* 입고·폐기를 취소하면');
const DAY = 864e5, K = 'BC2800|run'; let NOW = 0;
const FakeDate = class extends Date { constructor(...a) { a.length ? super(...a) : super(NOW) } static now() { return NOW } };
const make = new Function('Date', 'stock', `let P={},T={kitunk:{}},rn=0;const NOEXP='2099-12-31',LISD=18,LISU={'BC2800|run':[45,23]},kqOf=x=>x,rid=p=>p+(++rn),ymd=d=>d.toISOString().slice(0,10),md=()=>'',total=()=>stock.n,
  patchP=(id,f)=>{const p=P[id];for(const k in f){if(f[k]===null||f[k]===undefined)delete p[k];else p[k]=JSON.parse(JSON.stringify(f[k]))}};${body}
  return {P,T,MKL,mkWhen,mkDue,mkAdd,mkMo,mkWake,mkOk}`);
const rng = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 };
/* tap: 새 통을 뜯을 때 QR을 찍거나 [새 통 뜯음]을 누를 확률 · ans: '재고 확인 필요'가 떠 있는 날 세어 볼 확률 · guess: 시작할 때 "한 통으로 며칠쯤"을 적음(±30%) */
function clinic(seed, { tap, ans, guess }) {
  const R = rng(seed), st = { n: 0 }, E = make(FakeDate, st), T = E.T, poi = m => { const L = Math.exp(-m); let k = 0, p = 1; do { k++; p *= R() } while (p > L); return k - 1 };
  const lam = 1.5 + R() * 3, over = R() * 3, err = R() * .1, life = 12 + R() * 110, day = lam * (1 + err) + over, cap = life * day, Q = 1 + Math.floor(R() * 4), lead = 1 + Math.floor(R() * 7);
  let un = 1 + Math.floor(R() * 4), use = (.1 + R() * .9) * cap, cnt = 100 + Math.floor(R() * 200), ord = 0, done = false, cyc = 0; NOW = 1.79e12; T.kitunk[K] = { n: cnt, t: NOW }; st.n = un;
  const p = E.P.x = { name: 'x', ms: 'LYSE', mk: K, mw: 1, mt: NOW, mn: cnt, mq: un, min: 0 }; if (guess) p.mg = Math.max(1, Math.round(life * (.7 + R() * .6)));
  const o = { al: [], dry: 0, ask: 0 }, count = () => { const d = un - st.n; st.n = un; if (d) E.mkMo('x', 'adj', d, 'a'); p.chk = NOW; E.mkOk('x') };
  const need = () => { const w = E.mkWhen(p); return st.n <= 0 || (!!w && w.ord < 1) }, order = miss => { o.al.push({ cyc, left: miss ? 0 : (use + un * cap) / day, life, miss }); done = true; ord = NOW + lead * DAY };
  for (let d = 0; d < 1460; d++) { NOW += DAY / 2; const n = poi(lam / 2); if (n) { cnt += n; T.kitunk[K] = { n: cnt, t: NOW }; E.mkWake() }
    let u = n * (1 + (R() < .3 ? err * 3 : 0)) + over / 2;
    while (u > 0) { if (use >= u) { use -= u; u = 0 } else { u -= use; use = 0; if (un > 0) { un--; use = cap; if (R() < tap) { st.n = un; E.mkMo('x', 'open', -1, 'g') } } else { o.dry++; u = 0 } } }
    if (ord && NOW >= ord) { ord = 0; if (NOW - Math.max(p.mt, p.mi || 0) >= 432e5 && !p.mw && p.mq) { const dd = un - st.n; st.n = un; if (dd) E.mkMo('x', 'adj', dd, 'a'); E.mkOk('x'); E.MKL.x = { n: un, t: NOW } } un += Q; st.n += Q; E.mkAdd('x', Q); E.mkMo('x', 'in', Q, 'i'); cyc++; done = false }
    if (!done) { if (d % 2 && E.mkDue(p, st.n) && R() < ans) { count(); o.ask++ }
      if (need()) { if (E.mkDue(p, st.n) && R() < ans) count(); if (need()) order(false) }
      if (!done && un === 0 && use < cap * .02) order(true) } }   // 앱이 안 알려 줘서 다 떨어질 때 사람이 앎
  return o }
const N = +process.argv[2] || 400, pct = (a, q) => { a = [...a].sort((x, y) => x - y); return a.length ? a[Math.min(a.length - 1, Math.floor(a.length * q))] : 0 };
for (const [nm, v] of [['새 통을 뜯을 때마다 찍음', { tap: 1, ans: .3 }], ['열 번에 두 번 빠뜨림', { tap: .8, ans: .3 }], ['절반만 찍음', { tap: .5, ans: .2 }], ['안 찍지만 확인은 함', { tap: 0, ans: .3 }], ['안 찍고 확인도 안 함', { tap: 0, ans: 0 }], ['안 찍고 어림만 적음', { tap: 0, ans: 0, guess: 1 }], ['절반만 찍음 + 어림', { tap: .5, ans: .2, guess: 1 }]]) {
  const first = [], next = []; let dry = 0, ask = 0; for (let s = 1; s <= N; s++) { const o = clinic(s * 7919, v); dry += o.dry > 0; ask += o.ask; o.al.forEach(x => (x.cyc ? next : first).push(x)) }
  const f = L => `${L.length}번 중 못 알림 ${(L.filter(x => x.miss).length / L.length * 100).toFixed(1)}% · 알릴 때 남은 양 ${pct(L.map(x => x.left / x.life), .05).toFixed(1)}~${pct(L.map(x => x.left / x.life), .5).toFixed(1)}~${pct(L.map(x => x.left / x.life), .95).toFixed(1)}통(하위 5%·가운데·상위 5%) · 날수 ${pct(L.map(x => x.left), .05).toFixed(0)}~${pct(L.map(x => x.left), .5).toFixed(0)}~${pct(L.map(x => x.left), .95).toFixed(0)}일`;
  console.log(`[${nm}] 2년 동안 한 번이라도 떨어진 곳 ${(dry / N * 100).toFixed(1)}% · 확인 부탁 한 해 ${(ask / N / 2).toFixed(1)}번\n   첫 주문: ${f(first)}\n   그다음: ${f(next)}`) }
