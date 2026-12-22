#!/usr/bin/env python3
"""Build a complete BibTeX entry for a PMID or DOI from PubMed and Crossref.

Metadata is always fetched; nothing is typed from memory. PubMed (E-utilities) supplies
the author list, journal name and ISO abbreviation, PMID and publication types; Crossref
supplies/overrides DOI, volume, issue and full page range (per SKILL.md step 4).

The entry follows the template in skills/citations/SKILL.md, with the key built by its
rules: FirstAuthorLastName + Year, accents and spaces stripped, plus a/b/... on collision.

Usage:
    python fetch_bib.py ID [ID ...] [--bib references.bib] [--print-only]
                        [--email you@example.com] [--delay 0.5] [--allow-retracted]

    ID is a PMID (digits) or a DOI (10.xxxx/...; a doi.org URL is accepted).

Without --print-only the entry is appended to --bib (default: references.bib in the
current folder). An entry whose DOI or PMID is already in the file is not added again;
its existing key is printed so the draft can reuse it.

Exit codes: 0 all ids written or already present, 1 one or more could not be used
(not found, retracted, no metadata), 2 bad arguments.
Standard library only. No API keys.

Contact e-mail (optional): NCBI and Crossref ask heavy users for an address so they can
warn before blocking an IP. Pass --email or set SMART_WRITER_EMAIL. Nothing is sent
when neither is given, and no address is stored in this file.
"""

import argparse
import difflib
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

USER_AGENT = "smart-writer-plugin/0.7.1 (citation metadata fetcher; python-urllib)"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
CROSSREF = "https://api.crossref.org/works/"
RETRACT_TYPES = {"retraction", "withdrawal", "removal", "partial_retraction"}
# Crossref work types that are not journal articles.
TYPE_MAP = {"posted-content": "misc", "book": "book", "book-chapter": "incollection",
            "proceedings-article": "inproceedings", "dissertation": "phdthesis",
            "dataset": "misc", "report": "techreport"}


# -------------------------------------------------------------------------- http
class Net:
    def __init__(self, delay, contact=""):
        self.delay, self._last, self.contact = delay, 0.0, contact
        self.ua = USER_AGENT[:-1] + f"; mailto:{contact})" if contact else USER_AGENT

    def _add_contact(self, url):
        if not self.contact:
            return url
        host = urllib.parse.urlsplit(url).netloc
        if host.endswith("ncbi.nlm.nih.gov"):
            param = "email=" + urllib.parse.quote(self.contact)
        elif host.endswith("api.crossref.org"):
            param = "mailto=" + urllib.parse.quote(self.contact)
        else:
            return url
        return url + ("&" if "?" in url else "?") + param

    def get(self, url, accept):
        """Return (http_status_or_0, body_text_or_None)."""
        url = self._add_contact(url)
        for attempt in range(3):
            wait = self.delay - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            req = urllib.request.Request(url, headers={"User-Agent": self.ua, "Accept": accept})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return r.status, r.read().decode("utf-8", "replace")
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                    time.sleep(2 * (attempt + 1))
                    continue
                return e.code, None
            except (urllib.error.URLError, TimeoutError, OSError):
                if attempt < 2:
                    time.sleep(2 * (attempt + 1))
                    continue
                return 0, None
        return 0, None

    def get_json(self, url):
        code, body = self.get(url, "application/json")
        if code != 200 or not body:
            return code, None
        try:
            return code, json.loads(body)
        except ValueError:
            return code, None


# --------------------------------------------------------------------- normalise
def fold_ascii(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c))


def norm_doi(d):
    d = (d or "").strip()
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", d, flags=re.I)


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s or "")


def clean_field(s):
    """Decode HTML entities, then drop inline tags, in a value fetched from PubMed or Crossref.

    Crossref returns '&amp;' in a journal name ('Nutrition &amp; Metabolism') and sometimes
    '&lt;i&gt;' in a title. Left alone, tex_escape() turns the '&' of '&amp;' into '\\&' and the
    entry prints 'Nutrition \\&amp; Metabolism'. A tag is only '<' followed by a letter, so
    'p < 0.05' is not touched.
    """
    s = html.unescape(s or "")
    return re.sub(r"</?[A-Za-z][^>]*>", "", s)


