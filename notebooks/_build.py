#!/usr/bin/env python3
"""Build and execute the companion notebooks from the chapters of the book.

Every chapter ``book/chapters/NN-name.qmd`` becomes ``notebooks/NN-name.ipynb``:
a header (logo, title, Colab link, licence, link to the online chapter), an
installation cell, then the section headings, the paragraph before each code
cell (with book-only markup removed) and the code cells in order, and finally
the exercise of the chapter's "Hands-on notebook" box. The notebooks are
executed and stored with their outputs.

Usage:  python notebooks/_build.py [chapter-number ...]
"""
import re
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
REPO = "ComplexSystemsIntelligence/datareconciliation"
SITE = "https://complexsystemsintelligence.github.io/datareconciliation/book"
LOGO = f"https://raw.githubusercontent.com/{REPO}/main/_shared/logo/pe-cimer-nevjel-fekvo-kek.png"
INSTALL = f'''try:
    import datareconciliation
except ImportError:  # e.g. on Google Colab
    %pip install -q "datareconciliation @ git+https://github.com/{REPO}"
    import datareconciliation
print("datareconciliation", datareconciliation.__version__)'''


def clean(text: str) -> str:
    text = re.sub(r"`\{python\}[^`]*`", "(computed above)", text)
    text = re.sub(r"\s*\[@[^\]]+\]", "", text)
    text = re.sub(r"\[-?@sec-[a-z0-9-]+\]\.? ?", "", text)
    text = re.sub(r"@(sec|fig|tbl|eq)-[a-z0-9-]+", lambda m: {"sec": "the book", "fig": "the figure",
                                                             "tbl": "the table", "eq": "the equation"}[m.group(1)], text)
    text = re.sub(r"@([a-z]+)(\d{4})[a-z0-9]*", lambda m: f"{m.group(1).capitalize()} ({m.group(2)})", text)
    text = re.sub(r"\{#[^}]+\}", "", text)
    return text.strip()


def chapter_to_notebook(qmd: Path) -> nbformat.NotebookNode:
    src = qmd.read_text(encoding="utf-8")
    title = re.search(r"^# (.+?)( \{#.*\})?$", src, re.M).group(1)
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    colab = f"https://colab.research.google.com/github/{REPO}/blob/main/notebooks/{qmd.stem}.ipynb"
    nb.cells.append(nbformat.v4.new_markdown_cell(
        f'<img src="{LOGO}" height="56" alt="University of Pannonia">\n\n'
        f"# {title}\n\n"
        f"Companion notebook of the chapter [{title}]({SITE}/chapters/{qmd.stem}.html) of the open book "
        f"*Data Reconciliation and Soft Sensors* (János Abonyi, University of Pannonia).\n\n"
        f'<a href="{colab}"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open in Colab"></a>\n\n'
        "Text: CC BY-NC-SA 4.0 · Code: MIT licence"))
    nb.cells.append(nbformat.v4.new_code_cell(INSTALL))
    body = src.split("\n", 1)[1]
    pos = 0
    for m in re.finditer(r"```\{python\}\n(.*?)```", body, re.S):
        before = body[pos:m.start()]
        pos = m.end()
        heads = re.findall(r"^(#{2,3} .+)$", before, re.M)
        for h in heads:
            nb.cells.append(nbformat.v4.new_markdown_cell(clean(h)))
        paras = [p for p in re.split(r"\n\s*\n", before) if p.strip() and not p.lstrip().startswith((":::", "#", "!", "|", "$$", "```"))]
        if paras:
            nb.cells.append(nbformat.v4.new_markdown_cell(clean(paras[-1])))
        code = "\n".join(l for l in m.group(1).splitlines() if not l.startswith("#|"))
        if "include: false" in m.group(1):
            code = "# setup used throughout the chapter\n" + code
        nb.cells.append(nbformat.v4.new_code_cell(code.strip()))
    lab = re.search(r"::: \{\.lab\}\n(.*?)\n:::", src, re.S)
    if lab:
        text = re.sub(r"Notebook \[[^\]]+\]\([^)]+\):\s*", "", lab.group(1))
        nb.cells.append(nbformat.v4.new_markdown_cell("## Exercises\n\n" + clean(text)))
    return nb


def main(args):
    chapters = sorted((ROOT / "book" / "chapters").glob("*.qmd"))
    if args:
        chapters = [c for c in chapters if c.name[:2] in args]
    for qmd in chapters:
        nb = chapter_to_notebook(qmd)
        if sum(c.cell_type == "code" for c in nb.cells) <= 1:
            continue
        print("building", qmd.stem, flush=True)
        NotebookClient(nb, timeout=1200, kernel_name="python3",
                       resources={"metadata": {"path": str(ROOT / "notebooks")}}).execute()
        nbformat.write(nb, ROOT / "notebooks" / f"{qmd.stem}.ipynb")


if __name__ == "__main__":
    main(sys.argv[1:])
