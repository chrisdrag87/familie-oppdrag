p = "/opt/ipad-dash/tv.py"
s = open(p, encoding="utf-8").read()
if "isak_tv/av/set" in s:
    print("allerede")
    raise SystemExit
open(p + ".bak-1217j", "w", encoding="utf-8").write(s)

s = s.replace('''def _mq_disconnect(client, userdata, *args):''', '''def tv_off():
    """Setter TV-en i standby via den sperrede noekkelen (kommandoen 'off' i tv-switch.sh)."""
    try:
        r = subprocess.run(
            ["ssh", "-i", KEY, "-o", "UserKnownHostsFile=" + KNOWN_HOSTS,
             "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=5", "-o", "BatchMode=yes",
             "root@" + HOST, "off"],
            capture_output=True, timeout=15, text=True)
        return r.returncode == 0
    except Exception:
        return False


def tv_on():
    import morgen
    morgen.wake_tv()


def _mq_disconnect(client, userdata, *args):''', 1)

s = s.replace('''    client.publish(_AVAIL, "online", qos=0, retain=True)
    client.publish("isak_tv/melding/state", "", qos=0, retain=True)
    client.subscribe("isak_tv/melding/set")''', '''    for obj, name, icon in (("av", "Sl\\u00e5 av", "mdi:television-off"), ("pa_knapp", "Sl\\u00e5 p\\u00e5", "mdi:television")):
        b = {"name": name, "unique_id": "isak_tv_" + obj, "command_topic": "isak_tv/" + obj + "/set",
             "payload_press": "PRESS", "availability_topic": _AVAIL, "device": _DEV, "icon": icon}
        client.publish("homeassistant/button/isak_tv/%s/config" % obj, json.dumps(b), qos=0, retain=True)
        client.subscribe("isak_tv/%s/set" % obj)
    client.publish(_AVAIL, "online", qos=0, retain=True)
    client.publish("isak_tv/melding/state", "", qos=0, retain=True)
    client.subscribe("isak_tv/melding/set")''', 1)

s = s.replace('''def _mq_message(client, userdata, msg):
''', '''def _mq_message(client, userdata, msg):
    if msg.topic == "isak_tv/av/set":
        threading.Thread(target=tv_off, daemon=True).start()
        return
    if msg.topic == "isak_tv/pa_knapp/set":
        threading.Thread(target=tv_on, daemon=True).start()
        return
''', 1)
open(p, "w", encoding="utf-8").write(s)

b = "/opt/ipad-dash/bff.py"
t = open(b, encoding="utf-8").read()
t = t.replace("    morgen.start(ha)\n", "    tv._mq_start(ha)\n", 1)
open(b, "w", encoding="utf-8").write(t)
print("ok", "tv_off" in s, "tv._mq_start(ha)" in t)
