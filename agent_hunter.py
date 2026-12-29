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

with open("samples/access.log") as f:
    for line in f:
        match = re.search(LINE, line.strip())
        if not match:
            continue
        ip, time, request, status, agent = match.groups()
        for tool, names in MARKERS.items():
            if any(name in agent.lower() for name in names):
                print("ALERT:", tool, "| ip:", ip, "| time:", time, "|", request, "| status:", status)
