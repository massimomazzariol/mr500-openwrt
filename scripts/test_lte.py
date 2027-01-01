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

    # Messages work without a connection, wait for the modem and never pass on what sms_tool cannot handle.
    (root/'up').write_text('false')
    (root/'sms_tool').write_text(f'''#!/bin/sh
shift 2; echo "$*" >> {d}/sms
case "$1" in send) echo 'sms sent sucessfully: 1' ;; delete) echo 'Deleted message 3' ;; *) echo reply ;; esac
''')
    (root/'sms_tool').chmod(0o755)
    def sms(*args):
        (root/'sms').write_text('')
        result = subprocess.run(['sh', 'test', *args], cwd=d, env=env, capture_output=True, text=True)
        return result.returncode, (root/'sms').read_text().strip()
    for args, expected in [
        (['sms'], (0, '-j -f %Y-%m-%d %H:%M recv')), (['sms', 'delete', '3'], (0, 'delete 3')), (['sms', 'delete', 'all'], (2, '')),
        (['sms', 'send', '+391234567890', 'Hello $(x) *'], (0, 'send 391234567890 Hello $(x) *')), (['sms', 'send', '4915', 'INFO'], (0, 'send 4915 INFO')),
        (['sms', 'send', '3912345678', 'x'], (2, '')), (['sms', 'send', '4915', 'x' * 161], (2, '')), (['sms', 'send', '4915\n-D', 'x'], (2, '')),
        (['sms', 'other'], (2, '')), (['ussd', '*123#'], (0, 'ussd *123#')), (['ussd', '-D'], (2, ''))]:
        assert sms(*args) == expected, (args, sms(*args))
    with (root/'mr500-at.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert sms('sms') == (1, '')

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
# The network closed the connection: reconnect. Not after a stop or restart on purpose, nor right after a failed start.
hook = (files / 'etc/hotplug.d/iface/90-mr500-lte').read_text().replace('sleep 5', '').replace('/var/run/mr500-lte.reconnect &', '$0.lock')
for iface, action, carrier, uptime, expected in [
    ('wwan0_4', 'ifdown', '0', '14400', 'wwan0'), ('wwan0_4', 'ifdown', '1', '14400', ''), ('wwan0_4', 'ifdown', '0', '9', ''),
    ('wwan0_4', 'ifdown', '0', '', ''), ('wwan0_4', 'ifup', '0', '14400', ''), ('wwan0', 'ifdown', '0', '14400', '')]:
    with tempfile.TemporaryDirectory() as d:
        Path(d, 'sys/class/net/usb0').mkdir(parents=True)
        Path(d, 'sys/class/net/usb0/carrier').write_text(carrier + '\n')
        for name, body in [('ubus', 'echo status'), ('logger', ':'), ('ifup', f'echo "$1" >> {d}/calls'),
                           ('jsonfilter', f'case "$4" in *l3_device) echo usb0 ;; *) echo {uptime} ;; esac')]:
            Path(d, name).write_text('#!/bin/sh\n' + body + '\n')
            Path(d, name).chmod(0o755)
        Path(d, 'calls').touch()
        subprocess.run(['sh', '-c', hook.replace('/sys/class/', d + '/sys/class/'), d + '/hook'],
                       env={'PATH': d + ':/usr/bin:/bin', 'INTERFACE': iface, 'ACTION': action})
        assert Path(d, 'calls').read_text().strip() == expected, (iface, action, carrier, uptime)
# Data plan: count since the renewal, add what vnStat has not saved yet, switch the SIM off and on again only if asked.
plan = (files / 'usr/sbin/mr500-plan').read_text()
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    source = plan.replace('/var/run/', d + '/').replace('/sys/class/net/usb0/statistics', d).replace('/proc/uptime', d + '/uptime').replace('/etc/init.d/watchcat', 'watchcat')
    for stub, body in [('uci', f'cat "{d}/$3" 2>/dev/null'), ('date', f'cat {d}/today'), ('ubus', 'true'), ('jsonfilter', 'echo false'), ('logger', ':'),
                       ('vnstat', f'echo "$4" > {d}/since; cat {d}/json')] + [(name, f'echo {name} $1 >> {d}/calls') for name in ('watchcat', 'ifup', 'ifdown')]:
        (root/stub).write_text('#!/bin/sh\n' + body + '\n')
        (root/stub).chmod(0o755)
    def check(today='2027 01 09', counter=0, saved=1, **options):
        for key, value in {'today': today, 'rx_bytes': counter, 'tx_bytes': 0, 'uptime': '900.5 1', 'calls': ''}.items() | {(f'mr500.plan.{k}', v) for k, v in options.items()}:
            (root/key).write_text(f'{value}\n' if value != '' else '')
        days = ','.join(f'{{"id":{i},"date":{{"year":2027,"month":1,"day":{i}}},"timestamp":{i},"rx":4000000000,"tx":500000000}}' for i in (1, 2))
        (root/'json').write_text('{"interfaces":[{"name":"usb0","created":{"timestamp":5},"updated":{"date":{"day":2},"time":{"hour":18},"timestamp":%d},'
                                 '"traffic":{"total":{"rx":99,"tx":99},"day":[%s]}}]}' % (saved, days))
        subprocess.run(['sh', '-c', source], env={'PATH': d + ':/usr/bin:/bin'}, check=True)
        state = root/'mr500-plan'
        return state.read_text().strip() if state.exists() else None, (root/'calls').read_text().split('\n')[:-1]
    assert check() == (None, [])
    assert check(gigabytes='9.5', day='1', action='off') == ('9000000000 9500000000 2027-01-01 0 0', [])
    assert check(counter=400000000)[0].split()[0] == '9400000000'
    assert check(counter=500000000) == ('9500000000 9500000000 2027-01-01 1 1', ['watchcat stop', 'ifdown wwan0'])
    # Still off when the next save misses some traffic, and when the modem is gone. On again on the next renewal day.
    assert check(counter=500000000)[1] == [] and check(counter=500000000, saved=2) == ('9000000000 9500000000 2027-01-01 1 1', [])
    (root/'rx_bytes').unlink()
    assert subprocess.run(['sh', '-c', source], env={'PATH': d + ':/usr/bin:/bin'}).returncode == 0 and (root/'calls').read_text() == ''
    assert check(today='2027 02 01', saved=3) == ('9000000000 9500000000 2027-02-01 0 0', ['watchcat start', 'ifup wwan0'])
    assert check(gigabytes='9', action='warn', saved=2) == ('9000000000 9000000000 2027-01-01 1 0', [])
    assert check(action='off')[1] == ['watchcat stop', 'ifdown wwan0'] and check(gigabytes='')[1] == ['watchcat start', 'ifup wwan0']
    for today, day, since in [('2027 01 09', '10', '2026-12-10'), ('2027 03 08', '8', '2027-03-08'), ('2027 03 01', '28', '2027-02-28'), ('2027 03 09', '31', '2027-03-01')]:
        check(today=today, gigabytes='9', day=day)
        assert (root/'since').read_text().strip() == since, (today, day)
defaults = (files / 'etc/uci-defaults/95-mr500-status').read_text()
show = """show) cd "${0%/*}"; for f in network.*; do [ ! -f $f ] || echo "$f='$(cat $f)'"; done ;;"""
metric, dns = "set network.wwan0.metric=20", "set dhcp.@dnsmasq[0].extraconftext=use-stale-cache"
name = "set system.@system[0].hostname=mr500v1"
clean = {'network.wwan0.proto': 'ncm', 'dhcp.@dnsmasq[0]': 'dnsmasq', 'system.@system[0].hostname': 'OpenWrt'}
for config, expected in [
    (clean, [metric, dns, name]),
    ({'network.wan.proto': 'dhcp', 'network.wan6.proto': 'dhcpv6'}, ['set network.wan.metric=5', 'set network.wan6.metric=5']),
    ({'network.wan.proto': 'dhcp', 'network.wan.metric': '1'}, []),
    ({'system.@system[0].cronloglevel': '7'}, ['set system.@system[0].cronloglevel=9']), ({'system.@system[0].cronloglevel': '5'}, []),
    (clean | {'network.wwan0.metric': '5', 'dhcp.@dnsmasq[0].extraconftext': 'custom',
              'system.@system[0].hostname': 'custom'}, []),
    # Settings kept from an image without mwan3: backup by the SIM, bridge, bridge switched off.
    ({'network.wwan.mr500_watch': '1'}, ['set mwan3.wwan.enabled=1', 'delete network.wwan.mr500_watch']),
    ({'network.repeater.proto': 'relay'}, [f'set mwan3.{net}.enabled=0' for net in ('wan', 'wwan', 'wwan0')]),
    ({'network.repeater.proto': 'relay', 'network.repeater.disabled': '1'}, []),
    (clean | {'network.wwan0.proto': 'dhcp'}, [dns, name]), ({}, [])]:
    with tempfile.TemporaryDirectory() as d:
        for key, value in config.items():
            Path(d, key).write_text(value)
        stub = Path(d, 'uci')
        stub.write_text(f'#!/bin/sh\n[ "$1" != -q ] || shift\n'
                        f'case "$1" in get) cat "{d}/$2" 2>/dev/null ;; {show} *) echo "$*" >> {d}/calls ;; esac\n')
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
                        f'case "$1" in get) cat "{d}/$2" 2>/dev/null ;; {show} *) echo "$*" >> {d}/calls ;; esac\n')
        stub.chmod(0o755)
        Path(d, 'calls').touch()
        subprocess.run(['sh', '-c', defaults.replace('/etc/crontabs/root', d + '/cron').replace('/etc/vnstat.conf', d + '/vnstat.conf')],
                       env={'PATH': d + ':/usr/bin:/bin'}, check=True)
        assert Path(d, 'calls').read_text().splitlines() == expected and Path(d, 'vnstat.conf').read_text() == after
