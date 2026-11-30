"""Where the 1000 Genomes high-coverage panel lives (bref3/, sites.vcf.gz, pgs_ref/): the one place that decides.

In order: DNA_PANEL_ROOT when it is set; the app's own copy, data/panel/1kGP_high_coverage_GRCh38, which the update
feed's imputation panel installs (cluster_analysis/updates.py, docs/architecture/updates.md); in a git checkout only,
a developer's copy on D:\\DNA-Analyzer-reference (an installed app never looks there, so a test of its own download
can't pass on a developer's machine by accident). Read at call time, so a panel installed while the app runs is found
by the next step.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "1kGP_high_coverage_GRCh38"
INSTALLED = os.path.join(ROOT, "data", "panel", NAME)
DEVELOPER = os.path.join(r"D:\DNA-Analyzer-reference", NAME)


def panel_root():
    env = os.environ.get("DNA_PANEL_ROOT")
    if env:
        return env
    for d in (INSTALLED, DEVELOPER) if os.path.isdir(os.path.join(ROOT, ".git")) else (INSTALLED,):
        if os.path.isdir(os.path.join(d, "bref3")):
            return d
    return INSTALLED
