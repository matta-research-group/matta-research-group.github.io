#!/usr/bin/env python3
"""Refresh _data/publications.json from ORCID, with details from Crossref.

Run by .github/workflows/publications.yml every Monday. Standard library only.

- Every work on the ORCID record that has a DOI is looked up on Crossref.
- Entries already in the file are updated; entries that are not on ORCID
  (for example ones added by hand) are kept.
- A preprint whose paper is out is folded into the paper, as its "pre" link.
- If ORCID or Crossref fail, the file is left untouched.

Usage: python scripts/update_publications.py [--check]
  --check  print what would change, but do not write the file.
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ORCID = "0000-0002-9852-3154"
OUT = Path(__file__).resolve().parent.parent / "_data" / "publications.json"
UA = "mattaresearch.com-publications-updater/1.0 (+https://mattaresearch.com)"
PREPRINT_SERVERS = {"10.26434": "ChemRxiv", "10.48550": "arXiv", "10.1101": "bioRxiv",
                    "10.20944": "Preprints", "10.21203": "Research Square", "10.2139": "SSRN"}


def base(doi):
    """DOI without a trailing version: '10.26434/chemrxiv.10001947/v3' -> '10.26434/chemrxiv.10001947'"""
    return re.sub(r"[./]v\d+$", "", doi.strip().lower())


def version(doi):
    m = re.search(r"[./]v(\d+)$", doi.strip().lower())
    return int(m.group(1)) if m else 0


def get_json(url, accept="application/json"):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            err = e
        except Exception as e:  # network hiccup: retry
            err = e
        time.sleep(2 ** attempt)
    raise RuntimeError(f"failed to fetch {url}: {err}")


def orcid_dois():
    data = get_json(f"https://pub.orcid.org/v3.0/{ORCID}/works")
    dois = []
    for group in data.get("group", []):
        for ext in (group.get("external-ids") or {}).get("external-id", []):
            if ext.get("external-id-type") == "doi":
                d = ext["external-id-value"].strip()
                d = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", d, flags=re.I)
                if d.lower() not in {x.lower() for x in dois}:
                    dois.append(d)
    return dois


def clean_title(t):
    t = re.sub(r"\s+", " ", t).strip()
    # keep only <i>, <sub>, <sup>; drop every other tag
    t = re.sub(r"<(?!/?(i|sub|sup)>)[^>]*>", "", t)
    parts = re.split(r"(</?(?:i|sub|sup)>)", html.unescape(t))
    return "".join(p if re.fullmatch(r"</?(i|sub|sup)>", p) else html.escape(p, quote=False) for p in parts)


def initials(given):
    """'Hannah N.' -> 'H.N.', 'Jean-Pierre' -> 'J.-P.'"""
    out = []
    for word in given.replace(".", " ").split():
        out.append("-".join(part[0].upper() + "." for part in word.split("-") if part))
    return "".join(out)


def author_name(a):
    fam = a.get("family") or a.get("name") or ""
    giv = a.get("given") or ""
    return f"{initials(giv)} {fam}".strip() if giv else fam


def date_of(m):
    for k in ("published-print", "published-online", "published", "issued", "posted"):
        parts = (m.get(k) or {}).get("date-parts") or [[]]
        if parts[0] and parts[0][0]:
            p = parts[0] + [1, 1]
            return f"{p[0]:04d}-{p[1]:02d}-{p[2]:02d}"
    return ""


def from_crossref(doi):
    data = get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
    if not data:
        return None
    m = data["message"]
    pre = m.get("type") == "posted-content"
    prefix = doi.split("/")[0]
    if pre:
        journal = PREPRINT_SERVERS.get(prefix) or ((m.get("institution") or [{}])[0].get("name")) or m.get("publisher", "Preprint")
    else:
        journal = (m.get("container-title") or [""])[0] or m.get("publisher", "")
    date = date_of(m)
    e = {
        "title": clean_title((m.get("title") or [""])[0]),
        "journal": html.unescape(journal),
        "year": date[:4],
        "date": date,
        "doi": m.get("DOI", doi),
        "authors": [author_name(a) for a in m.get("author", [])],
        "vol": m.get("volume", ""),
        "iss": m.get("issue", ""),
        "pages": (m.get("page") or m.get("article-number") or "").replace("-", "–"),
    }
    if pre:
        e["type"] = "pre"
    rel = m.get("relation") or {}
    e["_is_preprint_of"] = [r["id"] for r in rel.get("is-preprint-of", []) if r.get("id-type") == "doi"]
    e["_has_preprint"] = [r["id"] for r in rel.get("has-preprint", []) if r.get("id-type") == "doi"]
    return e


def main():
    check = "--check" in sys.argv
    old = json.loads(OUT.read_text())
    by_doi = {p["doi"].lower(): dict(p) for p in old if p.get("doi")}
    manual = [p for p in old if not p.get("doi")]

    dois = orcid_dois()
    if len(dois) < 0.5 * len(by_doi):
        sys.exit(f"ORCID returned only {len(dois)} DOIs (file has {len(by_doi)}); not updating.")

    for d in dois:
        e = from_crossref(d)
        if not e or not e["title"]:
            print(f"skip {d}: not on Crossref", file=sys.stderr)
            continue
        cur = by_doi.get(d.lower(), {})
        for k in ("key", "pre"):  # keep hand-set fields
            if k in cur and k not in e:
                e[k] = cur[k]
        if cur.get("authors") and not e["authors"]:
            e["authors"] = cur["authors"]
        by_doi[d.lower()] = e

    # fold preprints into their published papers
    for p in list(by_doi.values()):
        links = [(p["doi"], t) for t in p.pop("_is_preprint_of", []) if p.get("type") == "pre"]
        links += [(s, p["doi"]) for s in p.pop("_has_preprint", []) if p.get("type") != "pre"]
        for pre_doi, pub_doi in links:
            pub = by_doi.get(pub_doi.lower())
            if pub and pub.get("type") != "pre":
                pub.setdefault("pre", pre_doi)
                if by_doi.get(pre_doi.lower(), {}).get("type") == "pre":
                    by_doi.pop(pre_doi.lower(), None)
    # drop preprints already linked from a paper, and older versions of the same preprint
    linked = {base(p["pre"]) for p in by_doi.values() if p.get("pre")}
    newest = {}
    for k, p in list(by_doi.items()):
        if p.get("type") != "pre":
            continue
        if base(k) in linked or base(p["doi"]) in linked:
            by_doi.pop(k)
            continue
        b = base(p["doi"])
        if b in newest:
            other = newest[b]
            keep, drop = (k, other) if version(p["doi"]) >= version(by_doi[other]["doi"]) else (other, k)
            by_doi.pop(drop)
            newest[b] = keep
        else:
            newest[b] = k

    order = {p["doi"].lower(): i for i, p in enumerate(old) if p.get("doi")}
    new = sorted(by_doi.values(),
                 key=lambda p: (-int(p.get("year") or 0), -int((p.get("date") or "0000-00-00").replace("-", "")) if p.get("date") else 0,
                                order.get(p["doi"].lower(), -1)))
    new += manual
    for p in new:
        for k in [k for k in p if k.startswith("_")]:
            del p[k]

    before = {p.get("doi", "").lower() for p in old}
    after = {p.get("doi", "").lower() for p in new}
    print(f"{len(new)} publications ({len(after - before)} new, {len(before - after)} merged into papers)")
    for p in new:
        if p.get("doi", "").lower() not in before:
            print("  +", p["year"], p["doi"], p.get("type", "article"), "|", p["journal"], "|", p["title"][:90])
    text = json.dumps(new, ensure_ascii=False, indent=1) + "\n"
    if not (after - before or before - after):
        # Only real additions or preprint merges count. Metadata churn from
        # Crossref on existing entries is not worth a pull request.
        print("no new publications: file not written")
        return
    if check:
        print("check only: file not written")
    elif text != OUT.read_text():
        OUT.write_text(text)
        print("updated", OUT)
    else:
        print("no changes")


if __name__ == "__main__":
    main()
