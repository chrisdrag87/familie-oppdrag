#!/bin/sh
# Sender TV-ens tilstand til Home Assistant (via CT 110) hvert minutt (hver 5. sekund naar en HDMI-inngang er aktiv) og viser varsel paa skjermen naar serveren ber om det.
URL=http://192.168.68.156/tv/api/telemetry
N=99
while true; do
  APP=$(luna-send -n 1 -f luna://com.webos.applicationManager/getForegroundAppInfo '{}' 2>/dev/null < /dev/null | grep '"appId"' | cut -d'"' -f4)
  case "$APP" in *hdmi*) N=99 ;; esac
  if [ $N -lt 12 ]; then N=$((N+1)); sleep 5; continue; fi
  N=0
  UP=$(cut -d. -f1 /proc/uptime)
  LOAD=$(cut -d' ' -f1 /proc/loadavg)
  MT=$(sed -n 's/^MemTotal: *\([0-9]*\).*/\1/p' /proc/meminfo)
  MA=$(sed -n 's/^MemAvailable: *\([0-9]*\).*/\1/p' /proc/meminfo)
  MEM=$(( (MT - MA) * 100 / MT ))
  T=$(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null)
  TEMP=$(( ${T:-0} / 1000 ))
  POW=$(luna-send -n 1 -f luna://com.webos.service.tvpower/power/getPowerState '{}' 2>/dev/null < /dev/null | grep '"state"' | cut -d'"' -f4)
  APP=$(luna-send -n 1 -f luna://com.webos.applicationManager/getForegroundAppInfo '{}' 2>/dev/null < /dev/null | grep '"appId"' | cut -d'"' -f4)
  JSON=$(printf '{"uptime":%s,"load":%s,"mem_used_pct":%s,"temp":%s,"power":"%s","app":"%s"}' "$UP" "$LOAD" "$MEM" "$TEMP" "$POW" "$APP")
  RESP=$(curl -s -m 8 -X POST -d "$JSON" "$URL" < /dev/null 2>/dev/null)
  case "$RESP" in
    *'"toast"'*)
      MSG=$(echo "$RESP" | sed 's/.*"toast": *"\([^"]*\)".*/\1/')
      luna-send -n 1 -a com.webos.app.notificationcenter -f luna://com.webos.notification/createToast "{\"sourceId\":\"com.webos.app.notificationcenter\",\"message\":\"$MSG\"}" > /dev/null 2>&1 < /dev/null ;;
  esac
  sleep 5
done
