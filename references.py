import requests

URL = "https://api.crossref.org/works"
ALLOWED_TYPES = {
    "journal-article",
    "book-chapter",
    "book",
    "proceedings-article",
    "monograph",
    "report",
    "dissertation",
}


def _year_from(item):
    for key in ("published-print", "published-online", "published", "issued", "created"):
        parts = (item.get(key) or {}).get("date-parts") or []
        if parts and parts[0] and parts[0][0]:
            return parts[0][0]
    return None


def _authors_from(item):
    authors = []
    for a in (item.get("author") or item.get("editor") or [])[:8]:
        if a.get("name"):
            authors.append(a["name"].strip())
            continue
        fam = (a.get("family") or "").strip()
        giv = (a.get("given") or "").strip()
        name = ", ".join(x for x in [fam, giv] if x)
        if name:
            authors.append(name)
    return authors


def _normalize_doi(doi):
    if not doi:
        return ""
    doi = doi.strip()
    # Drop broken CrossRef component DOIs like 10.37473//10.1038/...
    if "//" in doi or "/dac/" in doi:
        return ""
    return doi


def fetch_real_references(topic, num_results=12):
    wanted = max(num_results * 3, 15)
    params = {
        "query.bibliographic": topic,
        "rows": wanted,
        "sort": "relevance",
        "select": "DOI,title,author,editor,issued,published,published-print,published-online,created,container-title,type",
    }
    headers = {
        "User-Agent": "AI-Academic-Research-Assistant/1.0 (mailto:research-assistant@example.com)"
    }
    r = requests.get(URL, params=params, headers=headers, timeout=30)
    r.raise_for_status()

    out = []
    for item in r.json().get("message", {}).get("items", []):
        if item.get("type") not in ALLOWED_TYPES:
            continue
        title = ((item.get("title") or [""])[0] or "").strip()
        if not title:
            continue
        year = _year_from(item)
        authors = _authors_from(item)
        doi = _normalize_doi(item.get("DOI") or "")
        journal = ((item.get("container-title") or [""])[0] or "").strip()
        # Prefer records with usable bibliographic metadata
        if not authors and not year and not doi:
            continue
        out.append(
            {
                "title": title,
                "authors": authors,
                "year": year,
                "journal": journal,
                "doi": doi,
            }
        )
        if len(out) >= num_results:
            break
    return out


def to_apa(r):
    authors = "; ".join(r.get("authors") or ["Unknown author"])
    year = r.get("year") or "n.d."
    title = r.get("title") or "Untitled"
    journal = r.get("journal") or ""
    doi = r.get("doi") or ""
    s = f"{authors} ({year}). {title}."
    if journal:
        s += f" {journal}."
    if doi:
        s += f" https://doi.org/{doi}"
    return s
