#!/usr/bin/env python3
"""Verify every entry of a references.bib against Crossref and PubMed.

For each entry it checks:
  * the DOI resolves (doi.org) and is known to Crossref
  * the PMID exists in PubMed (NCBI E-utilities) and points to the same DOI
  * title (fuzzy), first author, year and journal match the .bib
  * retraction: PubMed "Retracted Publication" type, Crossref retraction /
    withdrawal / expression-of-concern / correction notices

Writes verify-report.md (Key | Status | Reason), one row per entry.

Usage:
    python verify_refs.py REFERENCES.bib [--out verify-report.md] [--delay 0.5] [--email you@example.com]

Exit codes: 0 no FAIL, 1 at least one FAIL, 2 bad arguments / unreadable .bib.
Standard library only. No API keys.

Contact e-mail (optional): NCBI and Crossref ask heavy users for an address so they
can send a warning before blocking an IP. Pass --email, or set SMART_WRITER_EMAIL.
Nothing is sent when neither is given, and no address is stored in this file: the
address goes to NCBI and Crossref in the request, so supply it only if you want that.
"""

import argparse
import threading
from concurrent.futures import ThreadPoolExecutor
import datetime as _dt
import difflib
import json
import hashlib
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "smart-writer-plugin/0.7.1 (citation verification script; python-urllib)"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
CROSSREF = "https://api.crossref.org/works/"
DOI_HANDLE = "https://doi.org/api/handles/"

TITLE_OK, TITLE_WARN = 0.90, 0.75          # SequenceMatcher ratio thresholds
RETRACT_TYPES = {"retraction", "withdrawal", "removal", "partial_retraction"}
CONCERN_TYPES = {"expression_of_concern"}
CORRECTION_TYPES = {"correction", "erratum", "corrigendum", "addendum", "clarification"}
SEVERITY = {"PASS": 0, "WARN": 1, "FAIL": 2}
# An HTML entity left in a field: &amp; &lt; &#38; &#x26;. A clean '\&' (TeX's ampersand) never
# matches, because an entity has no space between the '&' and its ';'.
ENTITY = re.compile(r"&(?:#\d{1,7}|#[xX][0-9A-Fa-f]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});")


# --------------------------------------------------------------------------- bib
def parse_bib(text):
    """Minimal BibTeX parser: returns list of (key, type, {field: value})."""
    entries, i, n = [], 0, len(text)
    while True:
        at = text.find("@", i)
        if at < 0:
            break
        m = re.match(r"@\s*(\w+)\s*([{(])", text[at:])
        if not m:
            i = at + 1
            continue
        etype = m.group(1).lower()
        opener = m.group(2)
        closer = "}" if opener == "{" else ")"
        j = at + m.end()
        # find the end of the entry by delimiter depth
        depth, k = 1, j
        while k < n and depth:
            if text[k] == opener:
                depth += 1
            elif text[k] == closer:
                depth -= 1
            k += 1
        body = text[j:k - 1]
        i = k
        if etype in ("comment", "string", "preamble"):
            continue
        key, _, rest = body.partition(",")
        entries.append((key.strip(), etype, _parse_fields(rest)))
    return entries


def _parse_fields(s):
    fields, i, n = {}, 0, len(s)
    while i < n:
        m = re.compile(r"\s*,?\s*([\w-]+)\s*=\s*").match(s, i)
        if not m:
            break
        name, i = m.group(1).lower(), m.end()
        if i >= n:
            break
        if s[i] == "{":
            depth, j = 0, i
            while j < n:
                if s[j] == "{":
                    depth += 1
                elif s[j] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            value, i = s[i + 1:j], j + 1
        elif s[i] == '"':
            j = s.find('"', i + 1)
            j = n if j < 0 else j
            value, i = s[i + 1:j], j + 1
        else:
            m2 = re.compile(r"[^,\s}]+").match(s, i)
            value, i = (m2.group(0), m2.end()) if m2 else ("", i + 1)
        fields[name] = value.strip()
    return fields


