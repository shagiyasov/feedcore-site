# -*- coding: utf-8 -*-
"""Генератор языковых версий сайта FeedCore.
Русская версия в корне — источник. Из неё собираются en/ и uz/."""
import os, re, json, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from heads import HEADS

DICT = {
  'en': json.load(open(os.path.join(HERE,'en.json'), encoding='utf-8')),
  'uz': json.load(open(os.path.join(HERE,'uz.json'), encoding='utf-8')),
}
HEAD_MAP = {'en': {r: e for r, e, u in HEADS}, 'uz': {r: u for r, e, u in HEADS}}

PAGES = ['index.html','about.html','products.html','services.html','contacts.html','mbm-guide.html','poultry-waste.html','fish-meal.html','meat-plant-waste.html']
LANGS = [('ru','RU','Русский'), ('en','EN','English'), ('uz','UZ','O‘zbekcha')]

# ---- Блоки, которые переводятся целиком (порядок слов не совпадает) ----
BLOCKS = {
 'en': {
   'до <span data-count="100">100</span><sup>т</sup>': 'up to <span data-count="100">100</span><sup>t</sup>',
   '<sup>т</sup>': '<sup>t</sup>',
 },
 'uz': {
   'до <span data-count="100">100</span><sup>т</sup>': '<span data-count="100">100</span><sup>t</sup> gacha',
   '<sup>т</sup>': '<sup>t</sup>',
 },
}

def lang_switch(lang, page, depth):
    up = '../' * depth
    out = ['<div class="lang" role="group" aria-label="Language">']
    for code, label, title in LANGS:
        if code == 'ru':
            href = up + page
        else:
            href = up + code + '/' + page
        if code == lang:
            href = page
        cls = 'lang__opt is-active' if code == lang else 'lang__opt'
        aria = ' aria-current="true"' if code == lang else ''
        out.append(f'<a class="{cls}" href="{href}" hreflang="{code}" lang="{code}" title="{title}"{aria}>{label}</a>')
    out.append('</div>')
    return ''.join(out)

def alternates(page, depth):
    up = '../' * depth
    L = []
    for code, _, _ in LANGS:
        href = (up + page) if code == 'ru' else (up + code + '/' + page)
        L.append(f'<link rel="alternate" hreflang="{code}" href="{href}">')
    L.append(f'<link rel="alternate" hreflang="x-default" href="{up + page}">')
    return '\n'.join(L)

def translate(html, lang):
    if lang != 'ru':
        for ru, tr in HEAD_MAP[lang].items():
            html = html.replace(ru, tr)
        for ru, tr in sorted(BLOCKS[lang].items(), key=lambda kv: -len(kv[0])):
            html = html.replace(ru, tr)
        d = DICT[lang]
        # текстовые узлы: между > и <
        def rep_text(m):
            body = m.group(2)
            key = ' '.join(body.split())
            if key not in d:
                return m.group(0)
            lead = body[:len(body) - len(body.lstrip())]
            trail = body[len(body.rstrip()):]
            tr = d[key]
            if not tr:                      # перевод пустой — схлопываем и пробелы
                return '>' + ('' if not (lead and trail) else ' ') + '<'
            lead = ' ' if lead else ''      # переносы строк не нужны, хватит пробела
            trail = ' ' if trail else ''
            return '>' + lead + tr + trail + '<'
        html = re.sub(r'(>)([^<>]+)(<)', rep_text, html)
        # атрибуты
        def rep_attr(m):
            name, val = m.group(1), m.group(2)
            key = ' '.join(val.split())
            return f'{name}="{d[key]}"' if key in d else m.group(0)
        html = re.sub(r'\b(alt|title|placeholder|aria-label|content)="([^"]*)"', rep_attr, html)
        html = re.sub(r'<title>(.*?)</title>',
                      lambda m: '<title>' + d.get(' '.join(m.group(1).split()), m.group(1)) + '</title>',
                      html, flags=re.S)
        html = re.sub(r'<option>([^<]*)</option>',
                      lambda m: '<option>' + d.get(' '.join(m.group(1).split()), m.group(1)) + '</option>', html)
    return html

def strip_injected(html):
    """Убирает переключатель и hreflang из предыдущей сборки — иначе они копятся."""
    html = re.sub(r'\s*<div class="mobile-menu__lang"><div class="lang".*?</div></div>', '', html, flags=re.S)
    html = re.sub(r'\s*<div class="lang" role="group".*?</div>', '', html, flags=re.S)
    html = re.sub(r'\s*<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', html)
    return html

def build(lang, depth):
    outdir = ROOT if lang == 'ru' else os.path.join(ROOT, lang)
    if lang != 'ru':
        os.makedirs(outdir, exist_ok=True)
    for page in PAGES:
        html = strip_injected(open(os.path.join(ROOT, page), encoding='utf-8').read())
        html = translate(html, lang)
        html = html.replace('<html lang="ru">', f'<html lang="{lang}">')
        if depth:
            html = html.replace('href="assets/', 'href="../assets/')
            html = html.replace('src="assets/', 'src="../assets/')
            html = html.replace('srcset="assets/', 'srcset="../assets/')
            html = html.replace('data-zoom="assets/', 'data-zoom="../assets/')
        # hreflang + переключатель
        html = html.replace('<link rel="stylesheet"',
                            alternates(page, depth) + '\n<link rel="stylesheet"', 1)
        sw = lang_switch(lang, page, depth)
        html = html.replace('<div class="header__actions">',
                            '<div class="header__actions">\n      ' + sw, 1)
        html = html.replace('<div class="mobile-menu__foot">',
                            '<div class="mobile-menu__lang">' + sw + '</div>\n  <div class="mobile-menu__foot">', 1)
        open(os.path.join(outdir, page), 'w', encoding='utf-8').write(html)

for lang, depth in (('ru',0), ('en',1), ('uz',1)):
    build(lang, depth)
print('собрано: ru (корень), en/, uz/')

# ---- Проверка: не осталось ли кириллицы в переводах ----
for lang in ('en','uz'):
    for page in PAGES:
        html = open(os.path.join(ROOT, lang, page), encoding='utf-8').read()
        html = re.sub(r'<svg.*?</svg>', '', html, flags=re.S)
        # подписи в переключателе языка намеренно на своём языке
        html = re.sub(r'<div class="lang" role="group".*?</div>', '', html, flags=re.S)
        left = set()
        for m in re.finditer(r'>([^<>]+)<', html):
            t = ' '.join(m.group(1).split())
            if re.search(r'[А-Яа-яЁё]', t): left.add(t)
        for m in re.finditer(r'\b(alt|title|placeholder|aria-label|content)="([^"]*)"', html):
            t = ' '.join(m.group(2).split())
            if re.search(r'[А-Яа-яЁё]', t): left.add(t)
        if left:
            print(f'  ! {lang}/{page}: осталось {len(left)}')
            for t in sorted(left)[:12]: print('     ', t[:90])
