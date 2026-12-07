"""MkDocs hook: publish the repository's own Markdown files as the documentation site.

The pages (README.md, CHANGELOG.md, ...) are written to be read on GitHub. Copying them into docs/ would leave
two copies to drift apart, so this hook adds every page listed in mkdocs.yml's `nav` to the site straight from
the repository, at its repository path: links between pages resolve unchanged, and a README.md becomes the index
of its folder. A relative link to a file the site does not serve (source code, pyproject.toml, LICENSE) is
rewritten to the same file on GitHub. A link to a path that does not exist at all is left alone, so
`mkdocs build --strict` still reports it.

Same file in ai-circus and ai-circus-template; the GitHub URL comes from mkdocs.yml's `repo_url`.
"""

from __future__ import annotations

import posixpath
import re
from pathlib import Path
from typing import Any

from mkdocs.structure.files import File, Files

BRANCH = "main"

# Markdown links/images `](target)` and HTML `href="target"` / `src="target"`.
_MD_LINK = re.compile(r"(\]\()(<?)([^)\s>]+)(>?)((?:\s+\"[^\"]*\")?\))")
_HTML_ATTR = re.compile(r"""(\b(?:href|src)=)(["'])([^"']+)(\2)""")
_FENCE = re.compile(r"^(\s*)(```+|~~~+)")
_EXTERNAL = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", re.IGNORECASE)


def _nav_pages(nav: Any) -> list[str]:  # noqa: ANN401 - mkdocs nav is untyped YAML
    """Every Markdown path named in the `nav` config, in order."""
    if isinstance(nav, str):
        return [nav] if nav.endswith(".md") and not _EXTERNAL.match(nav) else []
    if isinstance(nav, dict):
        return [page for value in nav.values() for page in _nav_pages(value)]
    if isinstance(nav, list):
        return [page for item in nav for page in _nav_pages(item)]
    return []


def _repo_root(config: Any) -> Path:  # noqa: ANN401
    return Path(config.config_file_path).parent


def on_files(files: Files, config: Any) -> Files:  # noqa: ANN401
    """Add each nav page that is not under docs_dir from the repository root."""
    root = _repo_root(config)
    for path in _nav_pages(config.nav):
        if files.get_file_from_path(path) is None and (root / path).is_file():
            files.append(File.generated(config, path, abs_src_path=str(root / path)))
    return files


def _github_url(root: Path, repo_url: str, page_dir: str, target: str, files: Files) -> str | None:
    """The GitHub URL for a relative target the site does not serve, or None to leave the link as it is."""
    path, sep, anchor = target.partition("#")
    if not path or _EXTERNAL.match(path):
        return None
    resolved = posixpath.normpath(posixpath.join(page_dir, path))
    if resolved.startswith("../") or resolved == "..":
        return None  # leaves the repository: not ours to fix
    if files.get_file_from_path(resolved) is not None:
        return None  # served by the site: MkDocs resolves (and validates) it
    on_disk = root / resolved
    if not on_disk.exists():
        return None  # really broken: let strict mode report it
    kind = "tree" if on_disk.is_dir() else "blob"
    return f"{repo_url.rstrip('/')}/{kind}/{BRANCH}/{resolved.rstrip('/')}" + (sep + anchor if sep else "")


def on_page_markdown(markdown: str, page: Any, config: Any, files: Files) -> str:  # noqa: ANN401
    """Point links to repository files the site does not serve at GitHub (fenced code is left untouched)."""
    root, repo_url = _repo_root(config), config.repo_url
    page_dir = posixpath.dirname(page.file.src_uri)

    def rewrite(match: re.Match[str], group: int) -> str:
        url = _github_url(root, repo_url, page_dir, match.group(group), files)
        if url is None:
            return match.group(0)
        start, end = match.span(group)
        offset = match.start(0)
        whole = match.group(0)
        return whole[: start - offset] + url + whole[end - offset :]

    out, fence = [], None
    for line in markdown.splitlines(keepends=True):
        opener = _FENCE.match(line)
        if opener:
            marker = opener.group(2)
            if fence is None:
                fence = marker
            elif marker.startswith(fence):
                fence = None
            out.append(line)
            continue
        if fence is None:
            line = _MD_LINK.sub(lambda m: rewrite(m, 3), line)
            line = _HTML_ATTR.sub(lambda m: rewrite(m, 3), line)
        out.append(line)
    return "".join(out)
