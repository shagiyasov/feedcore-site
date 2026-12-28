#!/bin/bash
# Собирает папку dist/ для выкладки на хостинг и архив dist.zip.
# Внутрь попадает только то, что нужно сайту: страницы, en/, uz/ и assets/.
# Исходники (i18n, README, картинки-оригиналы, .claude) остаются снаружи.
set -e
cd "$(dirname "$0")"

echo "→ пересобираю языковые версии"
python3 i18n/build.py

echo "→ собираю dist/"
rm -rf dist dist.zip
mkdir -p dist
cp index.html about.html products.html services.html contacts.html mbm-guide.html dist/
cp -R en uz assets dist/
# страница «не найдено» и иконка должны лежать в корне сайта
cp 404.html assets/icons/favicon.ico dist/

echo "→ чищу адреса (/about вместо about.html)"
python3 i18n/clean_urls.py

echo "→ проставляю SEO, собираю sitemap.xml и robots.txt"
python3 i18n/seo.py

# лишнее в выкладке не нужно
find dist -name ".DS_Store" -delete
rm -f dist/assets/img/logo-mark-light.svg \
      dist/assets/img/logo-mark-green.svg \
      dist/assets/img/logo-mark.svg

# архив нужен только для ручной выкладки (Netlify Drop); Netlify собирает
# из dist/ сам, а в его сборочном образе zip может не быть — не падаем
if command -v zip >/dev/null 2>&1; then
  echo "→ архивирую"
  ( cd dist && zip -qr ../dist.zip . -x ".*" )
fi

echo
echo "готово: dist/ ($(du -sh dist | cut -f1))"
[ -f dist.zip ] && echo "архив: dist.zip ($(du -h dist.zip | cut -f1))"
echo "страниц: $(find dist -name '*.html' | wc -l | tr -d ' ')"
