#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Exercise FG621 parsing, AT serialization and band validation without a modem."""
from pathlib import Path
import fcntl
import json
import os
import subprocess
import tempfile

files = Path(__file__).resolve().parents[1] / 'profiles/optional/lte/files'
# /var is a symlink to /tmp, and rpcd checks the permission on the given and on the resolved path.
acl = json.loads((files / 'usr/share/rpcd/acl.d/mr500-lte.json').read_text())
assert {f'{d}/run/mr500-lte{s}' for d in ('/var', '/tmp') for s in ('', '.history')} == acl['mr500-lte']['read']['file'].keys(), acl
awk = files / 'usr/share/mr500/lte.awk'
script = (files / 'usr/sbin/mr500-lte').read_text()
subprocess.run(['sh', '-n', str(files / 'usr/sbin/mr500-lte')], check=True)
cell = '1,4,001,01,0,0,1800,12,3,0,20,0,41,20\r\n'
for raw, expected in [
    (cell, 'unknown 3 - -100 -10 10'),
    (cell + 'PCC:1,12,1800\nSCC1:0,1,120,54\n', '4G 3 - -100 -10 10'),
    (cell + 'PCC:1,12,1800\nSCC1:2,1,120,54\n', '4G+ 3 20 -100 -10 10'),
    (cell.replace('41,20', '255,255'), 'unknown 3 - - - 10'),
    ('ERROR\n', '')]:
    result = subprocess.run(['awk', '-f', awk], input=raw, text=True, capture_output=True)
    assert result.stdout.strip() == expected and result.returncode == int(not expected), result

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    source = script.replace('/var/run/', d + '/').replace('/sys/class/leds/', d + '/leds/').replace('$(cat /tmp/sysinfo/board_name)', 'tplink,mr500-v1-eu')
    source = source.replace('device=$(uci -q get network.wwan0.device)', 'device=stub')
    source = source[:source.index('ready()')] + '''
ready() { return 0; }
at() {
    case "$1" in
        AT+GTACT\\?) echo "+GTACT: $(cat bands)" ;;
        # The modem answers with the full list after a reset, and leaves its third field empty.
        AT+GTACT=*,0) echo "$1" >> calls; echo '4,3,,1,8,103,120' > bands ;;
        AT+GTACT=*) echo "$1" >> calls; echo "$1" | cut -d= -f2 > bands ;;
        *) exit 99 ;;
    esac
}
''' + source[source.index('readbands()'):]
    (root/'test').write_text(source)
    for name, body in [('ubus', 'cat "$STATE"'), ('jsonfilter', 'cat'), ('uci', 'exit 1')]:
        (root/name).write_text(f'#!/bin/sh\n{body}\n')
        (root/name).chmod(0o755)
    env = dict(os.environ, PATH=d + ':' + os.environ['PATH'], STATE=d + '/up')
    (root/'bands').write_text('4,3,,1,8,103,120')
    def bands(*args):
        return subprocess.run(['sh', 'test', 'bands', *args], cwd=d, env=env, capture_output=True, text=True)
    with (root/'mr500-at.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert bands('3').returncode == 1
        for up, code in [('true', 1), ('false', 0)]:
            (root/'up').write_text(up)
            result = subprocess.run(['sh', 'test', 'sample'], cwd=d, env=env)
            assert result.returncode == code and (root/'mr500-lte').exists() == (not code), up
        assert (root/'mr500-lte').read_text().split()[1:] == ['offline'] + ['-'] * 5
        history = root/'mr500-lte.history'
        assert history.read_text().split()[1:] == ['-'] * 3
        now = int(history.read_text().split()[0])
        history.write_text(''.join(f'{now - i * 300} -100 -10 5\n' for i in range(300, 0, -1)))
        assert subprocess.run(['sh', 'test', 'sample'], cwd=d, env=env).returncode == 0
        assert len(history.read_text().splitlines()) == 288 and history.read_text().endswith(' - - -\n')
        (root/'mr500-lte').write_text('previous')
        (root/'up').write_text('')
        assert subprocess.run(['sh', 'test', 'sample'], cwd=d, env=env).returncode == 1
        assert (root/'mr500-lte').read_text() == 'previous'
        (root/'up').write_text('false')
        with (root/'mr500-lte.lock').open('w') as sampling:
            fcntl.flock(sampling, fcntl.LOCK_EX)
            waiting = subprocess.Popen(['sh', 'test', 'sample'], cwd=d, env=env)
            try:
                waiting.wait(timeout=0.5)
                raise AssertionError('sample ignored a running one')
            except subprocess.TimeoutExpired:
                assert (root/'mr500-lte').read_text() == 'previous'
        assert waiting.wait(timeout=5) == 0 and 'offline' in (root/'mr500-lte').read_text()
    assert bands('3', 'invalid').returncode == 2 and not (root/'calls').exists()
    assert bands('3', '20').returncode == 0
    assert bands().stdout == '3\n20\n'
    assert bands('auto').returncode == 0 and bands().stdout == '3\n20\n'
    assert (root/'calls').read_text().splitlines() == ['AT+GTACT=4,3,,103,120', 'AT+GTACT=4,3,,0']

hook = (files / 'etc/hotplug.d/iface/10-tplink-mr500-4g-led').read_text()
for iface, action, running, expected in [
    ('wwan0', 'ifup', 0, ['running', 'restart']), ('wwan0', 'ifup', 1, ['running']),
    ('wwan0', 'ifdown', 0, []), ('lan', 'ifup', 0, [])]:
    with tempfile.TemporaryDirectory() as d:
        stub = Path(d, 'watchcat')
        stub.write_text(f'#!/bin/sh\necho "$1" >> {d}/calls\n[ "$1" != running ] || exit {running}\n')
        stub.chmod(0o755)
        Path(d, 'calls').touch()
        subprocess.run(['sh', '-c', hook.replace('/etc/init.d/watchcat', str(stub)).replace('/usr/sbin/mr500-lte', 'true')],
                       env={'PATH': '/usr/bin:/bin', 'INTERFACE': iface, 'ACTION': action})
        assert Path(d, 'calls').read_text().split() == expected, (iface, action, running)
defaults = (files / 'etc/uci-defaults/95-mr500-status').read_text()
metric, dns = "set network.wwan0.metric=20", "set dhcp.@dnsmasq[0].extraconftext=use-stale-cache"
name = "set system.@system[0].hostname=mr500v1"
clean = {'network.wwan0.proto': 'ncm', 'dhcp.@dnsmasq[0]': 'dnsmasq', 'system.@system[0].hostname': 'OpenWrt'}
for config, expected in [
    (clean, [metric, dns, name]),
    (clean | {'network.wwan0.metric': '5', 'dhcp.@dnsmasq[0].extraconftext': 'custom',
              'system.@system[0].hostname': 'custom'}, []),
    (clean | {'network.wwan0.proto': 'dhcp'}, [dns, name]), ({}, [])]:
    with tempfile.TemporaryDirectory() as d:
        for key, value in config.items():
            Path(d, key).write_text(value)
        stub = Path(d, 'uci')
        stub.write_text(f'#!/bin/sh\n[ "$1" != -q ] || shift\n'
                        f'case "$1" in get) cat "{d}/$2" 2>/dev/null ;; *) echo "$*" >> {d}/calls ;; esac\n')
        stub.chmod(0o755)
        Path(d, 'calls').touch()
        subprocess.run(['sh', '-c', defaults.replace('/etc/crontabs/root', d + '/cron')],
                       env={'PATH': d + ':/usr/bin:/bin'}, check=True)
        assert Path(d, 'calls').read_text().splitlines() == expected, config
# The database folder also holds a short-lived journal, which would make the settings backup fail.
assert (files / 'lib/upgrade/keep.d/mr500-vnstat').read_text() == '/etc/vnstat/vnstat.db\n'
traffic = 'add_list vnstat.@vnstat[0].interface=usb0'
kept = '\nDatabaseDir "/mnt"\nSaveInterval 5\n'
for config, before, after, expected in [
    ({}, ';DatabaseDir "/var/lib/vnstat"\n;SaveInterval 5\n', 'DatabaseDir "/etc/vnstat"\nSaveInterval 15\n', [traffic]),
    ({'vnstat.@vnstat[0].interface': 'wan'}, kept, kept, [])]:
    with tempfile.TemporaryDirectory() as d:
        for key, value in config.items():
            Path(d, key).write_text(value)
        Path(d, 'vnstat.conf').write_text(before)
        stub = Path(d, 'uci')
        stub.write_text(f'#!/bin/sh\n[ "$1" != -q ] || shift\n'
                        f'case "$1" in get) cat "{d}/$2" 2>/dev/null ;; *) echo "$*" >> {d}/calls ;; esac\n')
        stub.chmod(0o755)
        Path(d, 'calls').touch()
        subprocess.run(['sh', '-c', defaults.replace('/etc/crontabs/root', d + '/cron').replace('/etc/vnstat.conf', d + '/vnstat.conf')],
                       env={'PATH': d + ':/usr/bin:/bin'}, check=True)
        assert Path(d, 'calls').read_text().splitlines() == expected and Path(d, 'vnstat.conf').read_text() == after
board = {'system.led_lan.sysfs': 'white:lan', 'system.led_lan.dev': 'br-lan',
         'system.led_wan.sysfs': 'white:wan', 'system.led_wan.dev': 'wan'}
for config, expected in [
    (board, ['delete system.led_lan', 'delete system.led_wan']),
    (board | {'system.led_lan.dev': 'lan2'}, ['delete system.led_wan'])]:
    with tempfile.TemporaryDirectory() as d:
        for key, value in config.items():
            Path(d, key).write_text(value)
        stub = Path(d, 'uci')
        stub.write_text(f'#!/bin/sh\n[ "$1" != -q ] || shift\n'
                        f'case "$1" in get) cat "{d}/$2" 2>/dev/null ;; *) echo "$*" >> {d}/calls ;; esac\n')
        stub.chmod(0o755)
        subprocess.run(['sh', '-c', defaults.replace('/etc/crontabs/root', d + '/cron')],
                       env={'PATH': d + ':/usr/bin:/bin'}, check=True)
        assert Path(d, 'calls').read_text().splitlines() == expected, config

leds = (files / 'usr/sbin/mr500-leds').read_text()
subprocess.run(['sh', '-n', str(files / 'etc/init.d/mr500-leds')], check=True)
route = 'Iface Destination Gateway Flags RefCnt Use Metric Mask MTU\n'
lan_only = route + 'br-lan 0001A8C0 00000000 0001 0 0 0 00FFFFFF 0\n'
lte = lan_only + 'usb0 00000000 0100000A 0003 0 0 20 00000000 0\n'
zeros = '0' * 32
v6 = f'{zeros} 00 {zeros} 00 {zeros} ffffffff 1 0 00200200 %s\n'
for carriers, ipv4, ipv6, custom, expected in [
    ({}, lan_only, v6 % 'lo', '', '000'),
    ({'lan3': '1'}, lan_only, v6 % 'lo', '', '100'),
    ({'lan2': '0', 'wifi': '1'}, lte, '', '', '011'),
    ({'lan2': '1', 'wifi': '1'}, lan_only, v6 % 'wan', '', '111'),
    ({'lan1': '1', 'wifi': '1'}, lte, '', "system.x.sysfs='white:lan'", '-11')]:
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        paths = {f'sys/class/net/{port}/carrier': carriers.get(port, '') for port in ('lan1', 'lan2', 'lan3')}
        paths['sys/class/ieee80211/phy1/device/net/phy1-ap0/carrier'] = carriers.get('wifi', '')
        paths |= {'proc/net/route': ipv4, 'proc/net/ipv6_route': ipv6}
        for name in ('lan', 'wan', 'wlan'):
            paths[f'sys/class/leds/white:{name}/brightness'] = '-'
        for path, content in paths.items():
            (root/path).parent.mkdir(parents=True, exist_ok=True)
            (root/path).write_text(content + '\n' if content and not content.endswith('\n') else content)
        for name, body in [('jsonfilter', 'printf "lan1\\nlan2\\nlan3\\n"'), ('uci', f'echo "{custom}"')]:
            (root/name).write_text(f'#!/bin/sh\n{body}\n')
            (root/name).chmod(0o755)
        source = leds.replace('/sys/class/', d + '/sys/class/').replace('/proc/net/', d + '/proc/net/')
        source = source.replace('$(cat /tmp/sysinfo/board_name)', 'tplink,mr500-v1-eu').replace('sleep 2', 'exit 0')
        subprocess.run(['sh', '-c', source], env={'PATH': d + ':/usr/bin:/bin'}, check=True)
        state = ''.join((root/f'sys/class/leds/white:{name}/brightness').read_text().strip() for name in ('lan', 'wan', 'wlan'))
        assert state == expected, (carriers, state)
print('PASS: LTE parser, lock contention, band selection and reset, Watchcat rebind, offline state, signal history, first-boot defaults, LEDs')
