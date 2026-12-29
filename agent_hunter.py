import argparse
import re

# Tool names from Daily Dark Web's Agentic Defense Pack (MIT license)
MARKERS = {
    "ARTEX": ["artex"],
    "Cairn": ["cairn"],
    "PentAGI": ["pentagi"],
    "HexStrike": ["hexstrike"],
    "CyberStrikeAI": ["cyberstrikeai", "cyberstrike-ai"],
    "Strix": ["strix-agent", "usestrix"],
    "Hermes Agent": ["hermes-agent", "hermesagent"],
    "Agent Zero": ["agent-zero", "agentzero", "agent_zero"],
    "RedAmon": ["redamon"],
    "Xalgorix": ["xalgorix"],
    "Pentest Swarm AI": ["pentest-swarm", "pentestswarm", "pentest_swarm"],
    "CLPZ": ["clpz"],
}

LINE = r'^(\S+) .*?\[(.*?)\] "(.*?)" (\d+) .*"(.*?)"$'


BANNER = r"""
     /\
    /  \     BLACK DIAMEN AGENT HUNTER
   /    \    Catching AI attack agents in your logs
   \    /
    \  /
     \/
"""


def find_tool(agent):
    for tool, names in MARKERS.items():
        if any(name in agent.lower() for name in names):
            return tool
    return None


def hunt(path):
    hits = []
    with open(path) as f:
        for line in f:
            match = re.search(LINE, line.strip())
            if not match:
                continue
            ip, time, request, status, agent = match.groups()
            tool = find_tool(agent)
            if tool:
                hits.append({"tool": tool, "ip": ip, "time": time, "request": request, "status": status})
    return hits


def main():
    parser = argparse.ArgumentParser(description="Black Diamen Agent Hunter: catch AI attack agents in a web server access log.")
    parser.add_argument("logfile", help="path to the access.log file")
    args = parser.parse_args()

    print(BANNER)
    hits = hunt(args.logfile)

    for h in hits:
        print("INTRUDER DETECTED |", h["tool"], "| ip:", h["ip"], "| time:", h["time"], "|", h["request"], "| status:", h["status"])

    per_tool = {}
    per_ip = {}
    for h in hits:
        per_tool[h["tool"]] = per_tool.get(h["tool"], 0) + 1
        per_ip[h["ip"]] = per_ip.get(h["ip"], 0) + 1

    print()
    print("Hits per tool:")
    for tool, count in per_tool.items():
        print(tool, "|", count)

    print()
    print("Hits per IP:")
    for ip, count in per_ip.items():
        print(ip, "|", count)

    print()
    print("Total:", len(hits), "AI agent intrusions caught")


if __name__ == "__main__":
    main()
