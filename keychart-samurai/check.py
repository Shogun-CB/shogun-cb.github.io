#!/usr/bin/env python3
"""새 회사를 넣은 뒤 빠진 칸이 없는지 봄.  python3 keychart-samurai/check.py [us:NET ...]   (회사를 안 적으면 전부)
빠진 칸이 있으면 1 로 끝난다. 정말 넣을 게 없는 칸은 info/none.json 에 이유를 적으면 넘어간다."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NEED = [("dig", "깊이 보기"), ("base", "사업의 핵심"), ("root", "창업 이야기"), ("path", "걸어온 길"), ("moat", "핵심 경쟁력"), ("wall", "진입장벽"), ("eye", "시장이 보는 쟁점"), ("ev", "주가 사건"), ("mk1", "시장이 보는 지표"),
        ("call", "컨콜 핵심 발언, 기대와 걱정"), ("tone", "컨콜 톤 변화, 회사 전망 대비 실제"), ("seen", "소식별 주가 반영 정도"), ("ins", "경영진 매매(미국 회사)"), ("ext", "회사별 외부 지표"), ("issue", "최근 이슈")]
none = json.loads((HERE / "info/none.json").read_text(encoding="utf-8"))
keys = [a.replace(":", "-") for a in sys.argv[1:]] or sorted(p.stem for p in (HERE / "base").glob("*.json"))
bad = 0
for k in keys:
    miss = [f"{d}/ {n}" for d, n in NEED if not (HERE / d / f"{k}.json").exists() and not (d == "ins" and k[:3] != "us-") and k not in none.get(d, {})]
    if miss:
        bad += 1
        print(f"::warning::{k} 빠진 칸: " + ", ".join(miss))
print("빠진 회사", bad, "곳")
sys.exit(1 if bad else 0)
