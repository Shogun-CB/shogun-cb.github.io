# SHOGUN

사무라이 대시보드 모음 by CB — https://shogun-cb.github.io

- `index.html` 메인화면 (카드 목록은 파일 안 `const S=[...]`에 한 줄씩 추가)
- 각 사무라이는 별도 레포 (수출사무라이: CBturbomax/Export-Samurai)
- `tech-samurai/` 테크사무라이. 이 레포 안에 있고 `.github/workflows/tech-samurai.yml`이 `update.py`로 `data.json`을 갱신
  - 실적은 `.github/workflows/tech-live.yml`이 `live.py`로 1분마다 새 보도자료를 확인해 바로 반영하고, 정식 분기보고서가 나오면 `update.py`가 그 값으로 교체
  - `디램 캐파` 탭은 자동 갱신이 아닙니다. 숫자는 `dram.json`에 2026년 12월 23일 손으로 옮겨 적었습니다(천 장/월, 출처 링크는 같은 파일 `src`)
    - 새 증권사 보고서(트렌드포스 자료의 회사·공장별 분기 표)가 나오면 `q`에 분기를 더하고 `co`·`world`·`fab`의 같은 자리에 값을 넣은 뒤, 첫 전망 분기 `fc`, 연말 표 `yr`·`year`·`yfc`, HBM 표 `hx`·`hbm`·`big3`, 정리한 날 `asof`, 출처 `src`를 고칩니다
    - 숫자를 못 찾은 분기는 이어서 채우지 말고 `null`로 둡니다. 기준이 다른 조사(테크인사이츠, 연평균 값)는 섞지 않습니다