def delatex(s):
    s = re.sub(r"\\[a-zA-Z]+\s*", "", s or "")       # drop commands like \textit
    s = s.replace("\\&", "&").replace("--", "-")
    return re.sub(r"[{}]", "", s).strip()


def pubmed_first(authors):
    """Use the first credited person or group, preserving group suffixes."""
    for item in authors:
        name = (item.get("name") or "").strip()
        if name and item.get("authtype") == "CollectiveName":
            return name
        if name and item.get("authtype") == "Author":
            return re.sub(r"\s+[A-Z]{1,4}$", "", name)
    return ""


def first_author_family(author_field):
    """Family name of the first author ('Last, First' or 'First Last' or {Group})."""
    if not author_field:
        return ""
    group = re.match(r"^\s*\{([^{}]+)\}(?=\s+and\s+|\s*$)", author_field)
    if group:
        return delatex(group[1])
    first = re.split(r"\s+and\s+", author_field.strip(), maxsplit=1)[0].strip()
    if first.startswith("{") and first.endswith("}"):
        return delatex(first)                         # corporate author
    first = delatex(first)
    if "," in first:
        return first.split(",")[0].strip()
    parts = first.split()
    return parts[-1] if parts else ""


# --------------------------------------------------------------------- normalise
def fold(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower()


# Journals differ on Greek letters: PubMed writes 'beta-cell', Crossref 'β-Cell'.
GREEK = {"α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "ε": "epsilon",
         "ζ": "zeta", "η": "eta", "θ": "theta", "ι": "iota", "κ": "kappa",
         "λ": "lambda", "μ": "mu", "µ": "mu", "ν": "nu", "ξ": "xi", "π": "pi",
         "ρ": "rho", "σ": "sigma", "τ": "tau", "υ": "upsilon", "φ": "phi",
         "χ": "chi", "ψ": "psi", "ω": "omega"}


def norm_text(s):
    s = fold(delatex(s)).replace("&", " and ")
    s = re.sub(r"<[^>]+>", " ", s)                   # Crossref titles may contain <i>
    for ch, name in GREEK.items():
        s = s.replace(ch, name)                      # fold() has already lowercased
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def author_matches(author, indexed, corporate):
    left, right = norm_text(author), norm_text(indexed)
    if corporate:
        left, right = left.removeprefix("the "), right.removeprefix("the ")
    return bool(left) and left == right


def norm_journal(s):
    s = norm_text(s)
    return re.sub(r"^the ", "", s)


def norm_doi(d):
    d = (d or "").strip()
    d = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", d, flags=re.I)
    return d.lower()


def ratio(a, b):
    # autojunk=False is essential: with the default, SequenceMatcher treats common
    # characters as junk once a string reaches 200 chars, which wrecks the score for
    # long titles (a matching 224-char pair scored 0.31 instead of 0.99).
    return difflib.SequenceMatcher(None, norm_text(a), norm_text(b), autojunk=False).ratio()


# -------------------------------------------------------------------------- http
class Net:
    def __init__(self, delay, contact=""):
        self.delay, self._last, self.contact = delay, 0.0, contact
        self.ua = USER_AGENT
        self.rate_lock = threading.Lock()
        if contact:
            self.ua = USER_AGENT[:-1] + f"; mailto:{contact})"

    def _add_contact(self, url):
        """NCBI wants &email=, Crossref wants &mailto=. Send neither if not configured."""
        if not self.contact:
            return url
        host = urllib.parse.urlsplit(url).netloc
        if host.endswith("ncbi.nlm.nih.gov"):
            param = "email=" + urllib.parse.quote(self.contact)
        elif host.endswith("api.crossref.org"):
            param = "mailto=" + urllib.parse.quote(self.contact)
        else:
            return url                     # doi.org gets no address
        return url + ("&" if "?" in url else "?") + param

    def get_json(self, url):
        """Return (status, json_or_None). status: int HTTP code, or 0 on network error."""
        url = self._add_contact(url)
        for attempt in range(3):
            with self.rate_lock:
                wait = self.delay - (time.monotonic() - self._last)
                if wait > 0:
                    time.sleep(wait)
                self._last = time.monotonic()
            req = urllib.request.Request(url, headers={"User-Agent": self.ua,
                                                       "Accept": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return r.status, json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                    wait = 2 * (attempt + 1)
                    if e.code == 429:
                        retry = e.headers.get("Retry-After", "")
                        wait = max(wait, int(retry) if retry.isdigit() else 6)
                        if wait > 120:
                            return e.code, None
                        with self.rate_lock:
                            self.delay = max(self.delay, 1.1)
                            self._last = time.monotonic() + wait
                    else:
                        time.sleep(wait)
                    continue
                try:
                    body = json.loads(e.read().decode("utf-8"))
                except Exception:
                    body = None
                return e.code, body
            except (urllib.error.URLError, TimeoutError, OSError, ValueError):
                if attempt < 2:
                    time.sleep(2 * (attempt + 1))
                    continue
                return 0, None
        return 0, None


# ------------------------------------------------------------------------ checks
class Result:
    def __init__(self, key):
        self.key, self.status, self.reasons = key, "PASS", []

    def add(self, level, msg):
        if SEVERITY[level] > SEVERITY[self.status]:
            self.status = level
        if level != "PASS" or msg:
            self.reasons.append(f"{level}: {msg}" if level != "PASS" else msg)


def year_of(parts):
    try:
        return int(parts["date-parts"][0][0])
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def check_entry(key, etype, f, net):
    r = Result(key)
    # Metadata that is right but prints wrongly: an entity such as &amp; copied in unchanged. The
    # url field is skipped, since a query string may legitimately hold '&name;'.
    for fname, fvalue in f.items():
        if fname == "url":
            continue
        for ent in sorted(set(ENTITY.findall(fvalue or ""))):
            r.add("WARN", f"leftover HTML entity '{ent}' in the {fname} field; it will print as "
                          "text. fetch_bib.py now decodes these: remove this entry and fetch its "
                          "DOI again (the key comes out the same)")
    title = f.get("title", "")
    author = first_author_family(f.get("author", ""))
    year = re.sub(r"\D", "", f.get("year", ""))[:4]
    journals = [x for x in (f.get("journal"), f.get("shortjournal"),
                            f.get("journaltitle"), f.get("booktitle")) if x]
    doi = norm_doi(f.get("doi", ""))
    pmid = f.get("pmid", "").strip()
    if pmid and not re.fullmatch(r"[0-9]{1,9}", pmid):
        r.add("FAIL", "invalid PMID field")
        return r
    if doi and not re.fullmatch(r"10\.[0-9]{4,9}/\S+", doi):
        r.add("FAIL", "invalid DOI field")
        return r
    for field, value in [("title", title), ("first author", author), ("year", year)]:
        if not value:
            r.add("WARN", f"missing {field} in .bib")
    if etype == "article" and not journals:
        r.add("WARN", "missing journal in .bib")

    if not doi and not pmid:
        r.add("FAIL", "no DOI and no PMID; cannot verify")
        return r

    found = []        # (source, title, first_author, years[], journals[])

    # ---- DOI / Crossref
    if doi:
        code, js = net.get_json(DOI_HANDLE + urllib.parse.quote(doi, safe="/"))
        if code == 0:
            r.add("WARN", "doi.org unreachable (network); DOI resolution not checked")
        elif not js or js.get("responseCode") != 1:
            r.add("FAIL", f"DOI {doi} does not resolve at doi.org")
        code, js = net.get_json(CROSSREF + urllib.parse.quote(doi, safe=""))
        if code == 200 and js:
            m = js.get("message", {})
            if m.get("DOI") and norm_doi(m["DOI"]) != doi:
                r.add("FAIL", "Crossref returned a different DOI")
            cr_title = (m.get("title") or [""])[0]
            # Crossref may keep a subtitle in its own field, so a correct entry whose title has
            # one scores about 0.5 against the main title alone. Offer both spellings and let
            # the comparison take the better one. PubMed is still compared as before: it spells
            # out the full title, so an entry that carries only the main title is still
            # reported against PubMed.
            cr_sub = (m.get("subtitle") or [""])[0]
            if cr_title and cr_sub and cr_sub.lower() not in cr_title.lower():
                cr_title = (cr_title, f"{cr_title}: {cr_sub}")
            cr_auth = ""
            for a in m.get("author", []):
                if a.get("sequence") == "first" or not cr_auth:
                    cr_auth = a.get("family") or a.get("name") or ""
                    if a.get("sequence") == "first":
                        break
            years = [y for y in (year_of(m.get(k, {})) for k in
                                 ("published-print", "published-online", "issued", "published"))
                     if y]
            found.append(("Crossref", cr_title, cr_auth, years,
                          (m.get("container-title") or []) + (m.get("short-container-title") or [])))
            # Notices attached to this record
            notices = [(u.get("type", ""), u.get("DOI", "")) for u in m.get("updated-by", [])]
            if m.get("update-to"):
                kinds = ", ".join(sorted({u.get("type", "?") for u in m["update-to"]}))
                r.add("FAIL", f"this DOI is itself a notice ({kinds}), not the article")
            # Notices that point at this DOI
            q = CROSSREF.rstrip("/") + "?rows=20&filter=updates:" + urllib.parse.quote(doi, safe="")
            c2, j2 = net.get_json(q)
            if c2 == 200 and j2:
                for it in j2.get("message", {}).get("items", []):
                    for u in it.get("update-to", []):
                        if norm_doi(u.get("DOI")) == doi:
                            notices.append((u.get("type", ""), it.get("DOI", "")))
            elif c2 != 404:
                r.add("WARN", "Crossref notice search failed; retraction check incomplete")
            seen = set()
            for kind, ndoi in notices:
                kind = (kind or "").lower().replace("-", "_").replace(" ", "_")
                if (kind, ndoi) in seen:
                    continue
                seen.add((kind, ndoi))
                if kind in RETRACT_TYPES:
                    r.add("FAIL", f"RETRACTED per Crossref ({kind} notice {ndoi})")
                elif kind in CONCERN_TYPES:
                    r.add("WARN", f"expression of concern on Crossref ({ndoi})")
                elif kind in CORRECTION_TYPES:
                    r.add("WARN", f"{kind} published ({ndoi}); check it does not affect the cited result")
        elif code == 404:
            r.add("FAIL" if not pmid else "WARN",
                  f"DOI {doi} not found on Crossref (may be a DataCite/other DOI, or wrong)")
        else:
            r.add("WARN", f"Crossref lookup failed (HTTP {code or 'network error'})")

    # ---- PMID / PubMed (look it up by DOI if the .bib has none)
    if not pmid and doi:
        code, js = net.get_json(EUTILS + "esearch.fcgi?db=pubmed&retmode=json&tool=smart-writer-plugin&term="
                                + urllib.parse.quote(f'"{doi}"[DOI]'))
        ids = (js or {}).get("esearchresult", {}).get("idlist", []) if code == 200 else []
        if code != 200 or not (js or {}).get("esearchresult"):
            r.add("WARN", "PubMed DOI query failed; indexing status unknown")
        elif len(ids) > 1:
            r.add("WARN", "multiple PubMed records for this DOI; resolve the PMID")
        if len(ids) == 1:
            pmid = ids[0]
            r.add("WARN", f"no PMID in .bib; PubMed has PMID {pmid} for this DOI (add it)")
    if pmid:
        code, js = net.get_json(EUTILS + "esummary.fcgi?db=pubmed&retmode=json&tool=smart-writer-plugin&id="
                                + pmid)
        rec = (js or {}).get("result", {}).get(pmid) if code == 200 else None
        if code != 200:
            r.add("WARN", f"PubMed lookup failed (HTTP {code or 'network error'})")
        elif not rec or "error" in rec:
            r.add("FAIL", f"PMID {pmid} does not exist in PubMed")
        else:
            pm_auth = pubmed_first(rec.get("authors", []))
            years = [int(y) for y in re.findall(r"\b(19\d\d|20\d\d)\b",
                                                 f"{rec.get('pubdate', '')} {rec.get('epubdate', '')}")]
            found.append(("PubMed", rec.get("title", ""), pm_auth, years,
                          [rec.get("fulljournalname", ""), rec.get("source", "")]))
            ptypes = [p.lower() for p in rec.get("pubtype", [])]
            if "retracted publication" in ptypes:
                r.add("FAIL", "RETRACTED per PubMed (publication type 'Retracted Publication')")
            if "retraction of publication" in ptypes:
                r.add("FAIL", "PMID is a retraction notice, not the article")
            pm_doi = ""
            for aid in rec.get("articleids", []):
                if aid.get("idtype") == "doi":
                    pm_doi = norm_doi(aid.get("value"))
            if doi and pm_doi and pm_doi != doi:
                r.add("FAIL", f"DOI/PMID mismatch: PubMed lists DOI {pm_doi} for PMID {pmid}, .bib has {doi}")
            elif doi and not pm_doi:
                r.add("WARN", f"PubMed record {pmid} has no DOI to cross-check")
    elif doi:
        r.add("WARN", "no confirmed PMID; PubMed retraction check unavailable")

    # ---- compare metadata
    if not found:
        if r.status == "PASS":
            r.add("WARN", "no metadata could be retrieved")
        return r
    for index, field in [(1, "title"), (2, "author"), (3, "year"), (4, "journal")]:
        if index == 4 and etype != "article":
            continue
        if not any(any(row[index]) if isinstance(row[index], (list, tuple)) else row[index] for row in found):
            r.add("WARN", f"no indexed {field} available for comparison")
    for src, s_title, s_auth, s_years, s_journals in found:
        spellings = [t for t in (s_title if isinstance(s_title, tuple) else (s_title,)) if t]
        if title and spellings:
            q = max(ratio(title, t) for t in spellings)
            s_title = spellings[-1]                  # the fullest spelling, for the message
            if q < TITLE_WARN:
                r.add("FAIL", f"title mismatch vs {src} ({q:.0%}): \"{delatex(s_title)[:90]}\"")
            elif q < TITLE_OK:
                r.add("WARN", f"title differs from {src} ({q:.0%} similar)")
        if author and s_auth:
            if not author_matches(author, s_auth, f["author"].lstrip().startswith("{")):
                r.add("FAIL", f"first author '{author}' vs {src} '{s_auth}'")
        if year and s_years:
            y = int(year)
            if y not in s_years:
                close = any(abs(y - s) == 1 for s in s_years)
                r.add("WARN" if close else "FAIL",
                      f"year {y} vs {src} {'/'.join(map(str, sorted(set(s_years))))}")
        s_journals = [j for j in s_journals if j]
        if journals and s_journals:
            ok = any(norm_journal(a) == norm_journal(b)
                     or difflib.SequenceMatcher(None, norm_journal(a), norm_journal(b),
                                                autojunk=False).ratio() >= 0.85
                     for a in journals for b in s_journals)
            if not ok:
                r.add("WARN", f"journal '{delatex(journals[0])}' vs {src} '{s_journals[0]}'")
    if r.status == "PASS":
        srcs = " + ".join(s for s, *_ in found)
        r.reasons.append(f"Available identifiers and metadata match ({srcs}); no retraction found in checked records")
    return r


# -------------------------------------------------------------------------- main
def transient(result):
    markers = ("HTTP 429", "HTTP 50", "network error", "doi.org unreachable",
               "Crossref notice search failed", "PubMed DOI query failed")
    return (result.status == "WARN" and bool(result.reasons)
            and all(any(x in reason for x in markers) for reason in result.reasons))


def md_cell(s):
    return s.replace("|", "\\|").replace("\n", " ")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace", line_buffering=True)
        sys.stderr.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description="Verify references.bib against Crossref and PubMed.")
    ap.add_argument("bib", help="BibTeX file to verify")
    ap.add_argument("--workers", type=int, choices=(1, 2, 3), default=1,
                    help="Bounded parallel lookups with a shared request rate limit")
    ap.add_argument("--out", help="report path (default: verify-report.md next to the .bib)")
    ap.add_argument("--delay", type=float, default=0.5,
                    help="seconds between requests (default 0.5; NCBI allows 3/s without a key)")
    ap.add_argument("--email", default=os.environ.get("SMART_WRITER_EMAIL", ""),
                    help="optional contact address sent to NCBI (&email=) and Crossref (&mailto=), "
                         "which ask for one so they can warn you before blocking. "
                         "Default: $SMART_WRITER_EMAIL, else nothing is sent.")
    args = ap.parse_args()
    contact = args.email.strip()
    if contact and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", contact):
        print(f"ERROR: --email {contact!r} is not an e-mail address", file=sys.stderr)
        return 2

    bib = Path(args.bib)
    try:
        raw = bib.read_bytes()
        entries = parse_bib(raw.decode("utf-8-sig"))
    except (OSError, UnicodeDecodeError) as e:
        print(f"ERROR: cannot read {bib}: {e}", file=sys.stderr)
        return 2
    if not entries:
        print(f"ERROR: no BibTeX entries found in {bib}", file=sys.stderr)
        return 2
    out = Path(args.out) if args.out else bib.with_name("verify-report.md")
    if out.resolve() == bib.resolve() or out.with_suffix(".json").resolve() in (out.resolve(), bib.resolve()):
        print("ERROR: .bib, Markdown and JSON report paths must differ", file=sys.stderr)
        return 2

    print(f"contact address sent to NCBI/Crossref: {contact or 'none'}")
    net, results = Net(args.delay, contact), []
    seen_keys = set()
    def check_one(entry):
        return check_entry(*entry, net)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for (key, _, _), res in zip(entries, pool.map(check_one, entries)):
            if key in seen_keys:
                res.add("FAIL", "duplicate BibTeX key")
            seen_keys.add(key)
            print(f"checking {key} ... {res.status}", flush=True)
            results.append(res)

    # Crossref's notice endpoint can be slow and rate-limited. Retry only
    # transient failures, serially. Never replace a correction with a retry.
    for backoff in (12, 30):
        pending = [i for i, r in enumerate(results) if transient(r)]
        if not pending:
            break
        print("Retrying", len(pending), "temporary registry failures", flush=True)
        time.sleep(backoff)
        net.delay = max(net.delay, 1.1)
        for i in pending:
            results[i] = check_one(entries[i])
            print("rechecked", results[i].key, results[i].status, flush=True)
    counts = {s: sum(r.status == s for r in results) for s in SEVERITY}
    lines = [
        "# Reference verification report",
        "",
        f"- Bib file: `{bib}`",
        f"- Checked: {_dt.datetime.now().strftime('%Y-%m-%d %H:%M')} against Crossref, doi.org and PubMed",
        f"- Contact address sent with requests: {contact or 'none'}",
        f"- Result: **{counts['FAIL']} FAIL**, {counts['WARN']} WARN, {counts['PASS']} PASS "
        f"({len(results)} entries)",
        "",
        "| Key | Status | Reason |",
        "|---|---|---|",
    ]
    for r in sorted(results, key=lambda x: -SEVERITY[x.status]):
        reasons = sorted(r.reasons, key=lambda s: 0 if s.startswith("FAIL") else 1)
        lines.append(f"| {md_cell(r.key)} | {r.status} | {md_cell('; '.join(reasons))} |")
    lines += ["", "This report checks that references exist and match their metadata. "
              "It does not check that a reference supports the sentence citing it.",
              "",
              "**What a PASS does not cover.** The author check compares the **first author only**, "
              "so a misspelling or a transposition further down an author list passes here — a "
              "review found exactly that in a real entry. Titles are matched fuzzily, so a small "
              "wording difference also passes. And a field the source itself has wrong is "
              "reproduced faithfully rather than flagged, because every field comes from PubMed or "
              "Crossref and nothing is typed by hand.", ""]
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n{counts['FAIL']} FAIL, {counts['WARN']} WARN, {counts['PASS']} PASS -> {out}")
    summary = {"bib_sha256": hashlib.sha256(raw).hexdigest(),
               "results": [[r.key, r.status] for r in results]}
    out.with_suffix(".json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
