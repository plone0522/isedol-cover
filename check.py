"""이세돌 커버곡 공개 상태 확인 — GitHub Actions가 30분마다 실행합니다.

docs/covers.json 의 영상들을 유튜브에서 확인해 docs/status.json 에 기록합니다.
- 비공개/삭제 → 공개 로 바뀌면 '복구' 이벤트를 남깁니다.
- 처음 보는 영상은 기준선으로만 기록하고 이벤트를 만들지 않습니다.
- 저장소 Secrets 에 YOUTUBE_API_KEY 가 있으면 공식 API로, 없으면 oEmbed로 확인합니다.
"""
import json, os, sys, time, urllib.request, urllib.error, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
COVERS = os.path.join(ROOT, "docs", "covers.json")
STATUS = os.path.join(ROOT, "docs", "status.json")
KEY = os.environ.get("YOUTUBE_API_KEY", "").strip()
UA = {"User-Agent": "Mozilla/5.0 (isedol-cover-tracker)"}


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception:
        return 0, b""


def check_oembed(vid):
    """public / private / gone / None(이번엔 판단 불가)"""
    u = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
        "https://www.youtube.com/watch?v=" + vid, safe="")
    for attempt in range(3):
        code, body = get(u)
        if code == 200:
            try:
                return "public", json.loads(body).get("title", "")
            except Exception:
                return "public", ""
        if code in (401, 403):
            return "private", ""
        if code in (400, 404):
            return "gone", ""
        time.sleep(2 + attempt * 3)  # 429·5xx·네트워크 오류 → 잠시 후 재시도
    return None, ""


def check_api(ids):
    res = {}
    for i in range(0, len(ids), 50):
        chunk = ids[i:i + 50]
        u = "https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode(
            {"part": "status,snippet", "id": ",".join(chunk), "maxResults": 50, "key": KEY})
        code, body = get(u)
        if code != 200:
            print("API 오류", code, body[:200], file=sys.stderr)
            return None
        items = {x["id"]: x for x in json.loads(body).get("items", [])}
        for vid in chunk:
            x = items.get(vid)
            if x:
                ps = x["status"]["privacyStatus"]
                res[vid] = ("unlisted" if ps == "unlisted" else "public", x["snippet"]["title"])
            else:
                res[vid] = ("private", "")  # API로는 비공개와 삭제를 구분할 수 없음
    return res


def main():
    covers = json.load(open(COVERS, encoding="utf-8"))
    ids = list(dict.fromkeys(c["id"] for c in covers))
    try:
        st = json.load(open(STATUS, encoding="utf-8"))
    except Exception:
        st = {"videos": {}, "events": [], "firstCheckedAt": now()}
    V, E = st.setdefault("videos", {}), st.setdefault("events", [])

    results = check_api(ids) if KEY else None
    method = "api" if results is not None else "oembed"
    if results is None:
        with ThreadPoolExecutor(6) as ex:
            results = dict(zip(ids, ex.map(check_oembed, ids)))

    t = now()
    pub = lambda s: s in ("public", "unlisted")
    unknown = 0
    for vid in ids:
        s, title = results.get(vid, (None, ""))
        if s is None:
            unknown += 1
            continue
        v = V.get(vid)
        if v is None:  # 처음 보는 영상: 기준선
            V[vid] = {"status": s, "firstSeen": t, "changedAt": t, "checkedAt": t, "restoredAt": None, "baseline": True}
            if title:
                V[vid]["title"] = title
            continue
        v["checkedAt"] = t
        if title:
            v["title"] = title
        prev = v["status"]
        if prev == s:
            continue
        v["status"], v["changedAt"] = s, t
        if pub(s) and not pub(prev):
            v["restoredAt"], v["baseline"] = t, False
            E.insert(0, {"t": t, "type": "restore", "id": vid})
        elif pub(prev) and not pub(s):
            E.insert(0, {"t": t, "type": "hidden", "id": vid})

    del E[500:]
    st["checkedAt"], st["method"], st["unknown"] = t, method, unknown
    json.dump(st, open(STATUS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n_pub = sum(1 for v in V.values() if pub(v["status"]))
    print(f"[{method}] 확인 {len(ids)}개 · 공개 {n_pub} · 판단 불가 {unknown} · 이벤트 {len(E)}")


if __name__ == "__main__":
    main()
