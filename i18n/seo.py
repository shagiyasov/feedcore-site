#!/usr/bin/env python3
"""
Проставляет в dist/ техническое SEO и генерирует служебные файлы.

Что делает:
  • canonical на чистый адрес      — убирает дубли /about и /about.html
  • og:url, og:image, og:locale    — превью ссылки в Telegram, WhatsApp и соцсетях
  • twitter:card                   — то же самое для X/Twitter
  • hreflang → абсолютные адреса   — так их требует Google
  • JSON-LD Organization           — карточка завода в поиске (только главные страницы)
  • JSON-LD LocalBusiness          — адрес, телефон, часы работы (страницы контактов)
  • JSON-LD FAQPage                — из блока «Частые вопросы», если он есть на странице
  • JSON-LD BreadcrumbList         — «хлебные крошки» в выдаче (все страницы, кроме главных)
  • JSON-LD Article                — для статей (список ARTICLES)
  • иконка сайта                   — файлами: иконку из data-URI Google в выдачу не берёт
  • robots.txt, sitemap.xml        — с перечнем всех 15 страниц и языковых версий

Запускается из make-dist.sh после clean_urls.py: тот уже привёл ссылки
к чистому виду, здесь мы считаем по тому же правилу адреса для canonical.

Повторный запуск безопасен: ранее вставленные теги сначала удаляются.
"""
import html as htmllib
import json
import os
import posixpath
import re

SITE = "https://feedcore.uz"
OG_IMAGE = "/assets/img/hero-animals.jpg"
OG_IMAGE_W, OG_IMAGE_H = 1717, 916
# Своя картинка превью для страниц, где есть подходящее фото (Telegram, WhatsApp,
# соцсети; у статей — ещё и картинка в разметке Article). Остальные — OG_IMAGE.
# Только горизонтальные JPEG: вертикальные кадры мессенджеры обрезают.
PAGE_IMAGES = {
    "products.html": ("/assets/img/production-line.jpg", 854, 480),
    "services.html": ("/assets/img/services-truck.jpg", 1600, 1200),
    "mbm-guide.html": ("/assets/img/lab-analysis.jpg", 854, 480),
    "poultry-waste.html": ("/assets/img/services-truck.jpg", 1600, 1200),
    "fish-meal.html": ("/assets/img/raw-fish.jpg", 1400, 788),
}

DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist")
PAGES = ["index.html", "about.html", "products.html", "services.html", "contacts.html", "mbm-guide.html"]
LANGS = {"": "ru", "en/": "en", "uz/": "uz"}
OG_LOCALE = {"ru": "ru_RU", "en": "en_US", "uz": "uz_UZ"}

# Данные завода — держать в согласии с таблицей «Данные о заводе» в README
PLANT = {
    "phone": "+998981243344",
    "street": "Mustaqillik ko'chasi, 399-uy, G'alla-quduq mahallasi, Do'stlik QFY",
    "locality": "Ohangaron tumani",
    "region": "Toshkent viloyati",
    "country": "UZ",
    "founded": "1971",
    # часы работы — как на contacts.html: ежедневно 08:00–18:00
    "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    "opens": "08:00",
    "closes": "18:00",
}
# Статьи: файл → (раздел-родитель в крошках, дата публикации, дата обновления)
ARTICLES = {
    "mbm-guide.html": ("products.html", "2026-12-11", "2026-12-11"),
    "poultry-waste.html": ("services.html", "2026-12-18", "2026-12-18"),
    "fish-meal.html": ("products.html", "2026-12-25", "2026-12-25"),
}


def page_image(rel):
    """Картинка превью страницы: (адрес от корня, ширина, высота)."""
    return PAGE_IMAGES.get(os.path.basename(rel), (OG_IMAGE, OG_IMAGE_W, OG_IMAGE_H))

PLANT_DESC = {
    "ru": "Производство куриной мясокостной и рыбной муки, переработка биологических отходов.",
    "en": "Production of chicken meat and bone meal and fish meal, biological waste processing.",
    "uz": "Tovuq go‘sht-suyak uni va baliq uni ishlab chiqarish, biologik chiqindilarni qayta ishlash.",
}

# всё, что вставляем сами — чтобы при повторном прогоне не копилось
INJECTED = re.compile(
    r'\s*<(?:link rel="canonical"[^>]*>'
    r'|meta property="og:(?:url|image|image:width|image:height|locale|site_name)"[^>]*>'
    r'|meta name="twitter:[^"]*"[^>]*>'
    r'|script type="application/ld\+json">.*?</script>)',
    re.S,
)


