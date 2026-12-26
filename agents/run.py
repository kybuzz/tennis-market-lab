"""Run the research team.

Usage: python -m agents.run <data_dir> [--rounds 4] [--ideas 5] [--out results/agents]
                            [--coordinator provider:model] [--researcher ...] [--judge ...] [--challenger ...]
                            [--confirm-from ledger.json]

The coordinator sets each round's brief, the researcher proposes ideas, the judge screens them and the scorer tests
them on the seasons the agents may see.  Ideas that pass are then scored once on the held-out seasons, attacked by the
challenger, and ruled on by the judge.  Everything is written to the output folder.
"""
import argparse
import json
import os

from agents import roles
from agents.lab import DISCOVERY, HOLDOUT, MEASURES, MIN_N, Lab, check_attack, check_spec
from agents.llm import Chat

DEFAULT_MODEL = "gemini:gemini-3.5-flash-lite"
VERDICTS = ("holds", "paper only", "rejected")
MAX_ATTACKS = 4


def seen(ledger):
    """What agents may see while proposing: every idea and its result on the discovery seasons, nothing later."""
    return [{key: idea[key] for key in ("id", "round", "reason", "spec", "status", "discovery") if key in idea}
            for idea in ledger]


def show(value):
    return json.dumps(value, indent=1)


def research_round(number, ledger, lab, team, ideas):
    """One round: brief, proposals, screening, then the discovery test for whatever the judge lets through."""
    history = "Ideas so far:\n" + show(seen(ledger))
    brief = team["coordinator"].ask("coordinator", roles.COORDINATOR, f"{history}\n\n{roles.PLAN}")["brief"]
    asked = f"The coordinator's brief: {brief}\n\n{history}\n\n" + roles.PROPOSE.replace("{count}", str(ideas))
    proposals = team["researcher"].ask("researcher", roles.RESEARCHER, asked).get("ideas", [])[:ideas]

    numbered = [{"proposal": i + 1, **p} for i, p in enumerate(proposals) if isinstance(p, dict)]
    screening = f"{history}\n\nProposals:\n{show(numbered)}\n\n{roles.SCREEN}"
    decisions = {d.get("proposal"): d for d in team["judge"].ask("judge", roles.JUDGE, screening).get("decisions", [])}

    for p in numbered:
        idea = {"id": f"H{len(ledger) + 1}", "round": number, "reason": str(p.get("reason", "")), "spec": p.get("spec")}
        decision = decisions.get(p["proposal"], {})
        idea["screening"] = str(decision.get("why", "The judge gave no decision, so the idea was not tested."))
        try:
            idea["spec"] = check_spec(idea["spec"])
        except ValueError as error:
            idea["status"], idea["screening"] = "invalid", str(error)
        else:
            if any(old["spec"] == idea["spec"] and "discovery" in old for old in ledger):
                idea["status"], idea["screening"] = "screened out", "Same settings as an idea already tested."
            elif decision.get("accept") is not True:
                idea["status"] = "screened out"
            else:
                idea["discovery"] = lab.run(idea["spec"], DISCOVERY)
                idea["status"] = "passed discovery" if idea["discovery"]["passes"] else "failed discovery"
        ledger.append(idea)
    return brief


def challenge(reply, standing, lab, final=False):
    """Run the attacks in the challenger's reply.  Returns those that were refused, unless this is the last try."""
    refused = []
    for item in reply.get("attacks", []) if isinstance(reply.get("attacks"), list) else []:
        idea = standing.get(item.get("idea")) if isinstance(item, dict) else None
        if idea is None or len(idea.setdefault("attacks", [])) >= MAX_ATTACKS:
            continue
        entry = {"why": str(item.get("why", "")), "attack": item.get("attack")}
        try:
            entry["attack"] = check_attack(entry["attack"])
            entry["result"] = lab.run(idea["spec"], HOLDOUT, entry["attack"])
        except ValueError as error:
            entry["error"] = str(error)
            if not final:
                refused.append({"idea": idea["id"], **entry})
                continue
        idea["attacks"].append(entry)
    return refused


