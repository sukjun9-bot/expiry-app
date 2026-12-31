"""뒤로 가기: 창부터 닫고, 한 번 더 눌러야 꺼짐 (방문 기록을 한 칸씩 뒤로 가서 확인해요. 크롬이 만진 적 없는 칸을 건너뛰는 규칙까지는 흉내 내지 못해요)"""
from common import *
cdp=a.ctx.new_cdp_session(pg)
def back():
    # 주소창·휴대폰의 뒤로 가기 단추 대신 방문 기록에서 한 칸 뒤로
    h=cdp.send('Page.getNavigationHistory');i=h['currentIndex']
    if i:cdp.send('Page.navigateToHistoryEntry',{'entryId':h['entries'][i-1]['id']})
    pg.wait_for_timeout(300)
gone=lambda:'/app/' not in pg.url
said=lambda:a.js("document.querySelector('#toast').classList.contains('on')") and '한 번 더' in tx('toastT')
def fresh(tab='list'):
    a.set(data());pg.goto('about:blank');a.open();pg.click(f'[data-t={tab}]');pg.wait_for_timeout(150)
fresh();back();ck('첫 번째: 안 꺼지고 알려 줌',not gone() and said());back();ck('두 번째: 꺼짐',gone(),pg.url)
fresh();back();pg.click('[data-t=kit]');back();ck('알림 뒤에 앱을 만지면 다시 두 번',not gone() and said());pg.wait_for_timeout(2700);ck('  알림은 잠깐만',not a.js("document.querySelector('#toast').classList.contains('on')"));back();ck('  그다음에 꺼짐',gone())
fresh('kit');pg.click('[data-kcgo]');back();ck('재고조사 화면이면 그 화면만 닫음',not gone() and pg.is_hidden('#kcBox') and not said());back();ck('  다음은 알림',not gone() and said());back();ck('  그다음에 꺼짐',gone())
fresh();pg.click('#rpBtn');pg.click('[data-rpid=pBox]');ck('정리표 위에 약 창',on('pSheet'));back();ck('  위의 약 창만 닫음',not on('pSheet') and pg.is_visible('#rpBox'));back();ck('  한 번 더면 정리표',not gone() and pg.is_hidden('#rpBox'))
fresh();a.js("()=>window.__t.openCnt('pBox')");a.js("()=>window.__t.ask('물음','',[['네','pri',()=>{window.__y=1}]])");pg.wait_for_timeout(100);pg.click('#askT');back();ck('확인 물음은 취소로(실행 안 함), 아래 창은 그대로',not on('ask') and on('cSheet') and not a.js('window.__y||0'))
fresh();pg.reload();pg.wait_for_timeout(500);back();ck('새로고침한 뒤에도 바로 안 꺼짐',not gone() and said())
fresh();a.log('clear');back();pg.click('[data-t=list]');back();ck('뒤로 가기만으로는 저장소에 아무것도 안 씀',not [l for l in a.log() if l['m']!='GET'])
end()
