# expiry-app

일반약품 유통기한·재고 체크 앱. 열 때 `?r=병원코드`를 붙여서 엽니다. 병원 코드는 이 저장소에 적지 않습니다.

인수인계(작업 규칙·구조·남은 일): [docs/handoff.md](docs/handoff.md)

- 자동 시험: `sh tests/all.sh`
- 표준코드 목록에 한 통 수량 채우기: `python3 tools/make_codes.py 약가마스터.csv`
- 자료 출처: 건강보험심사평가원 약가마스터 의약품표준코드(공공데이터포털), 농림축산검역본부 동물용의약품 허가목록 · 바코드 읽기: zxing-wasm (`lib/`)
