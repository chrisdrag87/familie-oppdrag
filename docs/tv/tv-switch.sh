#!/bin/sh
# Ligger på TV-en som /home/root/bin/tv-switch.sh og er tvungen kommando (forced command)
# for en begrenset SSH-nøkkel. Bare tre verdier er tillatt.
case "$SSH_ORIGINAL_COMMAND" in
  hdmi1) ID=com.webos.app.hdmi1 ;;
  hdmi2) ID=com.webos.app.hdmi2 ;;
  home) ID=com.chris.isakhome ;;
  *) echo "not allowed" >&2; exit 1 ;;
esac
echo "$(date) [$SSH_ORIGINAL_COMMAND] $ID" >> /tmp/tvswitch.log
luna-send -n 1 -f luna://com.webos.applicationManager/launch "{\"id\":\"$ID\"}" >> /tmp/tvswitch.log 2>&1
echo ok