# Иконка сайта для браузера, поиска и домашнего экрана телефона
ICON_DATA_URI = re.compile(r'<link rel="icon" href="data:[^"]*">')
ICONS = (
    '<link rel="icon" href="/favicon.ico" sizes="48x48">\n'
    '<link rel="icon" href="/assets/icons/favicon.svg" type="image/svg+xml">\n'
    '<link rel="icon" href="/assets/icons/favicon-96.png" type="image/png" sizes="96x96">\n'
    '<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">'
)


def clean_url(rel_path):
    """dist-относительный путь файла → чистый адрес от корня сайта."""
    p = rel_path.replace(os.sep, "/")
    if not p.endswith(".html"):           # уже чистый адрес — отдаём как есть
        return p if p.startswith("/") else "/" + p
    stem = p[: -len(".html")]
    if stem == "index":
        return "/"
    if stem.endswith("/index"):
        return "/" + stem[: -len("index")]
    return "/" + stem


def org_jsonld(lang, url):
    """Карточка организации. Ставим только на главные — так требует schema.org."""
    return (
        '<script type="application/ld+json">'
        '{"@context":"https://schema.org","@type":"Organization",'
        f'"@id":"{SITE}/#org",'
        '"name":"FeedCore",'
        f'"url":"{url}",'
        f'"logo":"{SITE}/assets/img/logo-mark.png",'
        f'"image":"{SITE}{OG_IMAGE}",'
        f'"description":"{PLANT_DESC[lang]}",'
        f'"foundingDate":"{PLANT["founded"]}",'
        f'"telephone":"{PLANT["phone"]}",'
        '"address":{"@type":"PostalAddress",'
        f'"streetAddress":"{PLANT["street"]}",'
        f'"addressLocality":"{PLANT["locality"]}",'
        f'"addressRegion":"{PLANT["region"]}",'
        f'"addressCountry":"{PLANT["country"]}"'
        "}}"
        "</script>"
    )


def ld(data):
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            + "</script>")


def local_business_jsonld(lang, url):
    """Карточка завода с адресом, телефоном и часами — на страницах контактов."""
    return ld({
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": "FeedCore",
        "url": SITE + clean_url(("" if lang == "ru" else lang + "/") + "index.html"),
        "@id": SITE + "/#plant",
        "parentOrganization": {"@id": SITE + "/#org"},
        "image": SITE + OG_IMAGE,
        "logo": SITE + "/assets/img/logo-mark.png",
        "description": PLANT_DESC[lang],
        "telephone": PLANT["phone"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": PLANT["street"],
            "addressLocality": PLANT["locality"],
            "addressRegion": PLANT["region"],
            "addressCountry": PLANT["country"],
        },
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": PLANT["days"],
            "opens": PLANT["opens"],
            "closes": PLANT["closes"],
        }],
    })


def _text(fragment):
    t = re.sub(r"<[^>]+>", " ", fragment)
    return " ".join(htmllib.unescape(t).split())


def faq_jsonld(html):
    """FAQPage из аккордеона data-faq-item — вопросы и ответы берём прямо со страницы,
    поэтому разметка всегда совпадает с видимым текстом на любом языке."""
    items = re.findall(
        r'<div class="faq__item" data-faq-item>\s*<button[^>]*>(.*?)</button>'
        r'\s*<div class="faq__a"[^>]*>(.*?)</div>',
        html, re.S,
    )
    qa = [(_text(q), _text(a)) for q, a in items]
    qa = [(q, a) for q, a in qa if q and a]
    if not qa:
        return None
    return ld({
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in qa
        ],
    })


def nav_labels(html):
    """Подписи пунктов меню на языке страницы: чистый адрес → текст."""
    return {href: _text(label) for href, label in re.findall(
        r'<a class="nav__link[^"]*" href="([^"]+)">(.*?)</a>', html, re.S)}


def _h1(html):
    m = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    return _text(m.group(1)) if m else ""


def breadcrumb_jsonld(html, rel, lang, url):
    """Главная › [раздел] › страница. Названия — из меню самой страницы,
    поэтому совпадают с тем, что видит человек, на любом языке."""
    page = os.path.basename(rel)
    if page == "index.html":
        return None
    prefix = "" if lang == "ru" else lang + "/"
    labels = nav_labels(html)
    home = clean_url(prefix + "index.html")
    chain = [(labels.get(home), SITE + home)]
    if page in ARTICLES:
        parent = clean_url(prefix + ARTICLES[page][0])
        chain.append((labels.get(parent), SITE + parent))
        chain.append((_h1(html), url))
    else:
        chain.append((labels.get(clean_url(rel)) or _h1(html), url))
    if not all(name for name, _ in chain):
        return None
    return ld({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": item}
            for i, (name, item) in enumerate(chain, 1)
        ],
    })


