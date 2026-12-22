# SHOGUN

사무라이 대시보드 모음 by CB — https://shogun-cb.github.io

- `index.html` 메인화면 (카드 목록은 파일 안 `const S=[...]`에 한 줄씩 추가)
- 각 사무라이는 별도 레포 (수출사무라이: CBturbomax/Export-Samurai)
- `tech-samurai/` 테크사무라이. 이 레포 안에 있고 `.github/workflows/tech-samurai.yml`이 `update.py`로 `data.json`을 갱신
  - 실적은 `.github/workflows/tech-live.yml`이 `live.py`로 1분마다 새 보도자료를 확인해 바로 반영하고, 정식 분기보고서가 나오면 `update.py`가 그 값으로 교체
