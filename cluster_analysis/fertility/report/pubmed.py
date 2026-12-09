"""PubMed records (title, first author, year, journal, publication types, abstract) by PMID, through the app's lookup
cache (cluster_analysis/sources.py), so the knowledge bundle carries them and the report builds offline.

NCBI's limit without an API key is 3 requests a second: a miss waits 0.4 s and backs off on 429/5xx. Only public
identifiers (PMIDs) are sent.
"""
import time
import xml.etree.ElementTree as ET

import requests

from cluster_analysis import sources

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
NAMESPACE = "pubmed_record"


def parse(xml):
    """efetch XML -> {pmid: record}."""
    out = {}
    for a in ET.fromstring(xml).iter("PubmedArticle"):
        pmid = a.findtext(".//PMID")
        art = a.find(".//Article")
        abstract = " ".join(("%s: " % t.get("Label") if t.get("Label") else "") + "".join(t.itertext())
                            for t in art.findall(".//AbstractText"))
        authors = [x.findtext("LastName") for x in art.findall(".//Author") if x.findtext("LastName")]
        out[pmid] = {"pmid": pmid, "title": "".join(art.find("ArticleTitle").itertext()),
                     "journal": a.findtext(".//Journal/ISOAbbreviation") or a.findtext(".//Journal/Title"),
                     "year": a.findtext(".//JournalIssue/PubDate/Year")
                     or (a.findtext(".//JournalIssue/PubDate/MedlineDate") or "")[:4],
                     "first_author": authors[0] if authors else "",
                     "types": [t.text for t in a.findall(".//PublicationType")], "abstract": abstract}
    return out


def _fetch(pmid):
    for wait in (1, 3, 10, 30):
        time.sleep(0.4)
        r = requests.get(EUTILS, params={"db": "pubmed", "id": pmid, "retmode": "xml", "tool": "dna-analyzer"},
                         timeout=60)
        if r.status_code in (429, 500, 502, 503):
            time.sleep(wait)
            continue
        r.raise_for_status()
        rec = parse(r.content).get(pmid)
        if rec is None:
            raise LookupError(f"PubMed has no record {pmid}")
        return rec
    raise RuntimeError(f"PubMed did not answer for {pmid}")


def record(pmid):
    """The PubMed record of a PMID, from the cache or fetched once."""
    pmid = str(pmid)
    return sources._cached(NAMESPACE, pmid, lambda: _fetch(pmid))


def seed(rec):
    """Store a record fetched earlier by the same efetch call (the research notes' saved records)."""
    return sources._cached(NAMESPACE, str(rec["pmid"]), lambda: rec)
