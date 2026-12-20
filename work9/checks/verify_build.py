"""Check the local paper archive. No mathematical experiments or network."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import re
import subprocess
import tempfile
import zipfile

import fitz  # PyMuPDF

ROOT = Path(__file__).resolve().parent.parent
FILES = {"paper.tex", "references.bib", "paper.bbl", "lipics-v2021.cls",
         "plainurl.bst", "cc-by.pdf", "orcid.pdf", "lipics-logo-bw.pdf",
         "LIPIcs-LICENSE.md"}
TEX = ["pdflatex", "-no-shell-escape", "-interaction=nonstopmode",
       "-halt-on-error", "paper.tex"]


def run(where, args):
    result = subprocess.run(args, cwd=where, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True,
                            encoding="utf-8", errors="replace")
    print(">", " ".join(args), "exit", result.returncode)
    if result.returncode:
        print(result.stdout[-2000:])
        result.check_returncode()
    print(result.stdout.splitlines()[0])
    return result.stdout


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def text_pages(p):
    with fitz.open(p) as doc:
        texts = [pg.get_text() for pg in doc]
        assert all(abs(pg.rect.width - 595.28) < 1 and
                   abs(pg.rect.height - 841.89) < 1 for pg in doc)
        assert all(0 <= link["page"] < len(doc) for pg in doc
                   for link in pg.get_links() if link["kind"] == fitz.LINK_GOTO)
        assert not any("??" in s or "\ufffd" in s for s in texts)
        fonts = {font[0] for pg in doc for font in pg.get_fonts()}
        assert all(doc.extract_font(x)[-1] for x in fonts)
        print(p.name, len(texts), "A4 pages,", len(fonts), "fonts, all embedded")
        return texts


def verify(tmp):
    print("Build QA, not a verification of mathematical correctness")
    print(datetime.now(timezone.utc).isoformat())
    for name in ("source.zip", "paper.tex", "references.bib", "lipics-v2021.cls",
                 "paper.pdf"):
        print("SHA256", name, digest(ROOT / name))
    with zipfile.ZipFile(ROOT / "source.zip") as z:
        assert len(z.namelist()) == len(FILES) and set(z.namelist()) == FILES
        for name in sorted(FILES):
            assert z.read(name) == (ROOT / name).read_bytes()
            (tmp / name).write_bytes(z.read(name))
    print("Archive exactly matches local files", ", ".join(sorted(FILES)))
    tex = (tmp / "paper.tex").read_text("utf8")
    title = re.search(r"\\title\{(.*?)\}", tex)[1]
    summary = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)[1].strip()
    assert title + "\n\n" + summary == (ROOT / "abstract.txt").read_text("utf8").strip()
    print("Title and short abstract match. Words, by whitespace", len(summary.split()))
    assert tex.index(r"\section*{Use of Generative AI}") < tex.index(r"\bibliography{")
    run(tmp, TEX)
    with fitz.open(tmp / "paper.pdf") as doc:
        first_pages = len(doc)
    # Force regeneration from the .bib after also exercising the supplied .bbl.
    (tmp / "paper.bbl").unlink()
    out = run(tmp, ["bibtex", "paper"])
    assert "Warning--" not in out
    for _ in range(2):
        run(tmp, TEX)
    log = (tmp / "paper.log").read_text("utf8", errors="replace")
    problems = re.findall(r"^.*(?:[Ww]arning:|Overfull|undefined references|Missing character|^!).*$", log, re.M)
    for warning in problems:
        print(warning)
        assert warning == "Package epstopdf Warning: Shell escape feature is not enabled.", problems
    print("Final LaTeX pass. No unexpected warnings, missing characters or overfull boxes.")
    for line in log.splitlines():
        if "Underfull" in line:
            print(line)
    assert (tmp / "paper.bbl").read_text("utf8") == (ROOT / "paper.bbl").read_text("utf8")
    keys = set(re.findall(r"\\bibitem\{([^}]+)\}", (tmp / "paper.bbl").read_text("utf8")))
    data = set(re.findall(r"@\w+\{([^,]+),", (tmp / "references.bib").read_text("utf8")))
    cites = {k for grp in re.findall(r"\\cite(?:\[[^]]+\])?\{([^}]+)\}", tex)
             for k in grp.split(",")}
    assert keys == cites == data
    print("Citations, BibTeX records and regenerated bibliography match", len(keys))
    compiled = text_pages(tmp / "paper.pdf")
    assert text_pages(ROOT / "paper.pdf") == compiled
    print("Delivered PDF and clean rebuild have identical page text.")
    print("First-pass pages with supplied BBL", first_pages, "(rerun required for references)")
    ai = next(i for i,t in enumerate(compiled, 1) if "Use of Generative AI" in t)
    refs = next(i for i,t in enumerate(compiled, 1) if "References" in t.splitlines())
    assert ai <= refs and ai <= 22 and r"\appendix" not in tex
    print("Last main-text page (AI disclosure)", ai, "References begin", refs)
    print("PASS")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    (ROOT / "tmp").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as folder:
        verify(Path(folder))
