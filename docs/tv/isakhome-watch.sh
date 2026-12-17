#!/bin/sh
# Ligger på TV-en som /home/root/bin/isakhome-watch.sh. TV-en skal bare vise hjemskjermen (com.chris.isakhome).
# Alt annet (HDMI, TV-kanaler, LG-hjem, skjermsparer, tredjepartsapper) sendes tilbake til hjemskjermen,
# unntatt HDMI-inngangen en pågående skjermtid-økt har åpnet (flagget /tmp/isakhdmi, maks 180 min gammelt).
# LG-systemdialoger og innstillinger (com.webos.*) lar vi være. Sjekker hvert 4. sekund.
HOME_ID=com.chris.isakhome
while true; do
  luna-send -n 1 -f luna://com.webos.applicationManager/getForegroundAppInfo '{}' > /tmp/isakfg.txt 2>/dev/null
  APP=$(grep '"appId"' /tmp/isakfg.txt | cut -d'"' -f4)
  ALLOWED=""
  if [ -n "$(find /tmp/isakhdmi -mmin -180 2>/dev/null)" ]; then ALLOWED=$(cat /tmp/isakhdmi); fi
  BOUNCE=0
  case "$APP" in
    "") ;;
    $HOME_ID) ;;
    com.webos.app.hdmi*) if [ "$APP" != "$ALLOWED" ]; then BOUNCE=1; fi ;;
    com.webos.app.screensaver) if [ -z "$ALLOWED" ]; then BOUNCE=1; fi ;;
    com.webos.app.livetv|com.webos.app.home|com.webos.app.discovery) BOUNCE=1 ;;
    com.webos.*) ;;
    *) if [ -z "$ALLOWED" ]; then BOUNCE=1; fi ;;
  esac
  if [ "$BOUNCE" = "1" ]; then
    echo "$(date) bounce $APP" >> /tmp/isakwatch.log
    luna-send -n 1 -f luna://com.webos.applicationManager/launch "{\"id\":\"$HOME_ID\"}" > /dev/null 2>&1
  fi
  sleep 4
done
