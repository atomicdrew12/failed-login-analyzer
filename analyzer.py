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
