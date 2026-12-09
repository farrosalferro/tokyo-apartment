"""Build site/data/moving.json for the "Moving" tab.

Inputs (all in data/moving/):
  guide.json                hand-written text: intro, timeline, section layout, budget lines
  movers_disposal.json      research rows (collector output)
  furniture.json            research rows
  utilities_internet.json   research rows
  medical.csv               English-capable medical care; only the hotlines go in the tab
                            (the clinics are map pins via fetch_pois.py)

Each section group in guide.json picks rows by file + section (+ optional id list / id prefix
exclusions), so re-running the collectors and this script refreshes the tab.
"""
import csv
import json
import re
import statistics

import geo

MV = geo.DATA / "moving"
KEEP = ["name", "name_ja", "what", "price_min", "price_max", "price_unit", "price_basis",
        "lead_time", "url", "source_url", "fetched_at", "notes", "item", "priority"]


def load_rows():
    rows = {}
    for f in ("movers_disposal", "furniture", "utilities_internet"):
        p = MV / f"{f}.json"
        rows[f] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    med = []
    p = MV / "medical.csv"
    if p.exists():
        with open(p, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["kind"] == "hotline":
                    med.append({"id": r["id"], "section": "hotline", "name": r["name"], "name_ja": r["name_ja"],
                                "what": r["note_en"], "url": r["url"], "source_url": r["source_url"],
                                "english_support": "yes" if "en" in r["languages"].split(";") else "no"})
    rows["medical"] = med
    return rows


# Research-process sentences ("returned 403 on direct fetch", "excerpt") stay in the .md/.json
# research files; readers of the guide only need what the place offers.
PROCESS = re.compile(r"\b403\b|\b503\b|fetch|bot check|blocked|excerpt|not bypassed", re.I)


def tidy(text):
    text = text or ""
    if not PROCESS.search(text):
        return text
    text = re.sub(r"\s*\([^)]*(?:403|503|fetch|blocked)[^)]*\)", "", text)
    text = re.sub(r"^\s*Excerpts?:\s*(\w)", lambda m: m.group(1).upper(), text)
    text = re.sub(r"\bExcerpts?:\s*", "", text).strip()
    # Split into clauses but keep each separator, so the kept clauses rejoin exactly as written.
    tok = re.split(r"((?<!e\.g)(?<!i\.e)\.\s+|;\s+|,\s+so\s+)", text)
    out, first = "", True
    for k in range(0, len(tok), 2):
        seg = tok[k]
        if not seg or PROCESS.search(seg):
            continue
        if first:
            if k:
                seg = seg[:1].upper() + seg[1:]
        else:
            out += tok[k - 1]
        out += seg
        first = False
    out = out.strip().rstrip(";,")
    return out + "." if out and not out.endswith((".", "!", "?", ")")) else out


# The site itself could not be read: a "Checked <date>" stamp would overstate what was verified.
UNREAD = re.compile(r"\b403\b|\b503\b|blocked|could not be fetched|not fetchable|not fetched|bot check|unreachable", re.I)


def norm(r):
    out = {k: r.get(k) for k in KEEP if r.get(k) not in (None, "")}
    if UNREAD.search(f"{r.get('what', '')} {r.get('notes', '')}") and r.get("price_basis") != "published":
        out.pop("fetched_at", None)
    if str(out.get("price_unit", "")).lower().startswith("yen"):
        out["price_unit"] = re.sub(r"^yen\b[\s,]*", "", out["price_unit"], flags=re.I)
    for k in ("what", "notes"):
        if k in out:
            out[k] = tidy(out[k])
            if not out[k]:
                del out[k]
    out["english"] = r.get("english_support", "unknown")
    how = r.get("how_to_book") or r.get("how_to_apply")
    if how:
        out["how"] = how
    contract = "; ".join(x for x in (r.get("contract_term"), r.get("cancel_fee") and f"cancel fee: {r['cancel_fee']}") if x)
    if contract:
        out["contract"] = contract
    if r.get("invoice_split") in ("yes", "no"):
        out["notes"] = (out.get("notes", "") + f" Split invoice: {r['invoice_split']}.").strip()
    return out


def pick(rows, g):
    src = rows[g["file"]]
    if "ids" in g:
        by_id = {r["id"]: r for r in src}
        missing = [i for i in g["ids"] if i not in by_id]
        if missing:
            raise SystemExit(f"guide.json group {g.get('title')!r}: unknown ids {missing}")
        sel = [by_id[i] for i in g["ids"]]
    else:
        secs = set(g["sections"])
        sel = [r for r in src if r.get("section") in secs]
        for pre in g.get("exclude_prefix", []):
            sel = [r for r in sel if not r["id"].startswith(pre)]
        if g.get("include_prefix"):
            sel = [r for r in sel if any(r["id"].startswith(p) for p in g["include_prefix"])]
    rows_out = [norm(r) for r in sel]
    # A row with neither a description nor a price is only a "couldn't read this site" note.
    return [r for r in rows_out if r.get("what") or r.get("price_min") is not None or r.get("price_max") is not None]


def listing_stats():
    L = json.loads((geo.SITE_DATA / "listings.json").read_text(encoding="utf-8"))
    out = {}
    for key, flag in (("furnished", True), ("unfurnished", False)):
        xs = sorted(x["upfront"] for x in L if x.get("furnished") is flag and x.get("layout") != "1LDK")
        q = lambda p: xs[int(p * (len(xs) - 1))]
        out[key] = {"n": len(xs), "p25": q(0.25), "median": round(statistics.median(xs)), "p75": q(0.75)}
    return out


def yen(n):
    return f"¥{round(n):,}"


def budget_html(b, stats):
    """Two scenarios (unfurnished vs furnished room), each a low-high range."""
    lines = []
    tot = {"unfurnished": [0, 0], "furnished": [0, 0]}
    for line in b["lines"]:
        cells = []
        for scen in ("unfurnished", "furnished"):
            v = line.get(scen)
            if v == "listings":
                s = stats[scen]
                v = [s["p25"], s["p75"]]
            if v is None:
                cells.append("<td class='num'>—</td>")
                continue
            tot[scen][0] += v[0]
            tot[scen][1] += v[1]
            cells.append(f"<td class='num'>{yen(v[0])}–{yen(v[1])}</td>" if v[0] != v[1] else f"<td class='num'>{yen(v[0])}</td>")
        lines.append(f"<tr><td>{line['label']}<br><small>{line.get('note', '')}</small></td>{''.join(cells)}</tr>")
    foot = "".join(f"<td class='num'><b>{yen(lo)}–{yen(hi)}</b></td>" for lo, hi in (tot["unfurnished"], tot["furnished"]))
    return (f"{b['intro_html']}<table><thead><tr><th>One-time cost</th><th class='num'>Unfurnished room</th>"
            f"<th class='num'>Furnished room</th></tr></thead><tbody>{''.join(lines)}</tbody>"
            f"<tfoot><tr><td><b>Total</b></td>{foot}</tr></tfoot></table>{b['outro_html']}")


def main():
    guide = json.loads((MV / "guide.json").read_text(encoding="utf-8"))
    rows = load_rows()
    stats = listing_stats()
    fill = {f"{k}_{m}": yen(v[m]) for k, v in stats.items() for m in ("p25", "median", "p75")}
    sections = []
    for s in guide["sections"]:
        sec = {"id": s["id"], "title": s["title"], "intro_html": s.get("intro_html", "").format(**fill),
               "outro_html": s.get("outro_html", "").format(**fill), "groups": []}
        for g in s.get("groups", []):
            picked = pick(rows, g)
            if not picked:
                print(f"  (skipping empty group {s['id']}/{g.get('title')})")
                continue
            sec["groups"].append({"title": g.get("title", ""), "intro_html": g.get("intro_html", ""),
                                  "style": g.get("style", "cards"), "rows": picked})
        if s["id"] == "budget":
            sec["intro_html"] = budget_html(guide["budget"], stats)
        sections.append(sec)
    out = {"updated": guide["updated"], "intro_html": guide["intro_html"].format(**fill),
           "timeline": guide["timeline"], "sections": sections, "listing_upfront": stats}
    ids = [i["id"] for p in guide["timeline"] for i in p["items"]]
    assert len(ids) == len(set(ids)), "duplicate timeline ids"
    (geo.SITE_DATA / "moving.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    n = sum(len(g["rows"]) for s in sections for g in s["groups"])
    print(f"moving.json: {len(ids)} checklist items, {len(sections)} sections, {n} rows")


if __name__ == "__main__":
    main()
