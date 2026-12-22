"""Validate local Markdown links without requesting external URLs."""

import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN = MarkdownIt().enable("table")


def _parse(text: str) -> tuple[set[str], list[str]]:
    anchors = set()
    headings = set()
    links = []
    tokens = MARKDOWN.parse(text)
    for index, token in enumerate(tokens):
        if token.type == "heading_open":
            title = "".join(
                part.content
                for part in tokens[index + 1].children
                if part.type in {"text", "code_inline"}
            )
            base = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            slug = base
            suffix = 0
            while slug in headings:
                suffix += 1
                slug = f"{base}-{suffix}"
            headings.add(slug)
        for part in token.children or [token]:
            if part.type == "link_open":
                links.append(part.attrs["href"])
            elif part.type == "image":
                links.append(part.attrs["src"])
            elif part.type in {"html_inline", "html_block"}:
                anchors.update(
                    re.findall(
                        r"""<a\s+(?:id|name)=["']([^"']+)["']""", part.content, re.I
                    )
                )
    return anchors | headings, links


def _broken_links(root: Path, files: list[Path]) -> list[str]:
    # Git can still list a document whose deletion has not been staged.
    documents = {p: _parse(p.read_text(encoding="utf-8")) for p in files if p.exists()}
    errors = []
    for source, (_, links) in documents.items():
        for link in links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            path = unquote(url.path)
            target = source if not path else (source.parent / path).resolve()
            if not target.is_relative_to(root) or not target.exists():
                reason = "missing file or outside repository"
            elif url.fragment and target.suffix.lower() == ".md":
                if target in documents and unquote(url.fragment) in documents[target][0]:
                    continue
                reason = "missing anchor"
            else:
                continue
            errors.append(f"{source.relative_to(root)} -> {link} ({reason})")
    return errors


def test_markdown_links():
    """Include tracked and new documents while excluding ignored build artifacts."""
    paths = subprocess.check_output(
        [
            "git", "ls-files", "-z", "--cached", "--others", "--exclude-standard",
            "--", "*.md",
        ],
        cwd=ROOT,
    ).decode().split("\0")
    files = [ROOT / name for name in paths if name and not (ROOT / name).is_symlink()]
    assert files
    errors = _broken_links(ROOT, files)
    assert not errors, "\n".join(errors)


def test_local_link_resolution(tmp_path):
    source = tmp_path / "README.md"
    target = tmp_path / "사용 안내.md"
    target.write_text(
        '# 실행 방법\n# 실행 방법\n<a id="manual"></a>\n', encoding="utf-8"
    )
    source.write_text(
        """# **Quick** `Start`
[local](#quick-start) [remote](https://example.org/ignored)
[duplicate](사용%20안내.md#실행-방법-1) [explicit](사용%20안내.md#manual)
`[code](ignore.md)`
```
[example](ignore.md)
```
[missing](missing.md)
![image](missing.png)
[wrong section](사용%20안내.md#missing)
""",
        encoding="utf-8",
    )
    errors = _broken_links(tmp_path, [source, target, tmp_path / "missing.md"])
    assert len(errors) == 3, errors
    assert "missing.md" in errors[0]
    assert "missing.png" in errors[1]
    assert "#missing (missing anchor)" in errors[2]