def confirm(ledger, lab, team):
    """Score survivors once on the held-out seasons, let the challenger attack them, and have the judge rule."""
    for idea in ledger:
        if idea["status"] == "passed discovery":
            idea["holdout"] = lab.run(idea["spec"], HOLDOUT)
            idea["status"] = "passed holdout" if idea["holdout"]["passes"] else "failed holdout"
    standing = {idea["id"]: idea for idea in ledger if idea["status"] == "passed holdout"}
    if not standing:
        return
    record = show([{key: idea[key] for key in ("id", "reason", "spec", "discovery", "holdout")}
                   for idea in standing.values()])
    request = f"Ideas that passed:\n{record}\n\n" + roles.ATTACK.replace("{count}", str(MAX_ATTACKS))
    refused = challenge(team["challenger"].ask("challenger", roles.CHALLENGER, request), standing, lab)
    if refused:  # one chance to restate attacks that were not written in a form the scorer accepts
        again = request + "\n\n" + roles.RETRY.replace("{errors}", show(refused))
        challenge(team["challenger"].ask("challenger", roles.CHALLENGER, again), standing, lab, final=True)

    record = show([{key: idea.get(key, []) for key in ("id", "reason", "spec", "discovery", "holdout", "attacks")}
                   for idea in standing.values()])
    reply = team["judge"].ask("judge", roles.JUDGE, f"Ideas and attacks:\n{record}\n\n{roles.RULE_ON}")
    rulings = {v.get("idea"): v for v in reply.get("verdicts", []) if isinstance(v, dict)}
    for idea in standing.values():
        ruling = rulings.get(idea["id"], {})
        verdict = ruling.get("verdict") if ruling.get("verdict") in VERDICTS else "paper only"
        results = [a["result"] for a in idea.get("attacks", []) if "result" in a]
        if verdict == "holds" and not (results and all(result["passes"] for result in results)):
            verdict = "paper only"  # the judge cannot wave through an idea that was broken or never attacked
        idea["status"], idea["ruling"] = verdict, str(ruling.get("why", "The judge gave no ruling."))


def conclude(ledger, team):
    reply = team["coordinator"].ask("coordinator", roles.COORDINATOR, f"The record:\n{show(ledger)}\n\n{roles.CONCLUDE}")
    known = {idea["id"] for idea in ledger}
    return [{"claim": str(c.get("claim", "")), "ideas": [i for i in c.get("ideas", []) if i in known]}
            for c in reply.get("conclusions", []) if isinstance(c, dict)]


def number(result, kind):
    if result is None:
        return ""
    if result["n"] == 0:
        return "nothing to score"
    scale, digits, unit = (100, 1, "%") if kind == "bet" else (1, 5, "")
    return (f"{scale * result['value']:+.{digits}f}{unit} ({scale * result['low']:+.{digits}f} to "
            f"{scale * result['high']:+.{digits}f}), n={result['n']:,}")


def settings(spec):
    """An idea's settings, leaving out those left at their defaults."""
    defaults = check_spec({"kind": spec["kind"]})
    changed = {key: value for key, value in spec.items() if key != "kind" and value != defaults[key]}
    return spec["kind"] + (": " + ", ".join(f"{key}={value:g}" if isinstance(value, float) else f"{key}={value}"
                                             for key, value in changed.items()) if changed else " (default settings)")


