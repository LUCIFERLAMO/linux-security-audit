"""Read-only snapshot of the local Linux host, with independent checks."""
import os
import shutil
import subprocess
from pathlib import Path


def run(*args):
    return subprocess.run(
        args, check=True, capture_output=True, text=True, errors="replace",
        timeout=15, env={**os.environ, "LC_ALL": "C"}
    ).stdout.strip()


def cpu():
    for line in run("lscpu").splitlines():
        key, _, value = line.partition(":")
        if key.strip() == "Model name":
            return value.strip()
    return os.uname().machine


def ram():
    for line in run("free", "-h").splitlines():
        if line.startswith("Mem:"):
            total, used, free = line.split()[1:4]
            return f"Total RAM: {total}   Used RAM: {used}   Free RAM: {free}"
    raise ValueError("No memory row")


def disk():
    total, used, free = shutil.disk_usage("/")
    return f"{used / 2**30:.1f} GiB used of {total / 2**30:.1f} GiB, {free / 2**30:.1f} GiB available"


def accounts():
    rows = []
    for line in Path("/etc/passwd").read_text(errors="replace").splitlines():
        fields = line.split(":")
        if len(fields) == 7:
            rows.append(f"{fields[0]}  {fields[5]}  {fields[6]}")
    return "\n".join(rows)


def nameservers(text):
    servers = []
    for line in text.splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[0] == "nameserver":
            servers.append(fields[1])
    return "\n".join(servers)


def listeners(text):
    rows = []
    counts = {"tcp": 0, "udp": 0}
    for line in text.splitlines():
        fields = line.split()
        if len(fields) < 5 or fields[0] not in counts:
            continue
        proto, state = fields[:2]
        if (proto, state) in {("tcp", "LISTEN"), ("udp", "UNCONN")}:
            counts[proto] += 1
            rows.append(f"{proto.upper()}  {fields[4]}")
    rows.extend(f"Total {key.upper()}: {value}" for key, value in counts.items())
    return "\n".join(rows)


def logs():
    text = run("journalctl", "--no-pager", "-q", "-n", "1000", "-o", "short")
    if not text or text == "-- No entries --":
        return "No journal entries visible to this user."
    lines = text.lower().splitlines()
    terms = ("failed password", "authentication failure", "permission denied",
             "sudo", "ssh", "error", "warning")
    return "\n".join(f"{term}: {sum(term in line for line in lines)}" for term in terms)


def generate_report():
    checks = [
        ("CPU model", cpu),
        ("Memory", ram),
        ("Root filesystem", disk),
        ("Disk partitions", lambda: run("lsblk", "-o", "NAME,SIZE,TYPE,MOUNTPOINT")),
        ("User accounts (name, home, shell)", accounts),
        ("Network addresses", lambda: run("ip", "-brief", "address")),
        ("IPv4 default routes", lambda: run("ip", "-4", "route", "show", "default")),
        ("IPv6 default routes", lambda: run("ip", "-6", "route", "show", "default")),
        ("DNS servers", lambda: nameservers(Path("/etc/resolv.conf").read_text())),
        ("Listening ports", lambda: listeners(run("ss", "-H", "-tuln"))),
        ("Security logs (keyword counts, last 1000 visible entries)", logs),
    ]
    print("LINUX SECURITY AUDIT")
    for title, check in checks:
        print(f"\n--- {title} ---")
        try:
            print(check() or "None reported")
        except (OSError, subprocess.SubprocessError, ValueError) as error:
            print(f"Unavailable: {error}")
    print("\nAUDIT COMPLETE")


if __name__ == "__main__":
    generate_report()
