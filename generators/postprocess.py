"""Clean-up of LLM section text: remove repeated headings, keep outline levels sane.

Used by render_prose.py on each section, and runnable on an existing corpus:
    python generators/postprocess.py            # fix all corpus/**/*.md|txt|eml in place
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Look-alike Unicode that some models (e.g. gpt-oss) emit; they break exact-match search and validation.
UNICODE_MAP = str.maketrans({
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2212": "-",   # hyphens, en dash, minus
    "\u00a0": " ", "\u202f": " ", "\u2009": " ", "\u2007": " ", "\u200a": " ",   # no-break / thin spaces
    "\u200b": "", "\ufeff": "",                                                  # zero-width
    **{chr(0x2080 + i): str(i) for i in range(10)},                              # subscript digits: CO\u2082 -> CO2
})


def normalize_text(text):
    return text.translate(UNICODE_MAP)


HEADING_LINE = re.compile(r"^\s{0,3}(#{1,6}\s+.*|\*\*[^*]+\*\*:?\s*|__[^_]+__:?\s*)$")


def norm(s):
    """'### 1. Results:' / '**Results**' / 'RESULTS' -> 'results'."""
    s = re.sub(r"[#*_`]", "", s).strip().rstrip(":").strip()
    s = re.sub(r"^\d+[.)]\s*", "", s)          # drop numbering like '1. '
    return re.sub(r"\s+", " ", s).lower()


def strip_leading_dupes(text, names):
    """Remove heading-like lines at the start that repeat any of `names`."""
    targets = {norm(n) for n in names if n}
    lines = text.strip().splitlines()
    while lines and (not lines[0].strip() or
                     (HEADING_LINE.match(lines[0]) or lines[0].strip().isupper()) and norm(lines[0]) in targets):
        lines.pop(0)
    return "\n".join(lines).strip()


def demote_headings(text, min_level=3):
    """Inside a section, '#' and '##' would break the document outline -> make them '###'."""
    return re.sub(r"^(\s{0,3})#{1,%d}\s+" % (min_level - 1), r"\1" + "#" * min_level + " ", text, flags=re.M)


def clean_section(text, heading, title, fmt):
    text = strip_leading_dupes(normalize_text(text), [heading, title])
    return demote_headings(text) if fmt != "eml" else text


def known_headings():
    """All section headings defined in doc types and jobs."""
    import yaml
    hs = set()
    for f in (ROOT / "prompts/doc_types").glob("*.yaml"):
        hs |= {norm(x["heading"]) for x in (yaml.safe_load(f.read_text(encoding="utf-8")).get("sections") or [])}
    for j in yaml.safe_load((ROOT / "jobs/prose_jobs.yaml").read_text(encoding="utf-8")):
        hs |= {norm(x["heading"]) for x in j.get("sections") or []}
    return hs


def fix_file(path, headings=None):
    """Fix an already generated file: restore '## ' on our section headings,
    drop lines repeating the heading/title just above them, demote stray '# ' inside the body."""
    headings = headings if headings is not None else known_headings()
    lines = normalize_text(path.read_text(encoding="utf-8")).splitlines()
    title = norm(lines[0]) if lines else ""
    out, last, removed = [], None, 0
    for i, line in enumerate(lines):
        if i == 0:
            out.append(line); continue
        if path.suffix == ".md" and HEADING_LINE.match(line) and line.lstrip().startswith("#") and norm(line) in headings and norm(line) != last:
            line = "## " + re.sub(r"^\s*#+\s+", "", line)          # (re)assert our level-2 heading
            out.append(line); last = norm(line); continue
        if path.suffix == ".txt" and line.strip().isupper() and norm(line) in headings and norm(line) != last:
            out.append(line); last = norm(line); continue
        if last is not None:
            if not line.strip():
                out.append(line); continue
            if (HEADING_LINE.match(line) or line.strip().isupper()) and norm(line) in (last, title):
                removed += 1
                while out and not out[-1].strip():
                    out.pop()
                out.append("")
                continue
            last = None
        if path.suffix == ".md" and re.match(r"^\s{0,3}#\s", line):
            line = re.sub(r"^\s{0,3}#\s+", "### ", line)
        out.append(line)
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return removed


if __name__ == "__main__":
    files = [Path(p) for p in sys.argv[1:]] or [p for p in (ROOT / "corpus").rglob("*") if p.suffix in (".md", ".txt", ".eml")]
    hs = known_headings()
    for p in files:
        print(f"{fix_file(p, hs):3d} repeated headings removed  {p.relative_to(ROOT)}")