doh = 'https-dns-proxy.@https-dns-proxy'
stock = {doh + '[0].resolver_url': 'https://cloudflare-dns.com/dns-query', doh + '[1].resolver_url': 'https://dns.google/dns-query'}
for config, expected in [
    (stock, [f'delete {doh}[1]', f'set {doh}[0].resolver_url=https://dns.quad9.net/dns-query',
             f'set {doh}[0].bootstrap_dns=9.9.9.9,149.112.112.112,2620:fe::fe,2620:fe::9',
             'set https-dns-proxy.config.heartbeat_domain=-', 'del_list https-dns-proxy.config.force_dns_port=853', 'service disable']),
    ({doh + '[0].resolver_url': stock[doh + '[0].resolver_url']}, []),
    (stock | {'https-dns-proxy.config.heartbeat_domain': '-'}, []),  # Chosen again by the user after the first boot.
    ({doh + '[0].resolver_url': 'https://dns.quad9.net/dns-query'}, [])]:
    with tempfile.TemporaryDirectory() as d:
        for key, value in config.items():
            Path(d, key).write_text(value)
        for stub, body in [('uci', f'[ "$1" != -q ] || shift\ncase "$1" in get) cat "{d}/$2" 2>/dev/null ;; {show} *) echo "$*" >> {d}/calls ;; esac'),
                           ('proxy', f'echo "service $*" >> {d}/calls')]:
            Path(d, stub).write_text('#!/bin/sh\n' + body + '\n')
            Path(d, stub).chmod(0o755)
        Path(d, 'calls').touch()
        subprocess.run(['sh', '-c', defaults.replace('/etc/crontabs/root', d + '/cron').replace('/etc/init.d/https-dns-proxy', d + '/proxy')],
                       env={'PATH': d + ':/usr/bin:/bin'}, check=True)
        # A provider chosen by the user survives an upgrade.
        assert Path(d, 'calls').read_text().splitlines() == expected, config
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
                        f'case "$1" in get) cat "{d}/$2" 2>/dev/null ;; {show} *) echo "$*" >> {d}/calls ;; esac\n')
        stub.chmod(0o755)
        subprocess.run(['sh', '-c', defaults.replace('/etc/crontabs/root', d + '/cron')],
                       env={'PATH': d + ':/usr/bin:/bin'}, check=True)
        assert Path(d, 'calls').read_text().splitlines() == expected, config

