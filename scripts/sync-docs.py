#!/usr/bin/env python3
"""Vendor the Flintn GitBook docs into docs/ as plain Markdown.

Usage: scripts/sync-docs.py <path to flintn-documentation checkout> [git ref, default origin/main]

Reads the ref with `git archive`, so the checkout's working tree is never touched.
GitBook blocks become plain Markdown, includes are inlined, and relative links keep
working because the tree layout is unchanged. Writes docs/SOURCE with the commit.
"""
import io
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs")

ATTR = re.compile(r'(\w+)="([^"]*)"')
TAG = re.compile(r"\{%\s*([\w-]+)([^%]*)%\}")
LINK = re.compile(r"\]\(([^)\s]+)\)")
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.S)


def attrs(s):
    return dict(ATTR.findall(s))


def rebase_links(text, src, dst):
    """Rewrite relative links written for file `src` so they work from file `dst`."""
    if src == dst:
        return text

    def fix(m):
        target = m.group(1)
        if re.match(r"^[a-z]+:|^#", target):
            return m.group(0)
        path, _, anchor = target.partition("#")
        absolute = posixpath.normpath(posixpath.join(posixpath.dirname(src), path))
        new = posixpath.relpath(absolute, posixpath.dirname(dst))
        return "](" + new + ("#" + anchor if anchor else "") + ")"

    return LINK.sub(fix, text)


def convert(text, path, files):
    text = FRONTMATTER.sub("", text, count=1)
    out = []
    skip_block = None
    in_hint = False
    for line in text.split("\n"):
        m = TAG.search(line)
        if skip_block:
            if m and m.group(1) == skip_block:
                skip_block = None
            continue
        if not m:
            stripped = line.strip()
            if stripped in ("<details>", "</details>"):
                continue
            s = re.fullmatch(r"<summary>(.*)</summary>", stripped)
            line = f"**{s.group(1)}**" if s else line
            out.append(("> " + line).rstrip() if in_hint else line)
            continue
        name, a = m.group(1), attrs(m.group(2))
        if name == "hint":
            out.append(f"> **{a.get('style', 'info').capitalize()}:**")
            in_hint = True
        elif name == "endhint":
            in_hint = False
        elif name == "include":
            inc = posixpath.normpath(posixpath.join(posixpath.dirname(path), m.group(2).strip().strip('"')))
            body = convert(files[inc], inc, files).strip()
            out.append(rebase_links(body, inc, path))
        elif name == "tab":
            out.append(f"**{a.get('title', '')}**")
        elif name == "code" and "title" in a:
            out.append(f"`{a['title']}`:")
        elif name == "openapi-operation":
            out.append(f"Operation `{a['method'].upper()} {a['path']}`: full schema in the OpenAPI spec.")
            skip_block = "endopenapi-operation"
        elif name == "openapi-webhook":
            out.append(f"Webhook `{a['name']}`: full payload schema in the OpenAPI spec (`webhooks.{a['name']}`).")
            skip_block = "endopenapi-webhook"
        elif name == "openapi-schemas":
            out.append("Component schemas: see `components.schemas` in the OpenAPI spec.")
            skip_block = "endopenapi-schemas"
        # tabs, endtab, endcode, stepper, step and their end tags are dropped
    text = "\n".join(out)
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    repo, ref = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "origin/main")
    sha = subprocess.check_output(["git", "-C", repo, "rev-parse", ref], text=True).strip()
    tar = tarfile.open(fileobj=io.BytesIO(subprocess.check_output(["git", "-C", repo, "archive", sha])))
    files = {}
    for member in tar.getmembers():
        if member.isfile() and (member.name.endswith(".md") or member.name == "api-reference/openapi.yaml"):
            files[member.name] = tar.extractfile(member).read().decode()

    shutil.rmtree(OUT, ignore_errors=True)
    written = 0
    for path, text in sorted(files.items()):
        if path.startswith(".") or "/." in path:
            continue
        dest = os.path.join(OUT, path)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        body = text if path.endswith(".yaml") else convert(text, path, files)
        with open(dest, "w") as f:
            f.write(body)
        written += 1
    with open(os.path.join(OUT, "SOURCE"), "w") as f:
        f.write(f"flintn-documentation {sha}\nRegenerate with: scripts/sync-docs.py <checkout> <ref>\n")
    leftovers = subprocess.run(["grep", "-rlE", r"\{%", OUT], capture_output=True, text=True).stdout
    assert not leftovers, "unconverted GitBook tags in:\n" + leftovers
    print(f"wrote {written} files from {sha[:9]}")


if __name__ == "__main__":
    main()
