#!/bin/sh
# Legger menypunktet "Isak" under "Forbruk" i iPad-dashbordet (/ipad/) på CT 110.
# Trygt å kjøre flere ganger. Sikkerhetskopi: app.js.bak og index.html.bak i samme mappe.
set -e
D=/var/www/html/ipad
[ -f $D/app.js.bak ] || cp $D/app.js $D/app.js.bak
[ -f $D/index.html.bak ] || cp $D/index.html $D/index.html.bak
if ! grep -q '"isak"' $D/app.js; then
  sed -i 's|\["forbruk", "Forbruk", "bolt"\],|["forbruk", "Forbruk", "bolt"], ["isak", "Isak", "kid"],|' $D/app.js
  sed -i 's|if (a === "nav") { setView(el.getAttribute("data-v")); }|if (a === "nav") { if (el.getAttribute("data-v") === "isak") { location.href = "/barn/"; } else { setView(el.getAttribute("data-v")); } }|' $D/app.js
fi
if ! grep -q 'id="i-kid"' $D/index.html; then
  sed -i 's|<symbol id="i-dots"|<symbol id="i-kid" viewBox="0 0 24 24"><path d="M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/></symbol>\n<symbol id="i-dots"|' $D/index.html
  sed -i 's|app.js?v=3|app.js?v=4|' $D/index.html
fi
echo "isak i NAV: $(grep -c '"isak", "Isak"' $D/app.js)  klikk: $(grep -c 'location.href = "/barn/"' $D/app.js)  ikon: $(grep -c 'id="i-kid"' $D/index.html)  v4: $(grep -c 'app.js?v=4' $D/index.html)"
