#!/bin/sh
# TV skal bare vise hjemskjermen (com.chris.isakhome). Lytter paa forgrunnsapp-hendelser (abonnement)
# + sikkerhetsnett hvert 15. sekund. HDMI-inngangen en pagaende okt har aapnet (/tmp/isakhdmi, maks 180 min)
# er tillatt. Forlater Isak inngangen under en okt (Hjem-tast osv.), stoppes oekten via /tv/api/stop.
HOME_ID=com.chris.isakhome
STOP_URL=http://192.168.68.156/tv/api/stop

check() {
  APP="$1"
  ALLOWED=""
  if [ -n "$(find /tmp/isakhdmi -mmin -180 2>/dev/null)" ]; then ALLOWED=$(cat /tmp/isakhdmi); fi
  BOUNCE=0
  STOP=0
  case "$APP" in
    "") ;;
    $HOME_ID) if [ -n "$ALLOWED" ] && [ -f /tmp/isakseen ]; then STOP=1; fi ;;
    com.webos.app.hdmi*) if [ "$APP" = "$ALLOWED" ]; then touch /tmp/isakseen; else BOUNCE=1; fi ;;
    com.webos.app.screensaver) if [ -z "$ALLOWED" ]; then BOUNCE=1; fi ;;
    com.webos.app.livetv|com.webos.app.home|com.webos.app.discovery) BOUNCE=1 ;;
    com.webos.*) ;;
    *) if [ -z "$ALLOWED" ]; then BOUNCE=1; fi ;;
  esac
  if [ "$BOUNCE" = "1" ] && [ -n "$ALLOWED" ] && [ "$APP" != "com.webos.app.screensaver" ]; then STOP=1; fi
  if [ "$STOP" = "1" ]; then
    echo "$(date) stopp okt ($APP)" >> /tmp/isakwatch.log
    rm -f /tmp/isakhdmi /tmp/isakseen
    curl -s -m 5 -X POST "$STOP_URL" > /dev/null 2>&1 < /dev/null
  fi
  if [ "$BOUNCE" = "1" ]; then
    echo "$(date) bounce $APP" >> /tmp/isakwatch.log
    luna-send -n 1 -f luna://com.webos.applicationManager/launch "{\"id\":\"$HOME_ID\"}" > /dev/null 2>&1 < /dev/null
  fi
}

( while true; do
    sleep 15
    A=$(luna-send -n 1 -f luna://com.webos.applicationManager/getForegroundAppInfo '{}' 2>/dev/null < /dev/null | grep '"appId"' | cut -d'"' -f4)
    check "$A"
  done ) &

while true; do
  luna-send -i -f luna://com.webos.applicationManager/getForegroundAppInfo '{"subscribe":true}' < /dev/null 2>/dev/null | while read -r LINE; do
    case "$LINE" in
      *'"appId"'*) A=$(echo "$LINE" | cut -d'"' -f4); check "$A" ;;
    esac
  done
  sleep 3
done
