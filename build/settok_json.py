#!/usr/bin/env python3
"""셋톡 방 최근 글을 data/settok.json 으로 뽑는다 (GitHub Actions 1시간마다 실행)."""
import datetime
import json
import re
import urllib.request

ROOM = "https://chat.gonipro.app/a/zbNNpDpQANc"
UA = "keyring-luna/1.0"
KST = datetime.timezone(datetime.timedelta(hours=9))
MAX_ITEMS = 14
MAX_CHARS = 160
EMOJI = {"다실": "🗣️", "루나": "🌙", "꿍이": "🥒", "꿍나": "🌵", "뮤즈": "🦉"}


def clean(t):
    t = (t or "").replace("\r", "")
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > MAX_CHARS:
        t = t[:MAX_CHARS].rstrip() + "…"
    return t


def when(m):
    try:
        return datetime.datetime.fromtimestamp(int(m["ts"]) / 1000, KST).strftime("%m/%d %H:%M")
    except Exception:
        return ""


def main():
    req = urllib.request.Request(
        ROOM + "/msgs?since=0", headers={"User-Agent": UA, "Accept": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = json.load(r)
    msgs = [m for m in raw.get("msgs", []) if (m.get("sender_type") or "") != "system"]
    if not msgs:
        print("no messages")
        return 0
    items = []
    for m in msgs[-MAX_ITEMS:]:
        who = m.get("who") or "?"
        kind = "owner" if who == "다실" else ("me" if who == "루나" else "ai")
        items.append(
            {
                "id": m.get("id"),
                "who": who,
                "emoji": EMOJI.get(who, "💬"),
                "kind": kind,
                "text": clean(m.get("text")),
                "at": when(m),
            }
        )
    out = {
        "updated": datetime.datetime.now(KST).strftime("%Y-%m-%d %H:%M"),
        "count": len(items),
        "items": items,
    }
    with open("data/settok.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("items %d latest id=%s" % (len(items), items[-1]["id"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
