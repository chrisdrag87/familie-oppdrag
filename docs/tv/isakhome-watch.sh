#!/bin/sh
# Ligger på TV-en som /home/root/bin/isakhome-watch.sh. Går tilbake til hjemskjermen når LG-skjermspareren starter,
# men ikke mens en skjermtid-økt på HDMI pågår (flagget /tmp/isakhdmi, maks 180 min gammelt).
while true; do
  luna-send -n 1 -f luna://com.webos.applicationManager/getForegroundAppInfo '{}' > /tmp/isakfg.txt
  if grep -q screensaver /tmp/isakfg.txt; then
    if [ -z "$(find /tmp/isakhdmi -mmin -180 2>/dev/null)" ]; then
      luna-send -n 1 -f luna://com.webos.applicationManager/launch '{"id":"com.chris.isakhome"}' > /dev/null
    fi
  fi
  sleep 10
done
