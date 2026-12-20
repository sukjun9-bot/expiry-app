/* 약 현황 시트 받는 쪽 (구글 시트 → 확장 프로그램 → Apps Script 에 붙여 넣기)
 * 1) 아래 KEY 를 병원만 아는 글자로 바꾸기 (앱의 '비밀 글자'와 같게)
 * 2) 배포 → 새 배포 → 유형 '웹 앱' → 실행: 나 / 액세스: 모든 사용자 → 배포
 * 3) 나오는 웹 앱 주소(…/exec)와 KEY 를 앱의 '📊 약 현황 구글 시트'에 넣기
 * 약 이름·개수·유통기한만 오가고, 환자·보호자 정보는 없어요. */
const KEY = '여기에-비밀-글자';
const SHEET = '약 현황';

function doPost(e) {
  try {
    const d = JSON.parse(e.postData.contents);
    if (d.key !== KEY) return out({ ok: false, error: '비밀 글자가 달라요' });
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sh = ss.getSheetByName(SHEET) || ss.insertSheet(SHEET);
    sh.clear();
    const head = d.head, rows = d.rows, n = head.length;
    const stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm');
    sh.getRange(1, 1).setValue('약 현황 · 앱에서 ' + stamp + ' 에 보냄 · ' + rows.length + '종').setFontWeight('bold');
    sh.getRange(2, 1, 1, n).setValues([head]).setFontWeight('bold').setBackground('#e8eaf6');
    if (rows.length) {
      sh.getRange(3, 1, rows.length, n).setValues(rows);
      // 분류가 바뀌는 줄 위에 굵은 선, 주문 필요·기한 문제는 색 표시
      let prev = '';
      rows.forEach(function (r, i) {
        const line = 3 + i, cat = String(r[0]).split(' · ')[0];
        if (cat !== prev) { sh.getRange(line, 1, 1, n).setBorder(true, null, null, null, null, null, '#333333', SpreadsheetApp.BorderStyle.SOLID_MEDIUM); prev = cat; }
        if (r[8] === '주문 필요') sh.getRange(line, 1, 1, n).setBackground('#ffe0e0');
        else if (String(r[5]).indexOf('지난') === 0) sh.getRange(line, 1, 1, n).setBackground('#ffd9a8');
        else if (r[5]) sh.getRange(line, 1, 1, n).setBackground('#fff4c2');
      });
    }
    sh.setFrozenRows(2);
    sh.autoResizeColumns(1, n);
    return out({ ok: true, n: rows.length });
  } catch (err) {
    return out({ ok: false, error: String(err) });
  }
}

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
