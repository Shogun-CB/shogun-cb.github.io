# 작업 전에 읽을 것

- 이 저장소의 규칙은 모두 `README.md` 에 있습니다. 고칠 사이트의 항목을 먼저 읽고 시작합니다.
- **키차트사무라이에 회사를 넣거나 고칠 때**
  1. `README.md` 의 "새 회사를 넣을 때 꼭 채울 칸" 을 전부 채웁니다. 소식별 주가 반영(`seen`), 경영진 매매(`ins`), 외부 지표(`ext`)도 처음부터 넣습니다.
  2. 올리기 전에 `python3 keychart-samurai/check.py us:티커` 를 돌려 "빠진 회사 0 곳" 을 확인합니다.
  3. 정말 넣을 게 없는 칸만 `keychart-samurai/info/none.json` 에 이유를 적습니다. 꼴은 `{"칸 이름": {"us-티커": "이유"}}` 입니다.
- 여러 곳에서 같이 고치는 저장소입니다. 올리기 전에 `git fetch` 와 `git rebase origin/main` 을 합니다.
