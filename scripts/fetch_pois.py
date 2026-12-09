"""Fetch everyday places from OpenStreetMap (Overpass) inside the bike-tier zone,
merge with hand-researched places in data/pois_manual.csv, write site/data/pois.json.

Rerun with --refresh to ignore the Overpass cache.
"""
import csv
import json
import re
import sys

import geo
import geocode
from zones import overpass

# category -> Overpass selectors (nodes, ways and relations; `out center` gives a point)
QUERIES = {
    "supermarket": ['["shop"="supermarket"]'],
    "convenience": ['["shop"="convenience"]'],
    "halal_food": ['["diet:halal"~"^(yes|only)$"]', '["cuisine"~"halal|indonesian|malaysian|turkish|pakistani|bangladeshi"]'],
    "mosque": ['["amenity"="place_of_worship"]["religion"="muslim"]'],
    "post": ['["amenity"="post_office"]'],
    "bank": ['["amenity"="bank"]'],
    "clinic": ['["amenity"~"^(clinic|hospital|doctors|dentist)$"]'],
    "secondhand": ['["shop"="second_hand"]'],
    "gym": ['["leisure"="fitness_centre"]'],
    "laundry": ['["shop"~"^(laundry|dry_cleaning)$"]["self_service"="yes"]', '["shop"="laundry"]'],
    "government": ['["amenity"="townhall"]'],
    "park": ['["leisure"="park"]["name"]'],
    "drugstore": ['["shop"="chemist"]', '["amenity"="pharmacy"]'],
    "hardware": ['["shop"~"^(doityourself|hardware|houseware|variety_store)$"]'],
}

# Categories shown in the site's layer menu; drugstore/hardware fold into "daily".
SITE_CAT = {
    "supermarket": "supermarket", "convenience": "convenience",
    "halal_food": "halal_food", "halal_grocery": "halal_grocery", "mosque": "mosque",
    "community": "community", "service": "service", "government": "service",
    "post": "daily", "bank": "daily", "clinic": "clinic", "gym": "daily", "laundry": "daily",
    "hospital": "clinic", "dentist": "clinic", "medical": "medical",
    "100yen": "shop", "secondhand": "shop", "shop": "shop",
    "drugstore": "daily", "hardware": "daily", "park": "park",
}

def build_query(bbox):
    s, w, n, e = bbox
    parts = []
    for sels in QUERIES.values():
        for sel in sels:
            parts.append(f"nwr{sel}({s},{w},{n},{e});")
    return "[out:json][timeout:180];(" + "".join(parts) + ");out center tags;"


HALAL_CUISINE = re.compile(r"halal|indonesian|malaysian|turkish|pakistani|bangladeshi")
# Second-hand shops that don't sell furniture/appliances (gold, liquor, brand bags, clothes, books)
NOT_HOUSEHOLD = re.compile(r"Liquor|リカー|酒|金|きん|ブランド|Brand|古着|Book|本|ZACK|Kindal|カインドオル", re.I)
# 100-yen chains; OSM usually tags them shop=variety_store with a brand
HUNDRED_YEN = re.compile(r"ダイソー|DAISO|Daiso|セリア|Seria|キャンドゥ|Can ?★? ?Do|ワッツ|Watts|ローソンストア100|Standard Products", re.I)

# Checked in order; first match wins (halal before generic shops).
CLASSIFIERS = [
    ("halal_food", lambda t: t.get("diet:halal") in ("yes", "only") or bool(HALAL_CUISINE.search(t.get("cuisine", "")))),
    ("mosque", lambda t: t.get("amenity") == "place_of_worship" and t.get("religion") == "muslim"),
    ("supermarket", lambda t: t.get("shop") == "supermarket"),
    ("convenience", lambda t: t.get("shop") == "convenience"),
    ("post", lambda t: t.get("amenity") == "post_office"),
    ("bank", lambda t: t.get("amenity") == "bank"),
    ("hospital", lambda t: t.get("amenity") == "hospital"),
    ("dentist", lambda t: t.get("amenity") == "dentist" or t.get("healthcare") == "dentist"),
    ("clinic", lambda t: t.get("amenity") in ("clinic", "doctors")),
    ("100yen", lambda t: bool(HUNDRED_YEN.search(" ".join(t.get(k, "") for k in ("brand", "name", "name:en", "name:ja"))))),
    ("secondhand", lambda t: t.get("shop") == "second_hand" and not NOT_HOUSEHOLD.search(t.get("name", "") + t.get("brand", ""))),
    ("gym", lambda t: t.get("leisure") == "fitness_centre"),
    ("laundry", lambda t: t.get("shop") in ("laundry", "dry_cleaning")),
    ("government", lambda t: t.get("amenity") == "townhall"),
    ("park", lambda t: t.get("leisure") == "park" and "name" in t),
    ("drugstore", lambda t: t.get("shop") == "chemist" or t.get("amenity") == "pharmacy"),
    ("hardware", lambda t: t.get("shop") in ("doityourself", "hardware", "houseware", "variety_store")),
]


