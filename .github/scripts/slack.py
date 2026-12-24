import json
import os
import re
from datetime import datetime
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo


def new_items(state, name, current):
    current = set(current)
    new = current.difference(state.get(name, []))
    state[name] = sorted(current)
    return new


def new_findings(state, name, current):
    previous = state.get(name, {})
    state[name] = {key: item["severity"] for key, item in current.items()}
    return [
        item for key, item in current.items()
        if key not in previous or (previous[key] == "HIGH" and item["severity"] == "CRITICAL")
    ]


def plain(value, limit=80):
    text = " ".join(value.split()).replace("|", "–").replace("`", "'")
    if len(text) > limit:
        text = text[:limit - 1] + "…"
    return escape(text, quote=False)


def detail(item):
    icon = ":red_circle:" if item["severity"] == "CRITICAL" else ":large_orange_circle:"
    if "resource" in item:
        label = f"{icon} {item['severity']} · `{plain(item['id'])}`"
        return f"{label} · `{plain(item['resource'])}` in `{plain(item['target'])}`"
    installed = re.sub(r"^v(?=\d)", "", item["installed"] or "unknown")
    fixed = f"`{plain(item['fixed'])}`" if item["fixed"] else "No fix listed"
    return (
        f"{icon} *{item['severity']} · {plain(item['id'])}*\n"
        f"*Provider:* `{plain(item['provider'])}`\n"
        f"*Package:* `{plain(item['package'])}`\n"
        f"*Version:* `{plain(installed)}` → {fixed}"
    )


def severity_counts(items):
    counts = []
    for severity in ("CRITICAL", "HIGH"):
        count = sum(item["severity"] == severity for item in items)
        if count:
            counts.append(f"{count} {severity}")
    return ", ".join(counts)


def provider_sections(items):
    groups = {}
    for item in items:
        groups.setdefault(item["provider"], []).append(item)

    names = {"aws": "AWS", "github": "GitHub"}
    sections = [(names.get(name, plain(name)), group) for name, group in sorted(groups.items())]
    if len(sections) > 1:
        yield " · ".join(f"{title} ({len(group)})" for title, group in sections)
    for title, group in sections:
        yield f"\n*{title} · {severity_counts(group)}*"
        yield "\n\n".join(detail(item) for item in group[:5])
        if len(group) > 5:
            yield f"+{len(group) - 5} more for {title} in the run log"


def security(state, reports):
    lines = []
    if reports.get("GITLEAKS"):
        leaks = new_items(state, "GITLEAKS", json.loads(reports["GITLEAKS"]))
        if leaks:
            lines.append(f"Gitleaks detected potential secrets ({len(leaks)} new).")

    for source, label in (("TERRAFORM", "Terraform configuration"), ("PROVIDERS", "Terraform providers")):
        # Missing output means the scan failed or was skipped. Only an empty report clears it.
        if not reports.get(source):
            continue
        new = new_findings(state, source, json.loads(reports[source]))
        if not new:
            continue
        new.sort(key=lambda item: (item["severity"], item["id"], item.get("package", "")))
        lines.append(f"*{label} · {severity_counts(new)} new or escalated*")
        if source == "PROVIDERS":
            lines.extend(provider_sections(new))
            continue
        lines.extend(detail(item) for item in new[:5])
        if len(new) > 5:
            lines.append(f"+{len(new) - 5} more in the run log")
    return lines


def pr_links(pulls, repo, security=False):
    lines = []
    for pr in pulls[:8]:
        number = int(pr["number"])
        lines.append(f"• <{repo}/pull/{number}|#{number} {plain(pr['title'], 120)}>")
    remaining = len(pulls) - len(lines)
    if remaining:
        query = "?q=is%3Apr+is%3Aopen+label%3Asecurity" if security else ""
        label = "security update" if security else "pull request"
        if remaining > 1:
            label += "s"
        lines.append(f"<{repo}/pulls{query}|+{remaining} more {label}>")
    return lines


def renovate(state, issues, repo, digest_date):
    regular, urgent = [], []
    dashboard = None
    pending = 0
    for issue in issues:
        if "pull_request" in issue:
            labels = {label["name"] for label in issue["labels"]}
            (urgent if "security" in labels else regular).append(issue)
        elif issue["title"] == "Dependency Dashboard":
            dashboard = f"{repo}/issues/{int(issue['number'])}"
            pending = len(re.findall(r"(?m)^\s*- \[ \] <!-- approve-branch=", issue["body"] or ""))

    lines = []
    new = new_items(state, "security_prs", [pr["number"] for pr in urgent])
    if new:
        lines.append(f"*New security updates ({len(new)})*")
        lines.extend(pr_links([pr for pr in urgent if pr["number"] in new], repo, security=True))

    if digest_date and state.get("digest") != digest_date and (regular or pending):
        state["digest"] = digest_date
        lines.append("*Weekly dependency updates*")
        if regular:
            lines.append(f"Open pull requests ({len(regular)})")
            lines.extend(pr_links(regular, repo))
        if pending:
            lines.append(f"Major updates awaiting approval · {pending}")
        if dashboard:
            lines.append(f"<{dashboard}|Dependency Dashboard>")
    return lines, bool(new)


def main():
    temp = Path(os.environ["RUNNER_TEMP"])
    snapshot = temp / "slack-state.json"
    state = json.loads(snapshot.read_text()) if snapshot.exists() else {}
    ref = os.environ["GITHUB_REF"]
    run = int(os.environ["GITHUB_RUN_NUMBER"])
    # A new PR can inherit a main snapshot created after the PR run started.
    if state.get("ref") == ref and run < state["run"]:
        return
    state.update(ref=ref, run=run)

    name = os.environ["GITHUB_REPOSITORY"]
    repo = f"{os.environ['GITHUB_SERVER_URL']}/{name}"
    workflow = os.environ["GITHUB_WORKFLOW"]
    lines = security(state, os.environ)
    if os.environ["FAILED"] == "true":
        lines.append(f"{workflow} run failed.")

    urgent = bool(lines)
    issues = temp / "issues.json"
    if issues.exists():
        today = datetime.now(ZoneInfo("Europe/Kyiv")).date()
        monday = os.environ["GITHUB_EVENT_NAME"] == "schedule" and today.weekday() == 0
        items = [issue for page in json.loads(issues.read_text()) for issue in page]
        updates, has_security_pr = renovate(state, items, repo, today.isoformat() if monday else None)
        urgent |= has_security_pr
        lines.extend(updates)

    snapshot.write_text(json.dumps(state))
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        print("save=true", file=output)
        if not lines:
            return
        print("send=true", file=output)

    icon = ":rotating_light:" if urgent else ":package:"
    lines.insert(0, f"{icon} *{name} · {workflow}*")
    links = [f"<{repo}/actions/runs/{os.environ['GITHUB_RUN_ID']}|Open run>"]
    if number := os.environ.get("PR_NUMBER"):
        links.append(f"<{repo}/pull/{int(number)}|PR #{number}>")
    lines.append(" · ".join(links))
    payload = {"text": "\n".join(lines), "unfurl_links": False, "unfurl_media": False}
    (temp / "slack.json").write_text(json.dumps(payload))


if __name__ == "__main__":
    main()