def tex_escape(s):
    out = []
    for ch in s or "":
        out.append("\\" + ch if ch in "%&#_$" else ch)
    return "".join(out)


def protect_caps(title):
    """Brace words a CSL style must not re-case: STZ, GLP-1, HbA1c, DNA, mRNA.

    Ordinary Title-Case words, hyphenated ones included ('Once-Weekly'), are left alone:
    each hyphen-separated part must itself look like an acronym or internal-capital word.
    """
    def is_acronym(part):
        letters = [c for c in part if c.isalpha()]
        if len(letters) < 2:
            return False
        if part.isupper():                       # STZ, DNA
            return True
        return any(c.isupper() for c in part[1:])  # HbA1c, mRNA

    def repl(m):
        w = m.group(0)
        core = w.strip(".,;:()[]\"'")
        if not core or core.startswith("{"):
            return w
        if any(is_acronym(p) for p in core.split("-")):
            return w.replace(core, "{" + core + "}", 1)
        return w
    return re.sub(r"\S+", repl, title)


def normalize_pages(p):
    p = (p or "").strip().replace("–", "-").replace("—", "-")
    m = re.fullmatch(r"(\d+)\s*-\s*(\d+)", p)
    if m:
        a, b = m.groups()
        if len(b) < len(a):                     # PubMed abbreviates: 1834-44
            b = a[:len(a) - len(b)] + b
        return f"{a}--{b}"
    m = re.fullmatch(r"([\w.]+)\s*-\s*([\w.]+)", p)
    return f"{m.group(1)}--{m.group(2)}" if m else p


def next_key(base, taken):
    """Continue a .. z, aa .. az, ba .. without reusing an existing key."""
    index = 0
    while True:
        index += 1
        n, suffix = index, ""
        while n:
            n, digit = divmod(n - 1, 26)
            suffix = chr(97 + digit) + suffix
        if base + suffix not in taken:
            return base + suffix


def bib_key(family, year):
    base = re.sub(r"[^A-Za-z0-9]", "", fold_ascii(family))
    return (base or "Anon") + (year or "0000")