def report(ledger, briefs, conclusions, models):
    tested = [idea for idea in ledger if "discovery" in idea]
    passed = [idea for idea in tested if idea["discovery"]["passes"]]
    lines = [
        "# Agent run", "",
        "Written by `python -m agents.run`.  The conclusions are the coordinator's own words.  "
        "Every number in the tables comes from the scoring program.", "",
        "| Role | Model |", "|---|---|", *[f"| {role.capitalize()} | {name} |" for role, name in models.items()], "",
        f"Discovery seasons are {DISCOVERY[0]} to {DISCOVERY[1]}.  Later seasons were held out.  "
        f"An idea passes if its whole 95% interval is above zero on at least {MIN_N} matches or bets.", "",
        "## Conclusions", "",
        *[f"{i}. {c['claim']} ({', '.join(c['ideas']) or 'no ideas cited'})" for i, c in enumerate(conclusions, 1)], "",
        "## Count", "",
        f"- {len(ledger)} ideas proposed, {len(tested)} tested, {len(passed)} passed on the discovery seasons.",
        f"- If none of the {len(tested)} had any real edge, about {0.025 * len(tested):.1f} would still pass by luck.",
        f"- {sum('holdout' in i and i['holdout']['passes'] for i in ledger)} passed again on the held-out seasons, "
        f"and {sum(i['status'] == 'holds' for i in ledger)} got the verdict \"holds\".", "",
        "## Every idea", "",
        "For forecasts and blends the number is a log-loss difference, and for bets it is return per unit staked.  "
        "Each is shown with its 95% interval.", "",
        "| Idea | Round | Settings | Discovery | Held out | Outcome |", "|---|---|---|---|---|---|",
    ]
    for idea in ledger:
        kind = idea["spec"]["kind"] if idea["status"] != "invalid" else None
        lines.append(f"| {idea['id']} | {idea['round']} | {settings(idea['spec']) if kind else 'not a valid idea'} | "
                     f"{number(idea.get('discovery'), kind)} | {number(idea.get('holdout'), kind)} | {idea['status']} |")
    lines += ["", "## Reasons given before testing", ""]
    lines += [f"- **{idea['id']}** {idea['reason']}  *Judge: {idea['screening']}*" for idea in ledger]
    lines += ["", "## Briefs", "", *[f"{i}. {brief}" for i, brief in enumerate(briefs, 1)]]
    attacked = [idea for idea in ledger if "attacks" in idea or "ruling" in idea]
    if attacked:
        lines += ["", "## Attacks on the ideas that passed", ""]
    for idea in attacked:
        lines += [f"### {idea['id']}: {idea['status']}", "", idea["ruling"], "",
                  "| Attack | Why | Result on held-out seasons | Survived |", "|---|---|---|---|"]
        for a in idea.get("attacks", []):
            name = json.dumps(a["attack"])
            if "error" in a:
                lines.append(f"| `{name}` | {a['why']} | not run: {a['error']} | |")
            elif "parts" in a["result"]:
                halves = "; ".join(number(part, idea["spec"]["kind"]) for part in a["result"]["parts"])
                lines.append(f"| `{name}` | {a['why']} | {halves} | {'yes' if a['result']['passes'] else 'no'} |")
            else:
                few = a["result"]["n"] < MIN_N and (a["result"]["low"] or 0) > 0
                lines.append(f"| `{name}` | {a['why']} | {number(a['result'], idea['spec']['kind'])} | "
                             f"{'yes' if a['result']['passes'] else f'no, fewer than {MIN_N}' if few else 'no'} |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def run(lab, team, rounds=4, ideas=5, research=None):
    """`research` is the ideas and briefs of an earlier run, to repeat only the steps after proposing has ended."""
    ledger, briefs = research or ([], [])
    for round_number in range(1, rounds + 1) if research is None else ():
        briefs.append(research_round(round_number, ledger, lab, team, ideas))
    confirm(ledger, lab, team)
    return ledger, briefs, conclude(ledger, team)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("data", nargs="?", default="data")
    parser.add_argument("--rounds", type=int, default=4)
    parser.add_argument("--ideas", type=int, default=5)
    parser.add_argument("--out", default="results/agents")
    for role in ("coordinator", "researcher", "judge", "challenger"):
        parser.add_argument("--" + role, default=DEFAULT_MODEL)
    parser.add_argument("--confirm-from", metavar="LEDGER",
                        help="reuse the research rounds saved in this ledger.json and repeat only the later steps")
    args = parser.parse_args()

    log = []
    models = {role: getattr(args, role) for role in ("coordinator", "researcher", "judge", "challenger")}
    team = {role: Chat(name, log) for role, name in models.items()}
    research = None
    if args.confirm_from:
        with open(args.confirm_from) as f:
            saved = json.load(f)
        research = ([{**seen([idea])[0], "screening": idea["screening"]} for idea in saved["ideas"]], saved["briefs"])
        for idea in research[0]:
            if "discovery" in idea:
                idea["status"] = "passed discovery" if idea["discovery"]["passes"] else "failed discovery"
        with open(os.path.join(os.path.dirname(args.confirm_from), "transcript.jsonl")) as f:
            earlier = [json.loads(line) for line in f]
        stop = next((i for i, entry in enumerate(earlier) if entry["role"] == "challenger"), len(earlier))
        log.extend(earlier[:stop])  # what was said in the research rounds stays on the record

    os.makedirs(args.out, exist_ok=True)
    try:
        ledger, briefs, conclusions = run(Lab.load(args.data), team, args.rounds, args.ideas, research)
    finally:  # keep the record of what was said even if a model or the network fails part-way
        with open(os.path.join(args.out, "transcript.jsonl"), "w") as f:
            f.writelines(json.dumps(entry) + "\n" for entry in log)
    with open(os.path.join(args.out, "report.md"), "w") as f:
        f.write(report(ledger, briefs, conclusions, models))
    with open(os.path.join(args.out, "ledger.json"), "w") as f:
        json.dump({"models": models, "briefs": briefs, "ideas": ledger, "conclusions": conclusions}, f, indent=1)
    print(report(ledger, briefs, conclusions, models))


if __name__ == "__main__":
    main()
