"""Parse the JavaScript the published site serves, as the browser would parse it.

docs/ ships five files the replay page loads with <script src=...> and three inline
blocks across the two pages. Nothing else in the suite parses any of it, so a typo in
the 654-line replay page is found by opening the site, not by the tests. The replay
page is edited often and has no other test.

What is covered, honestly counted. Of the roughly 49,000 lines of JavaScript under
docs/, about 48,000 are two generated data dumps -- data.js is `window.CHAT={...}`
and internal.js is `window.INTERNAL={...}`, archived chat emitted by a script. Only
speed.js, faster.js and live.js, about 1,100 lines, plus the inline blocks, are
hand-written. The generated files are still worth parsing, because a malformed dump
breaks the page just as thoroughly, but this guards far less hand-written code than
the raw line count suggests.

The 864 per-message payloads under docs/replay/text/ are left out: 55 MB emitted from
one template, and checking them takes the suite from 13 s to about 60 s.

How the mode is chosen. A <script> tag without type="module" is a classic script, and
classic scripts reject things a module accepts -- a top-level `export`, for one. The
mode therefore comes from the tag, never from the source text: an earlier version of
this file guessed by looking for the words "import " and "export " in the source, and
both data dumps matched on words quoted inside archived chat messages, so the two
largest files were checked under the wrong, more permissive grammar.

Each check compiles the source and runs none of it, reading it on stdin so nothing is
written to disk: vm.Script for a classic script, `node --input-type=module --check`
for a module.

This is a parse check, not a behaviour check: it catches a page that cannot run at
all, and says nothing about whether it draws the right thing.

Skipped when node is not on PATH, so the suite still runs on a machine without it.
"""

import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
NODE = shutil.which("node")
GENERATED = DOCS / "replay" / "text"  # emitted payloads, see the module docstring

SCRIPT = re.compile(r"<script([^>]*)>(.*?)</script\s*>", re.DOTALL | re.IGNORECASE)
SRC = re.compile(r"""\bsrc\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
MODULE = re.compile(r"""\btype\s*=\s*["']module["']""", re.IGNORECASE)

# Compile without running, and without a temporary file: the source arrives on stdin.
CLASSIC = ['-e', 'new (require("node:vm").Script)(require("node:fs").readFileSync(0,"utf8"))']
AS_MODULE = ["--input-type=module", "--check", "-"]


def parses(source, module):
    """None when source compiles in the given mode, else the parser's complaint."""
    done = subprocess.run(
        [NODE, *(AS_MODULE if module else CLASSIC)],
        input=source, capture_output=True, text=True, timeout=120,
    )
    if done.returncode == 0:
        return None
    return (done.stderr or done.stdout).strip()


def tags():
    """Every <script> in the docs pages, as (page, attributes, body)."""
    for page in sorted(DOCS.rglob("*.html")):
        html = page.read_text(encoding="utf-8")
        for attrs, body in SCRIPT.findall(html):
            yield page, attrs, body


def modes():
    """Which loaded files a tag asks for as modules: resolved path -> bool."""
    out = {}
    for page, attrs, _ in tags():
        found = SRC.search(attrs)
        if found:
            out[(page.parent / found.group(1)).resolve()] = bool(MODULE.search(attrs))
    return out


@unittest.skipIf(NODE is None, "node is not on PATH")
class DocsScriptsParse(unittest.TestCase):
    def test_every_javascript_file_under_docs_parses(self):
        asked = modes()
        files = [p for p in sorted(DOCS.rglob("*.js")) if GENERATED not in p.parents]
        self.assertTrue(files, "expected docs/ to ship JavaScript files")
        for path in files:
            # A file no tag loads is checked as a classic script, the stricter grammar.
            module = asked.get(path.resolve(), False)
            with self.subTest(file=str(path.relative_to(ROOT)), module=module):
                self.assertIsNone(parses(path.read_text(encoding="utf-8"), module))

    def test_every_inline_script_in_the_docs_pages_parses(self):
        seen = 0
        for i, (page, attrs, body) in enumerate(tags()):
            if SRC.search(attrs) or not body.strip():
                continue  # a loaded file is covered by the test above
            seen += 1
            name = str(page.relative_to(ROOT))
            module = bool(MODULE.search(attrs))
            with self.subTest(page=name, block=i, module=module):
                self.assertIsNone(parses(body, module))
        self.assertTrue(seen, "expected at least one inline script in docs/")


if __name__ == "__main__":
    unittest.main()
