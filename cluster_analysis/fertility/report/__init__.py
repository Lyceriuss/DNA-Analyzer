"""The personal fertility report (report.py) and its endometriosis chapter (endometriosis.py).

The light parts live here, so the local server can say whether a profile has a report without loading the typesetting:
where the report writes (reports_dir) and who gets one (refuse). The whole process: report_fertility.md.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PROFILES = os.path.join(ROOT, "data", "output", "cluster_analysis_GRCh38", "profiles")
PDF = "fertility_report.pdf"
CHECK = "fertility_report_check.json"


def reports_dir(pid):
    """What the report writes for a profile: the PDFs and their number checks (git-ignored with data/output)."""
    return os.path.join(PROFILES, pid, "reports")


def refuse(pid):
    """Why a profile gets no fertility report, or None: only women's profiles, never one marked a minor's
    ("minor": true in profiles.json)."""
    from cluster_analysis import profiles
    p = profiles.get(pid)
    if not p:
        return "not in profiles.json"
    if p.get("minor"):
        return "a minor's profile: no fertility report"
    if p.get("sex") != "female":
        return "the fertility report is for women's profiles"
    return None
