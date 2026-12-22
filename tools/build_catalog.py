#!/usr/bin/env python3
"""Build catalog.json and the index pages from the header of every example.

    python3 tools/build_catalog.py           rewrite the generated files
    python3 tools/build_catalog.py --check   exit 1 if they are out of date

Every example starts with a header (a docstring or comment block):

    Title on the first line.

    Hardware: daq-100            what must be plugged in ("or" / "," between items)
    Wiring:   none               what to connect
    Features: analog-in          folder-level function(s) it uses
    Tasks:    measure-voltage    what a user wants to get done (see TASKS)
    Status:   untested (...)     optional; default is "tested"

This script is the only thing that writes catalog.json, by-task.md,
by-hardware.md and the tables in each language's README.md.  It needs only
the Python standard library.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# language folder -> (display name, file suffix, comment prefix or None for docstring)
LANGUAGES = {
    "python": ("Python", ".py", None),
}

# Feature folders, in the order they are listed.
FEATURES = {
    "quickstart": "Quick start: one short script per kind of I/O",
    "analog-in": "Analog input: measure voltages",
    "analog-out": "Analog output: generate voltages",
    "digital-io": "Digital I/O: read and drive logic lines",
    "relay": "Relays: switch and route signals",
    "device": "Device: identity, health, calibration",
    "accessories": "Accessories: 1-Wire ID chips and plug-in pods",
    "combined": "Combined: several functions working together",
    "raw-protocol": "Raw protocol: talk to a module without a driver",
}

TASKS = {
    "first-steps": "Take my first steps",
    "measure-voltage": "Measure a voltage",
    "log-data": "Log data to a file",
    "tune-measurement": "Choose sample rate, filtering and noise",
    "generate-voltage": "Generate a voltage",
    "control-digital": "Drive digital lines",
    "read-digital": "Read digital lines",
    "match-logic-levels": "Work with 1.8 V, 3.3 V or 5 V logic",
    "switch-signals": "Switch or route signals with relays",
    "check-hardware": "Check that my hardware is working",
    "self-test": "Run a loopback self-test",
    "calibrate": "Read or adjust calibration",
    "identify-accessory": "Identify a plugged-in accessory",
    "understand-protocol": "Understand the wire protocol",
    "port-to-another-language": "Write a driver in another language",
}

HARDWARE = {
    "daq-100": "DAQ-100",
    "rly-100": "RLY-100",
    "pod": "DAQ-100 pod",
}

FIELD = re.compile(r"^(Hardware|Wiring|Features|Tasks|Status):\s*(.*)$")


def header_lines(path, comment):
    text = path.read_text()
    if comment is None:
        m = re.match(r'\s*(?:#!.*\n)?\s*"""(.*?)"""', text, re.S)
        return m.group(1).splitlines() if m else []
    lines = []
    for line in text.splitlines():
        if not line.startswith(comment):
            break
        lines.append(line[len(comment):].lstrip(" "))
    return lines


def parse(path, lang, comment):
    lines = header_lines(path, comment)
    rel = path.relative_to(ROOT / lang)
    entry = {
        "language": lang,
        "path": f"{lang}/{rel.as_posix()}",
        "name": rel.with_suffix("").as_posix(),
        "folder": rel.parts[0],
        "title": lines[0].strip().rstrip(".") if lines else "",
        "status": "tested",
    }
    for line in lines:
        m = FIELD.match(line.strip())
        if m:
            entry[m.group(1).lower()] = m.group(2).strip()
    problems = []
    for key in ("title", "hardware", "wiring", "features", "tasks"):
        if not entry.get(key):
            problems.append(f"{entry['path']}: missing {key}")
    entry["hardware_any_of"] = "or" in entry.get("hardware", "").split()
    for key, known in (("hardware", HARDWARE), ("features", FEATURES), ("tasks", TASKS)):
        items = [x for x in re.split(r"[,\s]+|\bor\b", entry.get(key, "")) if x and x != "or"]
        entry[key] = items
        problems += [f"{entry['path']}: unknown value '{x}' in {key.capitalize()}"
                     for x in items if x not in known]
    if entry["folder"] not in FEATURES:
        problems.append(f"{entry['path']}: folder '{entry['folder']}' is not a known feature folder")
    return entry, problems


def collect():
    examples, problems = [], []
    for lang, (_, suffix, comment) in LANGUAGES.items():
        for folder in FEATURES:
            for path in sorted((ROOT / lang / folder).glob(f"*{suffix}")):
                entry, p = parse(path, lang, comment)
                examples.append(entry)
                problems += p
    return examples, problems


def hardware_text(e):
    return (" or " if e["hardware_any_of"] else " + ").join(HARDWARE.get(h, h) for h in e["hardware"])


def row(e, base):
    """One table row.  `base` is the folder the page lives in, for relative links."""
    link = e["path"] if base == "" else e["path"][len(base) + 1:]
    note = "" if e["status"] == "tested" else f" *({e['status']})*"
    return f"| [{e['name']}]({link}) | {e['title']}{note} | {hardware_text(e)} | {e['wiring']} |"


TABLE_HEAD = "| Example | What it does | Hardware | Wiring |\n|---|---|---|---|"
GENERATED = "<!-- Generated by tools/build_catalog.py. Do not edit by hand. -->"


def planned_rows(planned, pick):
    rows = [f"| {p['path']} | {p['title']} | {p['waiting_on']} |" for p in planned if pick(p)]
    return ["", "Planned:", "", "| Example | What it will do | Waiting on |", "|---|---|---|"] + rows if rows else []


def by_task(examples, planned):
    out = [GENERATED, "# Examples by task", "",
           "Find what you want to do, then open the example. Paths start with the language folder."]
    for task, title in TASKS.items():
        rows = [row(e, "") for e in examples if task in e["tasks"]]
        extra = planned_rows(planned, lambda p: task in p["tasks"])
        if rows or extra:
            out += ["", f"## {title}", "", f"`{task}`", ""]
            out += [TABLE_HEAD] + rows if rows else ["No working example yet."]
            out += extra
    return "\n".join(out) + "\n"


def by_hardware(examples, planned):
    out = [GENERATED, "# Examples by hardware", "", "Find what you have plugged in."]
    groups = [
        ("DAQ-100 alone, nothing wired", lambda e: "daq-100" in e["hardware"] and "pod" not in e["hardware"]
         and (e["hardware_any_of"] or "rly-100" not in e["hardware"])),
        ("DAQ-100 with the pod", lambda e: "pod" in e["hardware"]),
        ("RLY-100", lambda e: "rly-100" in e["hardware"]),
    ]
    for title, pick in groups:
        rows = [row(e, "") for e in examples if pick(e)]
        plan = planned_rows(planned, lambda p: pick(dict(p, hardware_any_of=False)))
        out += ["", f"## {title}", ""]
        out += [TABLE_HEAD] + rows if rows else ["No working example yet."]
        out += plan
    return "\n".join(out) + "\n"


def language_tables(examples, planned, lang):
    out = [GENERATED]
    for folder, title in FEATURES.items():
        rows = [row(e, lang) for e in examples if e["language"] == lang and e["folder"] == folder]
        plan = planned_rows(planned, lambda p: p["path"].split("/")[0] == folder)
        if rows or plan:
            out += ["", f"### {title}", ""]
            out += [TABLE_HEAD] + rows if rows else ["No working example yet."]
            out += plan
    return "\n".join(out) + "\n"


def splice(path, generated):
    """Replace the text between the index markers in a README."""
    begin, end = "<!-- examples:begin -->", "<!-- examples:end -->"
    text = path.read_text()
    if begin not in text or end not in text:
        raise SystemExit(f"{path}: missing {begin} / {end} markers")
    head, rest = text.split(begin, 1)
    return f"{head}{begin}\n{generated}{end}{rest.split(end, 1)[1]}"


def main():
    check = "--check" in sys.argv
    examples, problems = collect()
    planned = json.loads((ROOT / "tools" / "planned.json").read_text())
    done = {e["name"] for e in examples}
    problems += [f"tools/planned.json: {p['path']} now exists; remove it from the planned list"
                 for p in planned if p["path"] in done]
    if problems:
        print("\n".join(problems))
        return 1
    catalog = {
        "about": "Generated by tools/build_catalog.py from the header of each example. Do not edit.",
        "features": FEATURES,
        "tasks": TASKS,
        "hardware": HARDWARE,
        "examples": examples,
        "planned": planned,
    }
    outputs = {
        ROOT / "catalog.json": json.dumps(catalog, indent=2) + "\n",
        ROOT / "by-task.md": by_task(examples, planned),
        ROOT / "by-hardware.md": by_hardware(examples, planned),
    }
    for lang in LANGUAGES:
        readme = ROOT / lang / "README.md"
        outputs[readme] = splice(readme, language_tables(examples, planned, lang))
    stale = [p for p, text in outputs.items() if not p.exists() or p.read_text() != text]
    if check:
        for p in stale:
            print(f"out of date: {p.relative_to(ROOT)}  (run tools/build_catalog.py)")
        return 1 if stale else 0
    for p in stale:
        p.write_text(outputs[p])
        print(f"wrote {p.relative_to(ROOT)}")
    print(f"{len(examples)} examples, {len(planned)} planned")
    return 0


if __name__ == "__main__":
    sys.exit(main())
