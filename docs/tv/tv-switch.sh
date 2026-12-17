#!/bin/sh
# Ligger på TV-en som /home/root/bin/tv-switch.sh og er tvungen kommando (forced command)
# for en begrenset SSH-nøkkel. Bare tre verdier er tillatt.
# /tmp/isakhdmi sier hvilken HDMI-inngang en pågående skjermtid-økt har åpnet (vakten slipper bare den gjennom).
case "$SSH_ORIGINAL_COMMAND" in
  hdmi1) ID=com.webos.app.hdmi1; echo "$ID" > /tmp/isakhdmi ;;
  hdmi2) ID=com.webos.app.hdmi2; echo "$ID" > /tmp/isakhdmi ;;
  home) ID=com.chris.isakhome; rm -f /tmp/isakhdmi ;;
  *) echo "not allowed" >&2; exit 1 ;;
esac
echo "$(date) [$SSH_ORIGINAL_COMMAND] $ID" >> /tmp/tvswitch.log
# < /dev/null er viktig: uten den henger luna-send på stdin fra SSH og launch skjer aldri.
OUT=$(luna-send -n 1 -f luna://com.webos.applicationManager/launch "{\"id\":\"$ID\"}" 2>&1 < /dev/null)
echo "rc=$? out=$OUT" | tr '\n' ' ' >> /tmp/tvswitch.log
echo >> /tmp/tvswitch.log
echo ok
