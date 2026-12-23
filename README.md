# SHOGUN

사무라이 대시보드 모음 by CB — https://shogun-cb.github.io

- `index.html` 메인화면 (카드 목록은 파일 안 `const S=[...]`에 한 줄씩 추가)
- 각 사무라이는 별도 레포 (수출사무라이: CBturbomax/Export-Samurai)
- `tech-samurai/` 테크사무라이. 이 레포 안에 있고 `.github/workflows/tech-samurai.yml`이 `update.py`로 `data.json`을 갱신
  - 실적은 `.github/workflows/tech-live.yml`이 `live.py`로 1분마다 새 보도자료를 확인해 바로 반영하고, 정식 분기보고서가 나오면 `update.py`가 그 값으로 교체
  - `디램 캐파` 탭은 `dram.json`(천 장/월)을 그립니다. `.github/workflows/tech-dram.yml`이 매일 09:12에 `dram.py`로 새 보고서를 확인합니다
    - 하나증권(반도체 김록호) 분기·공장별 표와 HBM 그림 → `q` `co` `world` `fab` `fc` `hx` `hbm` `big3`. 2023년 이후 표가 실린 때: 23년 11월, 24년 9월, 26년 2월, 26년 11월
    - DS투자증권(반도체) 회사별 연말 캐파 표 → `yr` `year`의 전망 해. 실린 때: 26년 7월, 26년 11월
    - 표의 공장 합과 합계가 다르거나 지금 값과 크게 다르면 넣지 않고 작업이 실패로 남습니다(깃허브가 메일을 보냄). 그때는 표를 눈으로 보고 `dram.py`의 공장 이름(`FAB`)이나 값을 고칩니다
    - 2018~2025년 숫자는 2026년 12월 23일에 여러 증권사 보고서에서 손으로 옮겼습니다. 숫자를 못 찾은 분기는 `null`로 둡니다. 기준이 다른 조사(테크인사이츠, 연평균 값)는 섞지 않습니다
    - 지난 보고서에서 표가 실린 때 찾기: `python3 dram.py scan hana 2024-01-01`
  - `보안` 탭은 `security.json`을 그립니다. `.github/workflows/tech-security.yml`이 매일 07:47에 `security.py`로 랜섬룩·AI 해킹 인시던트·취약점(CISA·NIST)·유출(HIBP)·대만 월매출·어닝사무라이 실적을 받습니다. 한국 반기 신고(과기정통부 보도자료), 코브웨어 몸값, 클라우드플레어 디도스, 회사별 연간 반복 매출(실적 보도자료)도 새 숫자가 나오면 저절로 붙습니다. 한 곳이 실패하면 그 자료만 전 값을 두고 작업이 실패로 남습니다
  - `AI 산업` 탭은 `ai.json`을 그립니다. `.github/workflows/tech-ai.yml`이 매일 06:23에 `ai.py`로 인구조사국 기업 AI 사용률·램프 AI 지수·npm 내려받기·인디드 채용공고·스택오버플로 질문·에포크 AI(매출·데이터센터·칩)·에너지정보청 전력을 받습니다. 한 곳이 실패하면 그 자료만 전 값을 두고 작업이 실패로 남습니다. 인구조사국이 질문을 또 바꾸면 `ai.py`의 `btos`에서 질문 문구를 고칩니다
  - `AI 산업 > 코딩·GPU·모델·전력` 칸은 `ai_live.json`을 그립니다. `.github/workflows/tech-ai-live.yml`이 하루 네 번 `ai_live.py`로 깃허브 AI 코드 수정·npm·파이썬 내려받기·H100 회사별 요금·GPU 종류별 대여료·LM아레나·도미니언 전력을 받습니다. 모두 달마다 묶고 24년 1월 앞뒤부터 담습니다(도구는 나온 달부터, GPU 종류별은 1년만 줘서 쌓아 감). 깃허브는 한 번에 다 못 세면 다음 실행이 이어서 옛 달을 채웁니다
