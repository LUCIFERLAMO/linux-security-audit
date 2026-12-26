# Linux Security Audit

Print a read-only snapshot of the local Linux host. Run from this directory with Python 3.8+ as a regular user.

```sh
python3 Security_report.py
python3 -m unittest -v
```

The report covers CPU, memory, root disk usage, partitions, local accounts, IP addresses, default routes, DNS resolver entries, listening TCP and unconnected UDP sockets. The last section counts lines containing specific keywords among the most recent 1,000 visible journal entries. These counts can overlap and are not a verdict on host security.

Uses lscpu, free, lsblk, ip, ss and journalctl. On Debian these come from util-linux, procps, iproute2 and systemd. Missing tools and restricted access can produce partial results. Check for "Unavailable" and visibility notices, especially in containers. Treat the report as private because it includes account and network details.
