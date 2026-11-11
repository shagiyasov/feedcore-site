#!/usr/bin/env python3
"""
Переписывает внутренние ссылки в dist/ на чистые адреса без .html

    about.html        →  /about
    index.html        →  /
    en/index.html     →  /en/
    ../assets/css/…   →  /assets/css/…

Так выложена живая версия на Netlify. Без этого шага адреса откатываются
на /about.html — сайт работает, но ссылки дублируются и выглядят хуже.

Запускается из make-dist.sh после того, как dist/ собрана.
Повторный запуск безопасен: уже абсолютные ссылки не трогаются.
"""
import os
import posixpath
import re
import sys

DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist")

# что не переписываем
SKIP = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//|#|/)", re.I)


def to_clean(href, page_dir):
    """Относительная ссылка → чистый абсолютный адрес от корня сайта."""
    anchor = ""
    if "#" in href:
        href, anchor = href.split("#", 1)
        anchor = "#" + anchor
    if not href:
        return None

    # путь от корня dist/
    abs_path = posixpath.normpath(posixpath.join(page_dir, href))
    if abs_path.startswith(".."):
        return None
    abs_path = abs_path.lstrip("./")

    # трогаем только страницы: пути к assets остаются относительными,
    # иначе dist/ перестанет открываться двойным кликом (file://)
    if not abs_path.endswith(".html"):
        return None

    stem = abs_path[: -len(".html")]
    if stem == "index":
        clean = "/"                      # index.html      → /
    elif stem.endswith("/index"):
        clean = "/" + stem[: -len("index")]   # en/index.html → /en/
    else:
        clean = "/" + stem               # about.html      → /about

    return clean + anchor


def process(path):
    page_dir = posixpath.dirname(os.path.relpath(path, DIST).replace(os.sep, "/"))
    html = open(path, encoding="utf-8").read()
    changed = 0

    def repl(m):
        nonlocal changed
        attr, quote, href = m.group(1), m.group(2), m.group(3)
        if SKIP.match(href):
            return m.group(0)
        clean = to_clean(href, page_dir)
        if clean is None or clean == href:
            return m.group(0)
        changed += 1
        return f"{attr}={quote}{clean}{quote}"

    html = re.sub(r'\b(href|src)=(["\'])([^"\']*)\2', repl, html)
    if changed:
        open(path, "w", encoding="utf-8").write(html)
    return changed


def main():
    if not os.path.isdir(DIST):
        sys.exit("нет папки dist/ — сначала соберите её")
    pages = total = 0
    for root, _, files in os.walk(DIST):
        for fn in files:
            if fn.endswith(".html"):
                n = process(os.path.join(root, fn))
                if n:
                    pages += 1
                    total += n
    print(f"чистые адреса: {total} ссылок на {pages} страницах")


if __name__ == "__main__":
    main()