# -------------------------------------------------------------------- pubmed xml
def _text(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def fetch_pubmed(pmid, net):
    code, body = net.get(
        f"{EUTILS}efetch.fcgi?db=pubmed&retmode=xml&tool=smart-writer-plugin&id={pmid}",
        "application/xml")
    if code != 200 or not body:
        return None, f"PubMed efetch failed for PMID {pmid} (HTTP {code or 'network error'})"
    try:
        root = ET.fromstring(body)
    except ET.ParseError as e:
        return None, f"PubMed returned unparsable XML for PMID {pmid}: {e}"
    art = root.find(".//PubmedArticle")
    if art is None:
        return None, f"PMID {pmid} does not exist in PubMed"
    cit, d = art.find("MedlineCitation"), {}
    if cit is None or _text(cit.find("PMID")) != str(pmid):
        return None, f"PubMed returned a missing or different PMID for {pmid}"
    d["pmid"] = str(pmid)
    a = cit.find("Article")
    if a is None:
        return None, f"PubMed record {pmid} has no Article element"

    title = strip_tags(_text(a.find("ArticleTitle"))).rstrip(".")
    if title.startswith("[") and title.endswith("]"):
        title = title[1:-1].strip()            # PubMed brackets translated titles
    d["title"] = title

    j = a.find("Journal")
    d["journal"] = _text(j.find("Title")) if j is not None else ""
    d["shortjournal"] = _text(j.find("ISOAbbreviation")) if j is not None else ""
    ji = j.find("JournalIssue") if j is not None else None
    if ji is not None:
        d["volume"] = _text(ji.find("Volume"))
        d["number"] = _text(ji.find("Issue"))
        pd = ji.find("PubDate")
        year = _text(pd.find("Year")) if pd is not None else ""
        if not year and pd is not None:
            m = re.search(r"\b(1[89]\d\d|20\d\d)\b", _text(pd.find("MedlineDate")))
            year = m.group(1) if m else ""
        d["year"] = year
    if not d.get("year"):
        m = re.search(r"\b(1[89]\d\d|20\d\d)\b", _text(art.find(".//PubMedPubDate/Year")))
        d["year"] = m.group(1) if m else ""

    pag = a.find("Pagination")
    pages = _text(pag.find("MedlinePgn")) if pag is not None else ""
    if not pages and pag is not None:
        s, e = _text(pag.find("StartPage")), _text(pag.find("EndPage"))
        pages = f"{s}-{e}" if e else s
    d["pages"] = pages
    if not d["pages"]:
        for el in a.findall("ELocationID"):
            if el.get("EIdType") == "pii":
                d["pages"] = _text(el)
                break

    authors, al = [], a.find("AuthorList")
    for au in (al.findall("Author") if al is not None else []):
        coll = _text(au.find("CollectiveName"))
        if coll:
            authors.append(("{" + coll.rstrip(".") + "}", coll))
            continue
        last, fore = _text(au.find("LastName")), _text(au.find("ForeName"))
        suffix = _text(au.find("Suffix"))
        if not last:
            continue
        # 'John P H' -> 'John P. H.' so styles can initialise it
        fore = " ".join(w + "." if len(w) == 1 and w.isalpha() else w for w in fore.split())
        parts = [last] + ([suffix] if suffix else []) + ([fore] if fore else [])
        authors.append((", ".join(parts), last))
    d["authors"] = authors

    doi = ""
    for el in a.findall("ELocationID"):
        if el.get("EIdType") == "doi":
            doi = _text(el)
    for aid in art.findall(".//ArticleIdList/ArticleId"):
        if aid.get("IdType") == "doi" and not doi:
            doi = _text(aid)
    d["doi"] = norm_doi(doi)
    d["pubtypes"] = [_text(p).lower() for p in a.findall(".//PublicationType")]
    return d, None


# --------------------------------------------------------------------- crossref
def fetch_crossref(doi, net):
    code, js = net.get_json(CROSSREF + urllib.parse.quote(doi, safe=""))
    if code == 404:
        return None, f"DOI {doi} is not registered with Crossref"
    if code != 200 or not js:
        return None, f"Crossref lookup failed for {doi} (HTTP {code or 'network error'})"
    m, d = js.get("message", {}), {}
    d["doi"] = norm_doi(m.get("DOI", ""))
    d["title"] = strip_tags((m.get("title") or [""])[0])
    subtitle = strip_tags((m.get("subtitle") or [""])[0])
    if subtitle and d["title"] and subtitle.casefold() not in d["title"].casefold():
        d["title"] = d["title"].rstrip(": ") + ": " + subtitle
    d["journal"] = (m.get("container-title") or [""])[0]
    d["shortjournal"] = (m.get("short-container-title") or [""])[0]
    d["volume"], d["number"] = m.get("volume", ""), m.get("issue", "")
    d["pages"] = m.get("page", "") or m.get("article-number", "")
    for key in ("published-print", "published-online", "issued", "published"):
        try:
            d["year"] = str(m[key]["date-parts"][0][0])
            break
        except (KeyError, IndexError, TypeError):
            continue
    authors = []
    for au in m.get("author", []):
        if au.get("name"):
            authors.append(("{" + au["name"] + "}", au["name"]))
        elif au.get("family"):
            given = au.get("given", "")
            authors.append((f"{au['family']}, {given}".rstrip(", "), au["family"]))
    d["authors"] = authors
    d["type"] = m.get("type", "")
    d["retracted_by"] = [u.get("DOI", "?") for u in m.get("updated-by", [])
                         if (u.get("type", "").lower().replace("-", "_")) in RETRACT_TYPES]
    d["is_notice"] = bool(m.get("update-to"))
    return d, None


def _key_text(s):
    """Lower-case, accent-folded, alphanumeric-only form of a string, for comparison."""
    return re.sub(r"[^a-z0-9]+", " ", fold_ascii(strip_tags(s or "")).lower()).strip()


def find_doi_in_crossref(pm, net):
    """PubMed holds no DOI for some papers that Crossref does. Look this one up by its metadata.

    Without this, a record with no DOI in PubMed never reaches Crossref at all — the lookup is by
    DOI — so the entry can never gain the DOI that Crossref actually has. A verifier run found
    exactly that: PMID 8396143 has no PubMed DOI and 10.1016/s0021-9258(19)36565-2 in Crossref.

    Only an unambiguous match is accepted: the title near-identical, the year within one, and the
    first author's family name present. A guessed DOI is worse than a missing one, so anything
    short of that returns nothing and the entry stays without one.
    """
    title = _key_text(pm.get("title"))
    if len(title) < 20:                        # too short to identify a paper safely
        return None, None
    params = urllib.parse.urlencode({"query.bibliographic": pm.get("title") or "",
                                     "rows": "5", "select": "DOI,title,issued,author"})
    code, js = net.get_json(CROSSREF.rstrip("/") + "?" + params)
    if code != 200 or not js:
        return None, None

    want_year = pm.get("year") or ""
    authors = pm.get("authors") or []
    want_family = _key_text(authors[0][1]) if authors else ""

    for item in ((js.get("message") or {}).get("items") or []):
        cand = _key_text((item.get("title") or [""])[0])
        # autojunk=False for the same reason as in verify_refs.py: the default junks frequent
        # characters past 200 elements and wrecks the score for long titles.
        if not cand or difflib.SequenceMatcher(None, title, cand,
                                               autojunk=False).ratio() < 0.92:
            continue
        try:
            cand_year = str(item["issued"]["date-parts"][0][0])
        except (KeyError, IndexError, TypeError):
            cand_year = ""
        if want_year and cand_year:
            try:
                if abs(int(want_year) - int(cand_year)) > 1:
                    continue
            except ValueError:
                pass
        families = [_key_text(a.get("family", "")) for a in (item.get("author") or [])]
        if want_family and families and want_family not in families:
            continue
        doi = norm_doi(item.get("DOI", ""))
        if doi:
            return doi, ("no DOI in PubMed; matched in Crossref by title, year and first author: "
                         + doi)
    return None, None


# ------------------------------------------------------------------ bib assembly
FIELD_ORDER = ["author", "title", "journal", "shortjournal", "year",
               "volume", "number", "pages", "doi", "pmid"]


def build_entry(key, etype, fields):
    width = max(len(f) for f in fields)
    lines = [f"@{etype}{{{key},"]
    rows = [(f, fields[f]) for f in FIELD_ORDER if fields.get(f)]
    rows += [(f, v) for f, v in fields.items() if f not in FIELD_ORDER and v]
    for i, (name, value) in enumerate(rows):
        comma = "," if i < len(rows) - 1 else ""
        lines.append(f"  {name.ljust(width)} = {{{value}}}{comma}")
    lines.append("}")
    return "\n".join(lines)


def existing_entries(text):
    """[(key, doi, pmid)] from a .bib, for duplicate detection."""
    out = []
    heads = list(re.finditer(r"@\s*(\w+)\s*[{(]\s*([^,\s]+)\s*,", text))
    for i, m in enumerate(heads):
        if m.group(1).lower() in ("comment", "string", "preamble"):
            continue
        body = text[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        doi = re.search(r"\bdoi\s*=\s*[{\"]([^}\"]+)", body, re.I)
        pmid = re.search(r"\bpmid\s*=\s*[{\"]?\s*(\d+)", body, re.I)
        out.append((m.group(2), norm_doi(doi.group(1)) if doi else "",
                    pmid.group(1) if pmid else ""))
    return out


def merge(pm, cr):
    """PubMed is the base; Crossref wins for DOI, volume, issue and page range."""
    f, warnings = {}, []
    base = pm or {}
    other = cr or {}
    f["title"] = base.get("title") or other.get("title", "")
    # Crossref carries the journal's own title case; PubMed's <Title> is sentence-cased.
    f["journal"] = other.get("journal") or base.get("journal", "")
    # shortjournal: PubMed's ISO abbreviation is the NLM-authoritative one.
    f["shortjournal"] = base.get("shortjournal") or other.get("shortjournal", "")
    f["year"] = base.get("year") or other.get("year", "")
    for name in ("volume", "number", "pages"):
        f[name] = other.get(name) or base.get(name, "")
    # Same DOI, different case (Crossref lowercases it): keep the publisher's form.
    pm_doi, cr_doi = base.get("doi", ""), other.get("doi", "")
    if pm_doi and cr_doi and pm_doi.lower() == cr_doi.lower():
        f["doi"] = pm_doi
    else:
        f["doi"] = cr_doi or pm_doi
    f["pmid"] = base.get("pmid", "")
    authors = base.get("authors") or other.get("authors") or []
    f["author"] = " and ".join(clean_field(a) for a, _ in authors)
    family = clean_field(authors[0][1]) if authors else ""

    if pm and cr:
        if pm.get("year") and cr.get("year") and pm["year"] != cr["year"]:
            warnings.append(f"year differs: PubMed {pm['year']}, Crossref {cr['year']} "
                            f"(PubMed's {pm['year']} used)")
        if pm.get("doi") and cr.get("doi") and pm["doi"].lower() != cr["doi"].lower():
            warnings.append(f"DOI differs: PubMed {pm['doi']}, Crossref {cr['doi']}")
        # Count people only: PubMed lists study groups as authors, Crossref usually does not.
        n_pm = sum(1 for a, _ in pm.get("authors", []) if not a.startswith("{"))
        n_cr = sum(1 for a, _ in cr.get("authors", []) if not a.startswith("{"))
        if n_pm != n_cr:
            warnings.append(f"author count differs: PubMed {n_pm}, Crossref {n_cr} "
                            "(PubMed's list used)")
    f["pages"] = normalize_pages(f["pages"])
    f["title"] = protect_caps(tex_escape(clean_field(f["title"])))
    for k in ("journal", "shortjournal"):
        f[k] = tex_escape(clean_field(f[k]))
    return {k: v for k, v in f.items() if v}, family, warnings


def entry_type(pm, cr):
    if cr and cr.get("type") in TYPE_MAP:
        return TYPE_MAP[cr["type"]]
    if pm:
        if any("preprint" in t for t in pm.get("pubtypes", [])):
            return "misc"
        if any("book" in t for t in pm.get("pubtypes", [])):
            return "book"
    return "article"


# -------------------------------------------------------------------------- main
def handle(ident, net, bib_path, print_only, allow_retracted):
    """Returns 'written' | 'present' | 'failed'."""
    ident = ident.strip()
    pmid = ident if re.fullmatch(r"\d{1,9}", ident) else ""
    doi = "" if pmid else norm_doi(ident)
    if not pmid and not re.match(r"^10\.\d{4,9}/\S+$", doi):
        print(f"  FAILED: '{ident}' is neither a PMID (digits) nor a DOI (10.xxxx/...)")
        return "failed"

    pm = cr = None
    notes = []
    if pmid:
        pm, err = fetch_pubmed(pmid, net)
        if err:
            print(f"  FAILED: {err}")
            return "failed"
        doi = pm.get("doi", "")
        if not doi:
            notes.append("PubMed record has no DOI; trying Crossref by title and author")
    else:
        code, js = net.get_json(
            f"{EUTILS}esearch.fcgi?db=pubmed&retmode=json&tool=smart-writer-plugin&term="
            + urllib.parse.quote(f'"{doi}"[DOI]'))
        ids = (js or {}).get("esearchresult", {}).get("idlist", []) if code == 200 else []
        if len(ids) == 1:
            pm, err = fetch_pubmed(ids[0], net)
            if err:
                notes.append(err)
                pm = None
        elif code != 200 or not (js or {}).get("esearchresult"):
            notes.append("PubMed query failed; indexing unknown, using Crossref only")
        elif len(ids) > 1:
            notes.append(f"{len(ids)} PubMed records match this DOI; no PMID added")
        else:
            notes.append("not indexed in PubMed; metadata from Crossref only")
    if not doi and pm:
        found, note = find_doi_in_crossref(pm, net)
        if found:
            doi = found
            notes.append(note)
    if doi:
        cr, err = fetch_crossref(doi, net)
        if err:
            notes.append(err)
            if not pm:
                print(f"  FAILED: {err}")
                return "failed"
    if doi and any(rec and rec.get("doi") and rec["doi"].casefold() != doi.casefold()
                   for rec in (pm, cr)):
        print("  FAILED: returned DOI differs from the requested record; check identifiers")
        return "failed"
    if not pm and not cr:
        print(f"  FAILED: no metadata retrieved for {ident}")
        return "failed"

    retracted = []
    if pm and "retracted publication" in pm.get("pubtypes", []):
        retracted.append("PubMed publication type 'Retracted Publication'")
    if cr and cr.get("retracted_by"):
        retracted.append("Crossref retraction notice " + ", ".join(cr["retracted_by"]))
    if cr and cr.get("is_notice"):
        notes.append("this DOI is itself a correction/retraction notice, not the article")
    if retracted and not allow_retracted:
        print(f"  FAILED: RETRACTED ({'; '.join(retracted)}). "
              "SKILL.md forbids citing retracted papers. Use --allow-retracted only to "
              "cite the retraction itself.")
        return "failed"
    if retracted:
        notes.append("RETRACTED: " + "; ".join(retracted))

    fields, family, warnings = merge(pm, cr)
    notes += warnings
    if not fields.get("title"):
        print(f"  FAILED: no title found for {ident}")
        return "failed"
    if not fields.get("author"):
        print(f"  FAILED: no authors found for {ident}")
        return "failed"
    if not fields.get("year"):
        print(f"  FAILED: no publication year found for {ident}")
        return "failed"

    text = ""
    if not print_only and bib_path.exists():
        text = bib_path.read_text(encoding="utf-8-sig")
    entries = existing_entries(text)
    this_doi, this_pmid = fields.get("doi", "").lower(), fields.get("pmid", "")
    for key, e_doi, e_pmid in entries:
        if ((this_doi and e_doi.lower() == this_doi and this_pmid and e_pmid and this_pmid != e_pmid)
                or (this_pmid and e_pmid == this_pmid and this_doi and e_doi and e_doi.lower() != this_doi)):
            print(f"  FAILED: conflicting DOI/PMID for existing key {key}; review before reuse")
            return "failed"
        if (this_doi and e_doi.lower() == this_doi) or (this_pmid and e_pmid == this_pmid):
            print(f"  ALREADY PRESENT as [@{key}] -- reuse that key; nothing appended.")
            for n in notes:
                print(f"  note: {n}")
            return "present"

    taken = {k for k, _, _ in entries}
    key = base = bib_key(family, fields.get("year", ""))
    if key in taken:
        key = next_key(base, taken)
        notes.append(f"key '{base}' was taken by another paper, so this entry is '{key}'; "
                     f"the older entry keeps its key so existing [@{base}] markers still resolve")
    etype = entry_type(pm, cr)
    entry = build_entry(key, etype, fields)

    print(entry)
    for n in notes:
        print(f"  note: {n}")
    if print_only:
        return "written"
    sep = "" if not text else ("\n" if text.endswith("\n") else "\n\n")
    with bib_path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(sep + entry + "\n")
    print(f"  appended to {bib_path} as [@{key}]")
    return "written"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Fetch BibTeX entries from PubMed and Crossref.")
    ap.add_argument("ids", nargs="+", metavar="ID", help="PMIDs and/or DOIs")
    ap.add_argument("--bib", default="references.bib", help="BibTeX file to append to")
    ap.add_argument("--print-only", action="store_true", help="print, do not append")
    ap.add_argument("--delay", type=float, default=0.5, help="seconds between requests")
    ap.add_argument("--email", default=os.environ.get("SMART_WRITER_EMAIL", ""),
                    help="optional contact address sent to NCBI (&email=) and Crossref (&mailto=). "
                         "Default: $SMART_WRITER_EMAIL, else nothing is sent.")
    ap.add_argument("--allow-retracted", action="store_true",
                    help="append even if the paper is retracted (for citing the retraction)")
    args = ap.parse_args()

    contact = args.email.strip()
    if contact and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", contact):
        print(f"ERROR: --email {contact!r} is not an e-mail address", file=sys.stderr)
        return 2
    bib_path = Path(args.bib)
    if not args.print_only and not bib_path.parent.exists():
        print(f"ERROR: folder does not exist: {bib_path.parent}", file=sys.stderr)
        return 2

    net = Net(args.delay, contact)
    print(f"contact address sent to NCBI/Crossref: {contact or 'none'}")
    tally = {"written": 0, "present": 0, "failed": 0}
    for ident in args.ids:
        print(f"\n--- {ident}")
        tally[handle(ident, net, bib_path, args.print_only, args.allow_retracted)] += 1
    print(f"\n{tally['written']} written, {tally['present']} already present, "
          f"{tally['failed']} failed")
    return 1 if tally["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
