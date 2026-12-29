import argparse
import csv
import json
import re

PATTERN = r"(Failed|Accepted) (password|publickey) for (invalid user )?(\S+) from (\S+)"


def parse_log(path):
    events = []
    with open(path) as f:
        for line in f:
            match = re.search(PATTERN, line)
            if match:
                events.append({
                    "time": line[:15],
                    "result": match.group(1),
                    "user": match.group(4),
                    "ip": match.group(5),
                })
    return events


def count_failures(events, key):
    counts = {}
    for e in events:
        if e["result"] == "Failed":
            counts[e[key]] = counts.get(e[key], 0) + 1
    return counts


def find_fail_then_succeed(events, min_fails):
    alerts = []
    seen = {}
    for e in events:
        if e["result"] == "Failed":
            seen[e["ip"]] = seen.get(e["ip"], 0) + 1
        elif seen.get(e["ip"], 0) >= min_fails:
            alerts.append({"ip": e["ip"], "user": e["user"], "time": e["time"], "failures": seen[e["ip"]]})
    return alerts


def main():
    parser = argparse.ArgumentParser(description="Flag brute-force logins in a Linux auth log.")
    parser.add_argument("logfile", help="path to the auth.log file")
    parser.add_argument("--threshold", type=int, default=5, help="failures before an IP is flagged (default 5)")
    args = parser.parse_args()

    events = parse_log(args.logfile)
    ip_fails = count_failures(events, "ip")
    user_fails = count_failures(events, "user")
    breakins = find_fail_then_succeed(events, 3)

    print("Failed logins per IP:")
    for ip, count in ip_fails.items():
        flag = " | ALERT: possible brute force" if count >= args.threshold else ""
        print(ip, "|", count, "failures" + flag)

    print()
    print("Failed logins per username:")
    for user, count in user_fails.items():
        print(user, "|", count, "failures")

    print()
    print("Fail-then-succeed check:")
    for a in breakins:
        print("CRITICAL:", a["ip"], "got in as", a["user"], "at", a["time"], "after", a["failures"], "failures")

    with open("report.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ip", "failures", "alert"])
        for ip, count in ip_fails.items():
            writer.writerow([ip, count, count >= args.threshold])

    report = {
        "failures_per_ip": ip_fails,
        "failures_per_user": user_fails,
        "brute_force_ips": [ip for ip, c in ip_fails.items() if c >= args.threshold],
        "fail_then_succeed": breakins,
    }
    with open("report.json", "w") as f:
        json.dump(report, f, indent=2)

    print()
    print("Saved report.csv and report.json")


if __name__ == "__main__":
    main()
