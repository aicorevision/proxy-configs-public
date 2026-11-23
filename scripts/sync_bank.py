"""Refresh the Surge and Mihomo banking rules from the upstream Quantumult X list."""
from pathlib import Path
from urllib.request import urlopen

SOURCE = "https://raw.githubusercontent.com/yeahwu/Rules-For-Quantumult-X/main/Rules/Services/Bank.list"
ROOT = Path(__file__).resolve().parents[1]
TYPES = {"HOST": "DOMAIN", "HOST-SUFFIX": "DOMAIN-SUFFIX"}


def convert(source):
    rules = []
    for number, text in enumerate(source.splitlines(), 1):
        line = text.strip()
        if not line or line.startswith(("#", ";", "//")):
            continue
        fields = [field.strip() for field in line.split(",")]
        if len(fields) != 3 or fields[0] not in TYPES or fields[2] != "Bank":
            raise ValueError(f"Unrecognized Bank rule on line {number}")
        rule = f"{TYPES[fields[0]]},{fields[1]}"
        if rule not in rules:
            rules.append(rule)
    if not rules:
        raise ValueError("Upstream returned an empty list")
    return rules


if __name__ == "__main__":
    with urlopen(SOURCE, timeout=30) as response:
        rules = convert(response.read().decode("utf-8-sig"))
    header = f"# Source: {SOURCE}\n"
    (ROOT / "Surge/rules/Bank.list").write_text(header + "\n".join(rules) + "\n")
    (ROOT / "Clash/rules/Bank.yaml").write_text(
        header + "payload:\n" + "".join(f"- {rule}\n" for rule in rules)
    )
    print(f"Updated {len(rules)} banking rules for both clients")
