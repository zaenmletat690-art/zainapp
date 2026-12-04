#!/usr/bin/env python3
import json, os, time, urllib.parse, urllib.request

API = "https://api.dailymotion.com/videos"
OUT = "catalog.json"
MIN = 1200          # أطول من 20 دقيقة
PAGES = 8
PER = 100

TERMS = [
 "full movie","short drama","full film","pelicula completa","film complet",
 "action movie","kung fu","healing drama","beggar","poor man",
 "hindi movie","turkish film","anime movie","horror film","comedy film",
 "documentary full","war film","romance film","revenge drama","ceo drama",
 "short film","feature film","classic movie","crime film","thriller full",
 "drama series","telenovela","dizi","pelicula","action full","movie hd",
 "full hd movie","فيلم","مسلسل","شفاء","متسول",
]

def call(params):
    url = API + "?" + urllib.parse.urlencode(params)
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8", "ignore"))
        except Exception:
            time.sleep(1.5 * (i + 1))
    return {}

def load():
    if os.path.exists(OUT):
        try:
            return json.load(open(OUT))
        except Exception:
            return []
    return []

def main():
    db = load()
    seen = {v["id"] for v in db}
    print("موجود عندك:", len(db))
    for term in TERMS:
        for page in range(1, PAGES + 1):
            j = call({"search": term,
                      "fields": "id,title,duration,thumbnail_480_url,views_total",
                      "limit": PER, "page": page,
                      "longer_than": MIN, "sort": "recent"})
            lst = j.get("list") or []
            if not lst:
                break
            for v in lst:
                if v["id"] in seen:
                    continue
                if not v.get("title") or len(v["title"]) < 4:
                    continue
                seen.add(v["id"])
                db.append({"id": v["id"], "title": v["title"],
                           "dur": v.get("duration", 0),
                           "thumb": v.get("thumbnail_480_url", ""),
                           "views": v.get("views_total", 0), "term": term})
            json.dump(db, open(OUT, "w"), ensure_ascii=False)
            print(term, "| صفحة", page, "| المجموع", len(db))
            time.sleep(0.4)
            if not j.get("has_more"):
                break
        json.dump(db, open(OUT, "w"), ensure_ascii=False)
    print("خلصنا. المجموع:", len(db))

main()
