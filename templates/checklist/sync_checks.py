#!/usr/bin/env python3
"""경민이 체크리스트 페이지에서 누른 체크를 state/used.json 에 반영한다.

사용: python3 templates/checklist/sync_checks.py <checks.json>
- checks.json 은 아티팩트 저장 공간(checks 컬렉션)의 내용을 {"항목 id": true/false} 로 적은 파일.
- true  : pending 에 있으면 posted 로 옮긴다(체크 = 게시 완료).
- false : posted 에 있으면 옮기지 않고 알려 주기만 한다(경민에게 확인).
- checks 에 없는 항목은 그대로 둔다.
"""
import datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ids import ensure_ids

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PATH = os.path.join(ROOT, "state", "used.json")
d = json.load(open(PATH, encoding="utf-8"))
checks = json.load(open(sys.argv[1], encoding="utf-8"))
ensure_ids(d)
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d")
moved, keep = [], []
for x in d["pending"]:
    if checks.get(x["id"]) is True:
        x["note"] = (x["note"] + " / " if x.get("note") else "") + "체크리스트에서 게시 체크(%s 반영)" % today
        moved.append(x)
    else:
        keep.append(x)
d["posted"] += moved
d["pending"] = keep
json.dump(d, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
open(PATH, "a", encoding="utf-8").write("\n")
known = {x["id"] for x in d["posted"] + d["pending"]}
print("게시로 옮김:", [x["id"] for x in moved])
print("체크가 풀려 있는 게시 항목(확인 필요):", [x["id"] for x in d["posted"] if checks.get(x["id"]) is False])
print("기록에 없는 체크:", [k for k in checks if k not in known])
