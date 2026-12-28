# System summary at login, in place of the banner. To turn it off: touch /etc/profile.d/fastfetch.hush
# An upgrade to UPSTREAM keeps this file, but not the program
[ -t 1 ] && [ -x /usr/bin/fastfetch ] && fastfetch
