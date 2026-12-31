"""Analyse Active Directory account lockouts, from a CSV.

Usage: python3 main.py sample-lockouts.csv
The CSV holds: username, lockout_time, workstation, failed_attempts
(lockout_time as YYYY-MM-DD HH:MM). Users with 3 or more lockouts
are listed as repeat offenders, with their total failed attempts
and the workstations the lockouts came from. The report also shows
lockouts per user and per workstation, most first, and the total
failed logon attempts. Rows with an unreadable time or attempt
count are reported and skipped.
"""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime

REPEAT_THRESHOLD = 3
TIME_FORMAT = "%Y-%m-%d %H:%M"


def load_lockouts(path):
    lockouts = []
    skipped = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                when = datetime.strptime(row["lockout_time"].strip(),
                                         TIME_FORMAT)
                attempts = int(row["failed_attempts"])
            except (KeyError, TypeError, ValueError):
                skipped += 1
                continue
            lockouts.append({
                "username": row["username"].strip(),
                "time": when,
                "workstation": row["workstation"].strip(),
                "attempts": attempts,
            })
    return lockouts, skipped


def repeat_offenders(lockouts):
    per_user = defaultdict(list)
    for lockout in lockouts:
        per_user[lockout["username"]].append(lockout)
    offenders = []
    for username, rows in per_user.items():
        if len(rows) >= REPEAT_THRESHOLD:
            offenders.append({
                "username": username,
                "count": len(rows),
                "attempts": sum(r["attempts"] for r in rows),
                "workstations": sorted({r["workstation"] for r in rows}),
            })
    offenders.sort(key=lambda o: (-o["count"], o["username"]))
    return offenders


def ranked(counter):
    return sorted(counter.items(), key=lambda item: (-item[1], item[0]))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="lockouts CSV file")
    args = parser.parse_args(argv)
    lockouts, skipped = load_lockouts(args.path)
    users = {l["username"] for l in lockouts}
    total_attempts = sum(l["attempts"] for l in lockouts)
    print(f"Account lockout analysis: {len(lockouts)} lockouts, "
          f"{len(users)} users, {total_attempts} failed attempts")
    offenders = repeat_offenders(lockouts)
    print(f"Repeat offenders ({REPEAT_THRESHOLD} or more lockouts):")
    if not offenders:
        print("  none")
    for offender in offenders:
        stations = ", ".join(offender["workstations"])
        print(f"  {offender['username']}: {offender['count']} lockouts, "
              f"{offender['attempts']} failed attempts, "
              f"workstations: {stations}")
    print("Lockouts per user:")
    for username, count in ranked(Counter(l["username"] for l in lockouts)):
        print(f"  {username}: {count}")
    print("Lockouts per workstation:")
    for station, count in ranked(Counter(l["workstation"]
                                         for l in lockouts)):
        print(f"  {station}: {count}")
    if skipped:
        print(f"Skipped {skipped} row(s) with an unreadable time or "
              "attempt count.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
