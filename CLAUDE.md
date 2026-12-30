# 작업 전에 읽을 것

- 이 저장소의 규칙은 모두 `README.md` 에 있습니다. 고칠 사이트의 항목을 먼저 읽고 시작합니다.
- **키차트사무라이에 회사를 넣거나 고칠 때**
  1. `README.md` 의 "새 회사를 넣을 때 꼭 채울 칸" 을 전부 채웁니다. 소식별 주가 반영(`seen`), 경영진 매매(`ins`), 외부 지표(`ext`)도 처음부터 넣습니다.
  2. 숫자는 `python3 keychart-samurai/draft.py us:티커` 로 초안을 뽑아 씁니다. 톤 변화와 기대·걱정 같은 판단은 컨콜을 읽고 직접 씁니다.
     매출 구성·수주잔고가 부실하면(`draft.py weak us:티커`) 원자료에서 찾아 `hist/` 에 넣어 남깁니다.
  3. 올리기 전에 `python3 keychart-samurai/check.py us:티커` 로 "빠진 회사 0 곳" 을, `draft.py check us:티커` 로 주가 사건 숫자가 맞는지를 확인합니다.
  4. 정말 넣을 게 없는 칸만 `keychart-samurai/info/none.json` 에 이유를 적습니다. 꼴은 `{"칸 이름": {"us-티커": "이유"}}` 입니다.
- 여러 곳에서 같이 고치는 저장소입니다. 올리기 전에 `git fetch` 와 `git rebase origin/main` 을 합니다.
