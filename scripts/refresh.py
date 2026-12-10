"""Replay a fictional feed; no network access or private inputs."""
import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBSERVATIONS = {"no_response_as_of", "follow_up_sent"}
STAGES = {"applied", "acknowledged", "assessment", "interview_scheduled",
          "interview_completed", "offer_received", "offer_accepted", "offer_declined",
          "rejected", "withdrawn"}
TERMINAL = {"offer_accepted", "offer_declined", "rejected", "withdrawn"}
BOARD_KEYS = {"open", "explicit_closed", "unverified"}


def load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def application_stages(history):
    if history.get("schema_version") != 1:
        raise ValueError("Unknown history schema")
    output = {}
    for item in history["applications"]:
        key = item["application_id"]
        if key in output:
            raise ValueError("Duplicate application ID")
        events = item["events"]
        if not events or events[0]["type"] != "applied":
            raise ValueError("Application must start with an applied event")
        seen = set()
        prior_date = None
        stage = None
        for event in events:
            ident, kind = event["event_id"], event["type"]
            stamp = date.fromisoformat(event["date"])
            if stamp.isoformat() != event["date"] or (prior_date and stamp < prior_date):
                raise ValueError("Expected sorted YYYY-MM-DD events")
            if ident in seen or (kind == "applied" and stage is not None):
                raise ValueError("Duplicate event ID or repeated submission")
            if kind not in STAGES | OBSERVATIONS or stage in TERMINAL:
                raise ValueError("Unknown event or event after a terminal stage")
            if kind in {"offer_accepted", "offer_declined"} and stage != "offer_received":
                raise ValueError("An offer must be recorded before it can be accepted/declined")
            if kind in STAGES:
                stage = kind
            seen.add(ident)
            prior_date = stamp
        output[key] = {
            "posting_id": item["posting"]["posting_id"], "stage": stage,
            "date_applied": events[0]["date"], "last_event": events[-1]["type"],
        }
    return output


def replay(scenario, history, day):
    days = scenario["days"]
    pages = scenario["posting_pages"]
    if scenario.get("fictional") is not True or not 0 <= day < len(days):
        raise ValueError("Expected a fictional scenario and a valid simulation day")
    for state in days:
        if set(state) != BOARD_KEYS:
            raise ValueError("Unexpected observation type")
        ids = [ident for key in BOARD_KEYS for ident in state[key]]
        if len(ids) != len(set(ids)) or not set(ids) <= pages.keys():
            raise ValueError("Duplicate or unknown posting in the simulated feed")
    state = days[day]
    seen_open = {ident for old in days[:day] for ident in old["open"]}
    closed_through_today = {ident for old in days[:day+1] for ident in old["explicit_closed"]}
    implicitly_missing = seen_open - set(state["open"]) - closed_through_today
    stages = application_stages(history)
    if not {v["posting_id"] for v in stages.values()} <= pages.keys():
        raise ValueError("Application references an unknown posting")
    return {
        "fictional": True, "scenario_day": day, "posting_pages": pages,
        "new": sorted(set(state["open"]) - seen_open),
        "open": sorted(state["open"]), "explicit_closed": sorted(state["explicit_closed"]),
        "unverified": sorted(set(state["unverified"]) | implicitly_missing),
        "applications": stages,
    }


def render(report):
    base = "https://github.com/nikbearbrown/xiong-diljit-bear-brown/blob/main/"
    def posting(ident):
        return f"[{ident.upper()}]({base}{report['posting_pages'][ident]})"
    lines = ["# Fictional daily refresh", "",
             "> Synthetic data only. These are not current jobs or real applications.", "",
             f"Scenario day: **{report['scenario_day']}**", ""]
    for key, label in [("new", "New this scenario day"), ("open", "Listed"),
                       ("explicit_closed", "Explicitly closed"), ("unverified", "Unverified, not closed")]:
        ids = report[key]
        lines.append(f"- **{label} ({len(ids)}):** " + (", ".join(map(posting, ids)) if ids else "None"))
    lines.extend(["", "## Application stages (separate from posting status)", ""])
    for item in report["applications"].values():
        lines.append(f"- {posting(item['posting_id'])}: {item['stage'].replace('_', ' ')} (applied {item['date_applied']}).")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scenario-day", type=int)
    p.add_argument("--output", type=Path, default=ROOT / "out")
    args = p.parse_args()
    scenario = load("tests/fixtures/scenario.json")
    day = args.scenario_day
    if day is None:
        anchor = date.fromisoformat(scenario["anchor_utc"])
        day = (datetime.now(timezone.utc).date() - anchor).days % len(scenario["days"])
    report = replay(scenario, load("tests/fixtures/history.example.json"), day)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    text = render(report)
    (args.output / "daily-digest.md").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
