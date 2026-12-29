# Failed Login Analyzer

![tests](https://github.com/atomicdrew12/failed-login-analyzer/actions/workflows/tests.yml/badge.svg)

A beginner-friendly Python command-line tool that reads Linux `auth.log` files and flags suspicious login activity: brute-force attempts and the dangerous "many failures, then a success" pattern.

## What & Why

Every internet-facing Linux server gets hammered by automated SSH login attempts. The evidence sits in `/var/log/auth.log`, but reading thousands of lines by hand is slow and error-prone. **Failed Login Analyzer** parses those logs, tallies failed logins by IP address and username, and highlights the sources that look like attacks, so a defender can quickly decide what to block or investigate. I built it as a hands-on defensive security project to practice Python while learning how real-world authentication attacks show up in logs.

**Status:** v1 is complete. It uses only the Python standard library, so there is nothing extra to install.

## Features

- [x] **Parse auth.log entries.** Extract the timestamp, username, source IP, and success/failure from `Failed` and `Accepted` sshd login lines, including failed attempts for invalid users *(Milestone 1)*
- [x] **Count and flag brute force.** Tally failures per IP and per username across the whole log; flag IPs that reach a configurable threshold, 5 by default *(Milestone 2)*
- [x] **Spot fail-then-succeed.** Flag a successful login from an IP that previously had 3 or more failed logins, a possible compromised password *(Milestone 3)*
- [x] **Reports.** Terminal summary plus CSV and JSON export *(Milestone 4)*
- [x] **A real CLI tool.** `argparse` options, `unittest` test suite, GitHub Actions CI *(Milestone 5)*

The parser reads lines containing `Failed` or `Accepted` with `password` or `publickey`, and skips unrelated lines and standalone `Invalid user` lines. Counts cover the entire file in the order the lines appear.

## Usage

Run these commands from the project folder.

Analyze the sample log with the default threshold of 5 failed logins:

```bash
python3 analyzer.py samples/auth.log
```

Use a custom threshold to flag IPs with 3 or more failed logins:

```bash
python3 analyzer.py samples/auth.log --threshold 3
```

Every run prints the results and writes two files to the current directory, overwriting any previous versions:

- `report.csv`: each IP's failure count and whether it was flagged for possible brute force
- `report.json`: failure counts per IP and per username, brute-force IPs, and fail-then-succeed findings

Actual output from `python3 analyzer.py samples/auth.log`:

```text
Failed logins per IP:
203.0.113.45 | 12 failures | ALERT: possible brute force
198.51.100.77 | 6 failures | ALERT: possible brute force
198.51.100.23 | 6 failures | ALERT: possible brute force
192.0.2.25 | 1 failures

Failed logins per username:
root | 8 failures
admin | 4 failures
test | 1 failures
oracle | 1 failures
guest | 1 failures
ubuntu | 1 failures
postgres | 1 failures
ftpuser | 1 failures
deploy | 6 failures
bob | 1 failures

Fail-then-succeed check:
CRITICAL: 198.51.100.23 got in as deploy at Sep 30 08:40:46 after 6 failures

Saved report.csv and report.json
```

## Testing

Run the 5 tests from the project folder:

```bash
python3 -m unittest -v
```

[GitHub Actions](.github/workflows/tests.yml) runs these tests automatically on every push and pull request.

## Project Structure

```text
failed-login-analyzer/
├── analyzer.py              # Main CLI script
├── samples/
│   └── auth.log             # Synthetic sample log for testing/demo
├── tests/
│   └── test_analyzer.py     # unittest tests using the sample log
├── report.csv               # Sample CSV report
├── report.json              # Sample JSON report
├── .github/
│   └── workflows/
│       └── tests.yml        # GitHub Actions CI
├── README.md
└── LICENSE
```

Optional stretch ideas, such as Windows event log support, IP geolocation, and live tail mode, are tracked in [Issues](../../issues).

## Sample Data & Responsible Use

- The file `samples/auth.log` is **entirely synthetic**. It was written by hand for testing. All IP addresses come from the reserved documentation ranges (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`, per RFC 5737) and do not belong to real hosts.
- This is a **defensive** tool. Only analyze logs from systems you own or are authorized to administer.

## What I Learned

- Using regular expressions to pull login details out of log files
- Using dictionaries to count failures by IP address and username
- Using `argparse` to let the user choose a log file and a threshold
- Saving results to CSV and JSON files
- Writing tests with `unittest` and running them automatically with GitHub Actions CI

## License

Released under the [MIT License](LICENSE).

## Bonus tool: AI attack agent hunter

`agent_hunter.py` reads a web server access log and flags visits from 12 known AI attack agent frameworks (ARTEX, Cairn, PentAGI, HexStrike, CyberStrikeAI, Strix, Hermes Agent, Agent Zero, RedAmon, Xalgorix, Pentest Swarm AI, CLPZ). It checks each request's user agent for the tool names.

Run it with: `python3 agent_hunter.py samples/access.log`

It prints one alert per matching request, then hits per tool, hits per IP, and a total.

The tool names come from Daily Dark Web's free, MIT-licensed [Agentic Defense Pack](https://huggingface.co/DailyDarkWeb/agentic-defense-pack). A match is a clue, not proof: an attacker can change their user agent, and a harmless tool might share a name.
