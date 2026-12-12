# 셈터 — 생활·금융 계산기 모음 (정적 사이트)

- 빌드: `python3 build.py` → `dist/` (외부 라이브러리 없음, Python 3 표준 라이브러리만)
- 계산 테스트: `node tests/calc.test.js`
- 설정: `config.json`
  - `base_url`: 산 도메인 (예: `https://semteo.kr`). 바꾸면 canonical·sitemap·CNAME 자동 반영
  - `adsense_client`: `ca-pub-...` 넣으면 광고 스크립트·ads.txt 자동 생성. `adsense_slots` 비우면 자동광고만
  - `adfit_units`: 카카오 애드핏 단위 ID (애드센스가 없을 때만 사용)
  - `google_site_verification`, `naver_site_verification`: 검색 등록 인증 코드
  - `contact_email`: 문의·개인정보처리방침에 표시할 이메일
- 계산기 추가: `pages.py` TOOLS에 항목 추가 → `src/js/calc.js`에 계산 함수, `src/js/ui.js`에 화면 함수(`H.<tool>`) 추가 → 테스트 추가
- 다른 사이트로 복제: 폴더 복사 후 `config.json`, `pages.py`만 바꾸기
- 링크는 모두 상대 경로라 `github.io/저장소/` 아래나 자체 도메인 어디서든 동작
- 배포: dist/ 내용을 GitHub Pages(또는 Cloudflare Pages)에 올림