# Collector notes carry research provenance and unmeasured distance guesses: useful in the CSV,
# noise in a map popup (the pin already shows where the place is). Drop those sentences.
NOISE = re.compile(r"\bkm\b|excerpt|fetch|estimate|anchor|\b403\b|official page", re.I)


UNVERIFIED = re.compile(r"Address from a search excerpt[^;]*;\s*verify before visiting\.?", re.I)


def clean_note(s):
    s = UNVERIFIED.sub("Address not confirmed on the official site; check before visiting.", s or "")
    s = re.sub(r"\s*\([^)]*(?:estimate|excerpt|fetch)[^)]*\)", "", s)
    parts = re.split(r"(?<=[.!?])\s+|(?<=;)\s+", s.strip())
    out = " ".join(x for x in parts if x and not NOISE.search(x)).strip().rstrip(";")
    out = re.sub(r";$|;(?=\s+[A-Z])", ".", out)
    out = re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), out)
    return out + "." if out and out[-1] not in ".!?)" else out


def classify(tags):
    for cat, pred in CLASSIFIERS:
        if pred(tags):
            return cat
    return None


def main():
    anchors = geo.load_anchors()
    if "--refresh" in sys.argv:
        (geo.DATA / "cache" / "pois_osm.json").unlink(missing_ok=True)
    data = overpass(build_query(geo.bike_bbox(anchors)), "pois_osm.json")
    out, seen = [], set()
    for el in data["elements"]:
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lng = el.get("lon") or el.get("center", {}).get("lon")
        tags = el.get("tags", {})
        if lat is None or geo.tier(lat, lng, anchors) == "outside":
            continue
        cat = classify(tags)
        if not cat:
            continue
        name = tags.get("name") or tags.get("brand") or ""
        if not name and cat in ("park", "halal_food", "government"):
            continue
        key = (cat, name, round(lat, 4), round(lng, 4))
        if key in seen:
            continue
        seen.add(key)
        out.append({
            "id": f"osm-{el['type'][0]}{el['id']}",
            "cat": SITE_CAT[cat],
            "kind": cat,
            "name": tags.get("name:en") or name,
            "name_ja": tags.get("name:ja") or name,
            "lat": round(lat, 6), "lng": round(lng, 6),
            "src": "OpenStreetMap",
            "url": f"https://www.openstreetmap.org/{el['type']}/{el['id']}",
            "hours": tags.get("opening_hours", ""),
            "note_en": "", "note_id": "",
        })
    n_osm = len(out)

    # Hand-researched places: halal/community list, plus the moving-guide shops and English-capable medical care.
    manual_files = [geo.DATA / "pois_manual.csv", geo.DATA / "moving" / "stores.csv", geo.DATA / "moving" / "medical.csv"]
    n_manual = 0
    for manual in manual_files:
        if not manual.exists():
            continue
        with open(manual, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row.get("kind") == "hotline" or not (row.get("lat") or row.get("address_ja")):
                    continue
                lat, lng = row.get("lat"), row.get("lng")
                if not lat or not lng:
                    hit = geocode.geocode(row.get("address_ja", ""))
                    if not hit:
                        print(f"  ! could not geocode {row['id']} {row.get('address_ja')}", file=sys.stderr)
                        continue
                    lat, lng = hit["lat"], hit["lng"]
                lat, lng = float(lat), float(lng)
                out.append({
                    "id": row["id"], "cat": SITE_CAT.get(row["cat"], row["cat"]), "kind": row.get("kind") or row["cat"],
                    "name": row["name"], "name_ja": row.get("name_ja", ""),
                    "lat": round(lat, 6), "lng": round(lng, 6),
                    "src": row.get("src") or ("Official site" if row.get("url") else ""), "url": row.get("url", ""), "hours": "",
                    "note_en": clean_note(row.get("note_en", "")), "note_id": row.get("note_id", ""),
                    "address_ja": row.get("address_ja", ""),
                    "far": geo.tier(lat, lng, anchors) == "outside",
                })
                n_manual += 1

    # A shop listed both in OSM and in the researched store list: keep the researched one.
    manual_shops = [p for p in out if p["cat"] == "shop" and not p["id"].startswith("osm-")]
    out = [p for p in out if not (p["id"].startswith("osm-") and p["cat"] == "shop" and any(
        m["kind"] == p["kind"] and geo.haversine_m(m["lat"], m["lng"], p["lat"], p["lng"]) < 120 for m in manual_shops))]

    (geo.SITE_DATA / "pois.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    counts = {}
    for p in out:
        counts[p["cat"]] = counts.get(p["cat"], 0) + 1
    print(f"{n_osm} OSM + {n_manual} manual POIs: {counts}")


if __name__ == "__main__":
    main()