# The WPS/RESET button: WPS below three seconds, defaults from ten, nothing between.
button = (files / 'etc/rc.button/reset').read_text()
for action, seen, status, expected in [('pressed', 0, 10, ''), ('released', 0, 0, 'wps'), ('released', 2, 0, 'wps'),
                                       ('released', 3, 0, ''), ('released', 9, 0, ''), ('released', 10, 0, 'factoryreset -y reboot')]:
    with tempfile.TemporaryDirectory() as d:
        for name, body in [('wps', 'echo wps'), ('factoryreset', 'echo factoryreset $*'), ('reboot', 'echo reboot')]:
            Path(d, name).write_text(f'#!/bin/sh\n{body} >> {d}/calls\n')
            Path(d, name).chmod(0o755)
        Path(d, 'calls').touch()
        script = button.replace('/etc/rc.wps/40-wps_ap', d + '/wps').replace('/dev/console', '/dev/null').replace('reboot &', 'reboot')
        done = subprocess.run(['sh', '-c', script], env={'PATH': d + ':/usr/bin:/bin', 'ACTION': action, 'SEEN': str(seen)})
        assert (done.returncode, ' '.join(Path(d, 'calls').read_text().split())) == (status, expected), (action, seen)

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
        paths['sys/class/ieee80211/phy1/device/net/phy1-ap0/carrier'] = paths['sys/class/net/phy1-ap0/carrier'] = carriers.get('wifi', '')
        for device in ('lan1', 'lan2', 'lan3', 'usb0', 'phy1-ap0'):
            paths |= {f'sys/class/net/{device}/statistics/{way}_bytes': '5000000000' for way in ('rx', 'tx')}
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
        # Two seconds of traffic on the SIM: nothing for chatter, a calm blink, then a faster one, and steady again.
        if ipv4 != lte or custom:
            continue
        count = root/'sys/class/net/usb0/statistics/rx_bytes'
        look = f'echo $(cat {d}/sys/class/leds/white:wan/trigger {d}/sys/class/leds/white:wan/delay_on 2>/dev/null)'
        steps = f'{look}; set -- $more; [ $# -gt 0 ] || exit 0; echo $1 > {count}; shift; more=$*'
        source = 'more="5000010000 5000060000 5009000000 5009000000"\n' + source.replace('exit 0', steps)
        seen = subprocess.run(['sh', '-c', source], env={'PATH': d + ':/usr/bin:/bin'}, check=True, capture_output=True, text=True)
        assert seen.stdout.splitlines() == ['none', 'none', 'timer 920', 'timer 250', 'none 250'], seen.stdout
print('PASS: LTE parser, lock contention, messages, band selection and reset, Watchcat rebind, reconnection, offline state, signal history, first-boot defaults, LEDs, data plan')
