import re

pattern = r"(Failed|Accepted) (password|publickey) for (invalid user )?(\S+) from (\S+)"

failures = {}

with open("samples/auth.log") as f:
    for line in f:
        match = re.search(pattern, line)
        if match and match.group(1) == "Failed":
            ip = match.group(5)
            failures[ip] = failures.get(ip, 0) + 1

print("Failed logins per IP:")
for ip, count in failures.items():
    if count >= 5:
        print(ip, "|", count, "failures | ALERT: possible brute force")
    else:
        print(ip, "|", count, "failures")

users = {}

with open("samples/auth.log") as f:
    for line in f:
        match = re.search(pattern, line)
        if match and match.group(1) == "Failed":
            user = match.group(4)
            users[user] = users.get(user, 0) + 1

print()
print("Failed logins per username:")
for user, count in users.items():
    print(user, "|", count, "failures")

seen_fails = {}

print()
print("Fail-then-succeed check:")
with open("samples/auth.log") as f:
    for line in f:
        match = re.search(pattern, line)
        if match:
            result = match.group(1)
            user = match.group(4)
            ip = match.group(5)
            if result == "Failed":
                seen_fails[ip] = seen_fails.get(ip, 0) + 1
            elif seen_fails.get(ip, 0) >= 3:
                time = line[:15]
                print("CRITICAL:", ip, "got in as", user, "at", time, "after", seen_fails[ip], "failures")

import csv
import json

with open("report.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["ip", "failures", "alert"])
    for ip, count in failures.items():
        writer.writerow([ip, count, count >= 5])

report = {
    "failures_per_ip": failures,
    "failures_per_user": users,
    "brute_force_ips": [ip for ip, count in failures.items() if count >= 5],
}

with open("report.json", "w") as f:
    json.dump(report, f, indent=2)

print()
print("Saved report.csv and report.json")
