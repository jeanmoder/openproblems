#!/usr/bin/env python3
# runs on the machine, as root: takes KEY=value lines on standard input and sets them in /etc/openproblems.env, replacing any line that
# already sets the same key. only the keys named as arguments are accepted. it prints the names it set and never a value.
import os, sys

allowed, path = set(sys.argv[1:]), '/etc/openproblems.env'
new = {}
for line in sys.stdin:
    key, eq, value = line.rstrip('\n').partition('=')
    if eq and key in allowed and value: new[key] = value
if new:
    kept = [l for l in open(path, encoding='utf-8').read().splitlines() if l.partition('=')[0] not in new]
    fd = os.open(path + '.new', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.write(fd, ('\n'.join(kept + [k + '=' + v for k, v in new.items()]) + '\n').encode()); os.close(fd)
    os.replace(path + '.new', path)
print('set on the machine: ' + (', '.join(sorted(new)) or 'nothing'))
