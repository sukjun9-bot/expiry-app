/* 약장 앱 정리표 받는 쪽 (구글 시트 → 확장 프로그램 → Apps Script 에 붙여 넣기)
 * 1) 아래 KEY 를 병원만 아는 글자로 바꾸기 (앱의 '비밀 글자'와 같게)
 * 2) 배포 → 새 배포 → 유형 '웹 앱' → 실행: 나 / 액세스: 모든 사용자 → 배포
 * 3) 나오는 웹 앱 주소(…/exec)와 KEY 를 앱의 '📊 정리표·규칙 → 구글 시트 연결'에 넣기
 * 앱에서 보내면 시트 두 장(약 현황 · 검사 시약)이 새로 채워져요. 다른 이름의 시트는 건드리지 않아요.
 * 약·시약 이름·개수·유통기한만 오가고, 환자·보호자 정보는 없어요. */
const KEY = '여기에-비밀-글자';
const NAMES = ['약 현황', '검사 시약'];   // 앱이 채울 수 있는 시트 이름

function doPost(e) {
  try {
    const d = JSON.parse(e.postData.contents);
    if (d.key !== KEY) return out({ ok: false, error: '비밀 글자가 달라요' });
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm');
    const tabs = (d.tabs || [{ name: NAMES[0], head: d.head, rows: d.rows }]).filter(function (t) { return NAMES.indexOf(t.name) >= 0; });
    tabs.forEach(function (t) { fill(ss, t, stamp); });
    return out({ ok: true, n: tabs.length ? tabs[0].rows.length : 0, t: tabs.length });
  } catch (err) {
    return out({ ok: false, error: String(err) });
  }
}

function fill(ss, t, stamp) {
  const sh = ss.getSheetByName(t.name) || ss.insertSheet(t.name);
  sh.clear();
  const head = t.head, rows = t.rows, n = head.length;
  sh.getRange(1, 1).setValue(t.name + ' · 앱에서 ' + stamp + ' 에 보냄 · ' + rows.length + '줄').setFontWeight('bold');
  sh.getRange(2, 1, 1, n).setValues([head]).setFontWeight('bold').setBackground('#e8eaf6');
  if (rows.length) {
    sh.getRange(3, 1, rows.length, n).setValues(rows);
    // 분류(장비)가 바뀌는 줄 위에 굵은 선, 주문 필요·기한 문제는 색 표시
    const iO = head.indexOf('주문 상태'), iE = head.indexOf('기한 상태');
    let prev = '';
    rows.forEach(function (r, i) {
      const line = 3 + i, cat = String(r[0]).split(' · ')[0] + (iE < 0 ? String(r[0]) : '');
      if (cat !== prev) { sh.getRange(line, 1, 1, n).setBorder(true, null, null, null, null, null, '#333333', SpreadsheetApp.BorderStyle.SOLID_MEDIUM); prev = cat; }
      const ex = iE < 0 ? '' : String(r[iE] || '');
      const bg = r[iO] === '주문 필요' ? '#ffe0e0' : ex.indexOf('지난') >= 0 ? '#ffd9a8' : ex ? '#fff4c2' : '';
      if (bg) sh.getRange(line, 1, 1, n).setBackground(bg);
    });
  }
  sh.setFrozenRows(2);
  sh.autoResizeColumns(1, n);
}

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
