#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Play a day of the joined Wi-Fi to mr500-uplink: no Internet, gone, back, wrong password. One step is one round of its loop."""
from pathlib import Path
import subprocess
import tempfile

script = Path(__file__).resolve().parents[1] / 'profiles/optional/lte/files/usr/sbin/mr500-uplink'
# (rounds, Wi-Fi joined if allowed, Wi-Fi on the air, Internet behind it)
day = [(3, 1, 1, 1), (6, 1, 1, 0), (8, 1, 1, 1), (22, 0, 0, 0), (12, 1, 1, 1), (70, 0, 1, 0)]
RELOAD = 36  # A Wi-Fi reload starts the paused client again in this round.
STUBS = {
    'ubus': '''case "$*" in *wwan0*) echo sim ;; *) echo radios ;; esac''',
    'jsonfilter': '''case "$*" in *config.ssid*) echo "My Wi-Fi" ;; *ifname*) echo phy0-sta0 ;; *l3_device*) echo usb0 ;; *) echo true ;; esac''',
    'uci': 'echo 192.0.2.1',
    'ifstatus': 'echo up',
    'logger': 'echo "$(cat round) LOG $3" >> events',
    'iw': '''case "$*" in *link) [ "$(cat paused)" = 0 ] && [ "$(cat joined)" = 1 ] && printf '\\tfreq: 2447.0\\n' || echo "Not connected." ;; *scan*) [ "$(cat air)" = 1 ] && printf '\\tSSID: Other\\n\\tSSID: My Wi-Fi\\n' ;; esac''',
    'ping': '''case "$*" in *usb0*) exit 0 ;; esac; [ "$(cat net)" = 1 ]''',
    'ip': '''case "$1 $2" in
"route ") echo "default via 10.0.0.1 dev usb0  src 10.0.0.2  metric 20 " ;;
"link set") [ "$4" = down ] && echo 1 > paused || echo 0 > paused; echo "$(cat round) LINK $4" >> events ;;
"route replace") echo usb0 > override ;;
"route del") case "$*" in *"proto 100") rm override 2>/dev/null ;; *) echo "foreign route deleted" >> events ;; esac ;;
"route get") if [ -f override ]; then echo "1.1.1.1 via x dev usb0 src y"; elif [ "$(cat paused)" = 0 ] && [ "$(cat joined)" = 1 ]; then echo "1.1.1.1 via x dev phy0-sta0 src y"; else echo "1.1.1.1 via x dev usb0 src y"; fi ;;
esac''',
    'sleep': '''n=$(cat round); echo $((n + 1)) > round; [ $n != RELOAD ] || echo 0 > paused
via=$(ip route get 1.1.1.1 | cut -d" " -f5); echo "$n VIA $via FLUSHED $(wc -l < flush)" >> events
set -- $(sed -n "$((n + 2))p" plan); [ -n "$1" ] || { kill $PPID; exit; }
echo $1 > joined; echo $2 > air; echo $3 > net''',
}

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    for name, body in STUBS.items():
        (root / name).write_text('#!/bin/sh\n' + body.replace('RELOAD', str(RELOAD)) + '\n')
        (root / name).chmod(0o755)
    plan = [f'{joined} {air} {net}' for rounds, joined, air, net in day for _ in range(rounds)]
    (root / 'plan').write_text('\n'.join(plan) + '\n')
    for name, value in (('joined', 1), ('air', 1), ('net', 1), ('paused', 0), ('round', 0), ('flush', ''), ('events', '')):
        (root / name).write_text(f'{value}\n' if value != '' else '')
    (root / 'override').write_text('usb0\n')  # Left by a crashed run.
    code = script.read_text().replace('$(cat "/sys/class/net/$sta/flags" 2>/dev/null || echo 1)', '(1 - $(cat paused))').replace('/var/run/mr500-uplink', 'state').replace('echo f > /proc/net/nf_conntrack', 'echo f >> flush')
    (root / 'run').write_text(code)
    subprocess.run(['sh', 'run', 'wwan'], cwd=d, env={'PATH': f'{d}:/usr/bin:/bin'}, timeout=120)
    events = (root / 'events').read_text().splitlines()
    left = (root / 'override').exists(), (root / 'paused').read_text().strip()

via = {int(e.split()[0]): e.split()[2] for e in events if ' VIA ' in e}
links = [(int(e.split()[0]), e.split()[2]) for e in events if ' LINK ' in e]
assert via[2] == 'phy0-sta0' and via[3 + 3] == 'usb0', events
assert via[9 + 3] == 'usb0' and via[9 + 7] == 'phy0-sta0', 'back only after six good checks'
assert links[0][1] == 'down' and 17 < links[0][0] <= 19, 'paused within two rounds'
assert links[1][1] == 'down' and RELOAD < links[1][0] <= RELOAD + 3, 'paused again after a reload'
assert via[38] == 'usb0' and links[2][1] == 'up' and links[2][0] <= 39 + 6 and via[50] == 'phy0-sta0', links
tries = [when for when, what in links[3:-1] if what == 'up']
gaps = [b - a for a, b in zip(tries, tries[1:])]
assert len(tries) >= 2 and gaps == sorted(gaps) and gaps[0] < gaps[-1], f'longer pauses after failed joins: {tries}'
assert left == (False, '0'), 'nothing left behind at the end'
flushed = [int(e.split()[-1]) for e in events if ' VIA ' in e]
changes = sum(a != b for a, b in zip(list(via.values()), list(via.values())[1:]))
assert flushed[-1] == changes, (flushed[-1], changes)
print('PASS: route of a crashed run, no Internet, network gone, Wi-Fi reload, network back, failed joins, clean stop')
