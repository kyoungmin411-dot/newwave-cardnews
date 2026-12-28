"""체크리스트 항목 이름(id) 규칙. 한 번 붙인 이름은 바꾸지 않는다(이름이 바뀌면 체크가 다른 작업물에 붙는다)."""


def ensure_ids(d):
    """posted·pending 중 id 가 없는 항목에 날짜-형식(-2, -3 …) 이름을 붙인다. 붙인 개수를 돌려준다."""
    items = d["posted"] + d["pending"]
    used = {x["id"] for x in items if x.get("id")}
    added = 0
    for x in sorted(items, key=lambda r: r["date"]):
        if x.get("id"):
            continue
        base = "%s-%s" % (x["date"], x.get("format") or "cardnews")
        name, n = base, 1
        while name in used:
            n += 1
            name = "%s-%d" % (base, n)
        x["id"] = name
        used.add(name)
        added += 1
    return added
