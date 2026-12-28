#!/usr/bin/env node
/* 바코드 없는 키트용 QR 스티커(kit-qr.pdf)를 만드는 도구.
   이름과 번호는 index.html 의 LISN(검사 항목)·MKS(CBC 용액)·KITM(직접 세는 키트)에서 그대로 읽어요. 키트가 늘면 다시 돌리면 돼요.

   쓰는 법: npm i qrcode @fontsource/noto-sans-kr  (저장소 밖 아무 폴더에서) → NODE_PATH=그폴더/node_modules node tools/make_kit_qr.js
   몇 장만 뽑기: 뒤에 파일 이름과 스티커 글자를 적어요. 두 벌씩 나와요(기계 옆용·보관 자리용). 예: node tools/make_kit_qr.js CBC.pdf KIT-BC2800
   크기: A4 한 장에 21칸(63.5 × 38.1 mm). 같은 크기 라벨지나 일반 종이에 '실제 크기(100%)'로 인쇄해요.
   마지막의 빈 스티커(STICKER-01…)는 목록에 없는 키트나 약에 써요. 처음 찍을 때 한 번 어떤 것인지 골라 이어 줘요. */
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..'), src = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const pick = (re, n) => { const m = re.exec(src); if (!m) throw new Error(n + ' 을 index.html 에서 못 찾았어요'); return new Function('return ' + m[1])() };
const LISN = pick(/const LISN=(\{.*?\});/, 'LISN'), KITM = pick(/const KITM=(\[\[.*?\]\]);/, 'KITM'), MKS = pick(/const MKS=(\[\[.*?\]\]);/, 'MKS'), DEVN = pick(/DEVN=(\{.*?\})/, 'DEVN');
const kqOf = k => 'KIT-' + String(k).toUpperCase().replace(/[^A-Z0-9]+/g, '-');   // 앱의 kqOf 와 같은 규칙
/* QR 안에는 앱 주소를 넣어요: 폰 기본 카메라로 찍어도 앱이 열려요. 병원 코드(?r=)는 절대 넣지 않아요. 주소 모양이나 글자를 바꾸면 붙인 스티커가 안 열려요 */
const APP = 'https://sukjun9-bot.github.io/expiry-app/', url = q => APP + '?qr=' + q;
const list = () => {
  const o = Object.keys(DEVN), a = Object.keys(LISN).map((k, i) => ({ q: kqOf(k), k, n: LISN[k], s: DEVN[k.split('|')[0]] || '', d: o.indexOf(k.split('|')[0]), i }));
  a.sort((x, y) => x.d - y.d || x.i - y.i);
  /* CBC 는 용액 셋을 따로 재니까 한 장 대신 세 장이에요. 예전에 뽑은 KIT-BC2800-RUN 도 앱이 계속 읽어요(찍으면 어느 용액인지 물어봐요) */
  a.splice(a.findIndex(x => x.k === 'BC2800|run'), 1, ...MKS.map(([c, n, m]) => ({ q: 'KIT-BC2800-' + c, ms: c, n, s: m + ' · CBC 용액', e: '<strong style="font-size:8pt">새 통 뜯을 때마다 찍기</strong><br>폰 카메라로도 돼요' })));
  const m = KITM.map(([n, al, c]) => ({ q: 'KIT-SELF-' + c, n, s: '직접 세는 키트', s2: al })), all = [...a, ...m], per = 21;
  const spare = (per - all.length % per) % per + per;   // 남는 칸 + 한 장 더
  for (let i = 1; i <= spare; i++) all.push({ q: 'STICKER-' + String(i).padStart(2, '0'), n: '', s: '' });
  return all;
};
/* 줄은 띄어쓰기·가운뎃점 뒤(괄호 안은 빼고)·괄호 앞에서만 바꿔요 */
const wrap = n => n.split(/\s+/).map(w => w.split(/(?<=·)(?![^(]*\))|(?=\()/).map(t => `<u>${esc(t)}</u>`).join('<wbr>')).join(' ');
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
async function main() {
  const QR = require('qrcode'), { chromium } = require('playwright');
  const all = list(), only = process.argv[3], some = all.filter(x => only && x.q.startsWith(only)), L = only ? [...some, ...some] : all; if (only && !some.length) throw new Error('그런 스티커가 없어요: ' + only); if (new Set(all.map(x => x.q)).size !== all.length) throw new Error('스티커 번호가 겹쳐요');
  let font = ''; try { const d = path.join(path.dirname(require.resolve('@fontsource/noto-sans-kr/package.json')), 'files');
    font = [400, 700, 900].flatMap(w => ['korean', 'latin'].map(z => `@font-face{font-family:K${z};font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(d, `noto-sans-kr-${z}-${w}-normal.woff2`)).toString('base64')})}`)).join('') } catch (e) { console.log('글꼴 꾸러미가 없어 컴퓨터 글꼴로 만들어요') }
  const cell = await Promise.all(L.map(async (x, i) => {
    const svg = await QR.toString(url(x.q), { type: 'svg', errorCorrectionLevel: 'M', margin: 4 }), len = [...x.n].reduce((s, c) => s + (/[가-힣]/.test(c) ? 1.8 : 1), 0), fs1 = len <= 8 ? 17 : len <= 13 ? 13.5 : len <= 19 ? 11.5 : 10;
    const c = i % 3, r = Math.floor(i % 21 / 3);
    return `<div class="c" style="left:${7.21 + c * 66.04}mm;top:${15.15 + r * 38.1}mm">${svg}<div class="t">${x.n ? `<b style="font-size:${fs1}pt">${wrap(x.n)}</b><span>${esc(x.s)}${x.s2 ? '<br>' + esc(x.s2) : ''}</span>` : '<b class="w"></b><b class="w"></b><span>이름을 적고, 처음 찍을 때<br>어떤 것인지 골라 주세요</span>'}<em>${x.e || '약장 앱 [입고]에서 찍기<br>폰 카메라로도 돼요'}</em><i>${x.q}</i></div></div>`;
  }));
  const pages = []; for (let i = 0; i < cell.length; i += 21) pages.push(`<section>${cell.slice(i, i + 21).join('')}<p>${i / 21 + 1} / ${Math.ceil(cell.length / 21)} · 약장 앱 키트 QR 스티커 · 실제 크기(100%)로 인쇄 · ${only ? '한 벌은 기계 옆에, 한 벌은 보관 자리에 붙여요' : '자리(선반·보관함)에 한 장만 붙이면 돼요'}</p></section>`);
  const html = `<!doctype html><meta charset="utf-8"><style>${font}@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Klatin,Kkorean,"Noto Sans KR","Malgun Gothic",sans-serif;color:#000}
section{position:relative;width:210mm;height:297mm;overflow:hidden;break-after:page}section:last-child{break-after:auto}section>p{position:absolute;left:0;right:0;top:6mm;margin:0;text-align:center;font-size:8pt;color:#666}
.c{position:absolute;width:63.5mm;height:38.1mm;border:.15mm solid #bbb;border-radius:1.5mm;display:flex;align-items:center;gap:1mm;padding:1.5mm 2mm 1.5mm 1mm;overflow:hidden}.c svg{flex:none;width:30mm;height:30mm}
.t{flex:1;min-width:0;display:flex;flex-direction:column;gap:1mm}.t u{text-decoration:none;white-space:nowrap}.t b{font-weight:900;line-height:1.2;overflow-wrap:anywhere;word-break:keep-all}.t span{font-size:7.5pt;line-height:1.3;word-break:keep-all}.t em{font-style:normal;font-size:6.5pt;font-weight:700}.t i{font-style:normal;font-size:5pt;color:#777;overflow-wrap:anywhere;line-height:1.2}.t .w{height:6mm;border-bottom:.2mm solid #000}</style>${pages.join('')}`;
  const b = await chromium.launch(), p = await b.newPage(); await p.setContent(html); await p.evaluate(() => document.fonts.ready);
  const over = await p.evaluate(() => [...document.querySelectorAll('.c')].filter(c => { const t = c.querySelector('.t'); return t.scrollHeight > c.clientHeight - 8 || t.scrollWidth > t.clientWidth + 1 }).map(c => c.innerText)); if (over.length) console.log('⚠ 글자가 넘치는 칸', over);
  const out = process.argv[2] || path.join(ROOT, 'kit-qr.pdf'); await p.pdf({ path: out, format: 'A4', printBackground: true, preferCSSPageSize: true }); await b.close();
  console.log(`${out} · 스티커 ${L.length}장(키트 ${L.filter(x => x.n).length} + 빈 것 ${L.filter(x => !x.n).length}) · ${pages.length}쪽 · ${Math.round(fs.statSync(out).size / 1024)}KB`);
}
if (require.main === module) main().catch(e => { console.error(e); process.exit(1) }); else module.exports = { list, url };