def article_jsonld(html, rel, lang, url):
    page = os.path.basename(rel)
    if page not in ARTICLES:
        return None
    _, published, modified = ARTICLES[page]
    title = re.search(r"<title>(.*?)</title>", html, re.S)
    desc = re.search(r'<meta name="description" content="([^"]*)"', html)
    return ld({
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": _text(title.group(1)) if title else _h1(html),
        "description": htmllib.unescape(desc.group(1)) if desc else "",
        "inLanguage": lang,
        "mainEntityOfPage": url,
        "image": SITE + page_image(rel)[0],
        "datePublished": published,
        "dateModified": modified,
        "author": {"@type": "Organization", "name": "FeedCore", "url": SITE + "/"},
        "publisher": {"@type": "Organization", "@id": SITE + "/#org", "name": "FeedCore",
                      "logo": {"@type": "ImageObject", "url": SITE + "/assets/img/logo-mark.png"}},
    })


def process(path, rel, lang):
    html = open(path, encoding="utf-8").read()
    html = INJECTED.sub("", html)
    html = ICON_DATA_URI.sub(ICONS, html)

    url = SITE + clean_url(rel)

    # hreflang → абсолютные. clean_urls.py отрабатывает раньше и обычно уже
    # привёл их к виду /about, но на случай запуска по сырой сборке
    # поддерживаем и относительный вид вроде ../about.html
    def abs_alt(m):
        href = m.group(2)
        if href.startswith("/"):
            path = href
        else:
            page_dir = posixpath.dirname(rel.replace(os.sep, "/"))
            path = clean_url(posixpath.normpath(posixpath.join(page_dir, href)))
        return f'<link rel="alternate" hreflang="{m.group(1)}" href="{SITE}{path}">'

    html = re.sub(
        r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', abs_alt, html
    )

    img, img_w, img_h = page_image(rel)
    tags = [
        f'<link rel="canonical" href="{url}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:site_name" content="FeedCore">',
        f'<meta property="og:locale" content="{OG_LOCALE[lang]}">',
        f'<meta property="og:image" content="{SITE}{img}">',
        f'<meta property="og:image:width" content="{img_w}">',
        f'<meta property="og:image:height" content="{img_h}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if os.path.basename(rel) == "index.html":
        tags.append(org_jsonld(lang, url))
    if os.path.basename(rel) == "contacts.html":
        tags.append(local_business_jsonld(lang, url))
    for block in (breadcrumb_jsonld(html, rel, lang, url),
                  article_jsonld(html, rel, lang, url),
                  faq_jsonld(html)):
        if block:
            tags.append(block)

    html = html.replace("</head>", "\n".join(tags) + "\n</head>", 1)
    open(path, "w", encoding="utf-8").write(html)
    return url


def main():
    if not os.path.isdir(DIST):
        raise SystemExit("нет папки dist/ — сначала соберите её")

    urls = []
    for prefix, lang in LANGS.items():
        for page in PAGES:
            rel = prefix + page
            path = os.path.join(DIST, rel)
            if os.path.exists(path):
                urls.append((page, lang, process(path, rel, lang)))

    # sitemap со ссылками на языковые версии каждой страницы
    by_page = {}
    for page, lang, url in urls:
        by_page.setdefault(page, {})[lang] = url

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
        ' xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for page in PAGES:
        for lang, url in by_page.get(page, {}).items():
            lines.append("  <url>")
            lines.append(f"    <loc>{url}</loc>")
            for alt_lang, alt_url in by_page[page].items():
                lines.append(
                    f'    <xhtml:link rel="alternate" hreflang="{alt_lang}" href="{alt_url}"/>'
                )
            lines.append(
                f'    <xhtml:link rel="alternate" hreflang="x-default"'
                f' href="{by_page[page]["ru"]}"/>'
            )
            lines.append("  </url>")
    lines.append("</urlset>")
    open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8").write(
        "\n".join(lines) + "\n"
    )

    open(os.path.join(DIST, "robots.txt"), "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\n\n" f"Sitemap: {SITE}/sitemap.xml\n"
    )

    print(f"SEO: теги на {len(urls)} страницах, sitemap.xml ({len(urls)} адресов), robots.txt")


if __name__ == "__main__":
    main()
