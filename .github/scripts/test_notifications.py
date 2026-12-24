import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import findings
import slack


def scan(resource, line=1):
    return {
        "ID": "AWS-0086",
        "Severity": "HIGH",
        "CauseMetadata": {"Resource": resource, "StartLine": line},
    }


def config(*checks):
    report = {"Results": [{"Target": "main.tf", "Misconfigurations": list(checks)}]}
    return findings.trivy(findings.terraform(report))


def providers(*severities, version="6.75.0"):
    target = f"terraform-provider-aws_v{version}_x5"
    vulns = [{
        "PkgName": "golang.org/x/net",
        "VulnerabilityID": "CVE-2026-97044",
        "Severity": level,
        "InstalledVersion": "v0.63.0",
        "FixedVersion": "0.64.0",
    } for level in severities]
    result = {"Type": "gobinary", "Target": target, "Vulnerabilities": vulns}
    return findings.trivy(findings.providers({"Results": [result]}))


class FindingsTest(unittest.TestCase):
    def test_second_resource_in_same_file_and_line_shift(self):
        state = {}
        logs = scan("aws_s3_bucket.logs")
        data = scan("aws_s3_bucket.data")
        slack.new_findings(state, "TERRAFORM", config(logs))
        new = slack.new_findings(state, "TERRAFORM", config(scan("aws_s3_bucket.logs", 10), data))
        self.assertEqual([item["resource"] for item in new], ["aws_s3_bucket.data"])

    def test_missing_resource_falls_back_to_location(self):
        self.assertEqual(len(config(scan("", 3), scan("", 14))), 2)

    def test_only_failing_high_and_critical_checks(self):
        self.assertFalse(config({**scan("one"), "Status": "PASS"}, {**scan("two"), "Severity": "LOW"}))
        self.assertFalse(providers("UNKNOWN", "LOW", "MEDIUM"))

    def test_duplicate_records_keep_highest_severity(self):
        for levels in [("HIGH", "CRITICAL"), ("CRITICAL", "HIGH")]:
            self.assertEqual(providers(*levels), providers("CRITICAL"))

    def test_notify_on_new_and_escalated_but_not_on_downgrade_or_provider_upgrade(self):
        state = {}
        for severity, expected in [
            ("MEDIUM", 0), ("HIGH", 1), ("CRITICAL", 1), ("HIGH", 0), ("HIGH", 0)
        ]:
            new = slack.new_findings(state, "PROVIDERS", providers(severity))
            self.assertEqual(len(new), expected)
        self.assertFalse(slack.new_findings(state, "PROVIDERS", providers("HIGH", version="6.76.0")))

    def test_missing_report_and_reappearance_after_fix(self):
        state = {}
        report = {"PROVIDERS": json.dumps(providers("HIGH"))}
        self.assertTrue(slack.security(state, report))
        self.assertFalse(slack.security(state, {"PROVIDERS": ""}))
        self.assertFalse(slack.security(state, report))
        self.assertFalse(slack.security(state, {"PROVIDERS": "{}"}))
        self.assertTrue(slack.security(state, report))

    def test_no_leak_details_in_outputs(self):
        leak = {"Fingerprint": "commit:file:rule:1", "Secret": "redacted-example"}
        hashes = findings.gitleaks([leak, leak])
        state = {}
        report = {"GITLEAKS": json.dumps(hashes)}
        lines = slack.security(state, report)
        self.assertEqual(lines, ["Gitleaks detected potential secrets (1 new)."])
        self.assertFalse(slack.security(state, report))
        for value in leak.values():
            self.assertNotIn(value, json.dumps([hashes, state, lines]))

    def test_critical_first_and_explicit_overflow(self):
        checks = [scan(f"bucket.{n}") for n in range(6)]
        checks.append({**scan("bucket.urgent"), "Severity": "CRITICAL"})
        lines = slack.security({}, {"TERRAFORM": json.dumps(config(*checks))})
        self.assertIn("1 CRITICAL, 6 HIGH", lines[0])
        self.assertIn("bucket.urgent", lines[1])
        self.assertIn("main.tf", lines[1])
        self.assertIn("+2 more", lines[-1])


class RenovateTest(unittest.TestCase):
    def test_nine_security_prs_are_accounted_for_once(self):
        state = {}
        pulls = [
            {"number": n, "title": "<!channel> | test", "labels": [{"name": "security"}], "pull_request": {}}
            for n in range(1, 10)
        ]
        lines, urgent = slack.renovate(state, pulls, "repo", None)
        self.assertTrue(urgent)
        self.assertIn("updates (9)", lines[0])
        self.assertIn("+1 more security update", lines[-1])
        self.assertIn("label%3Asecurity", lines[-1])
        self.assertNotIn("<!channel>", str(lines))
        self.assertEqual(slack.renovate(state, pulls, "repo", None), ([], False))

    def test_digest_once_with_major_approvals(self):
        state = {}
        issues = [
            {"number": 10, "title": "Update", "labels": [], "pull_request": {}},
            {"number": 9, "title": "Dependency Dashboard",
             "body": "- [ ] <!-- approve-branch=x -->\n- [x] <!-- approve-branch=y -->"},
        ]
        self.assertEqual(slack.renovate(state, issues, "repo", None), ([], False))
        lines, urgent = slack.renovate(state, issues, "repo", "2026-12-21")
        self.assertFalse(urgent)
        self.assertIn("Major updates awaiting approval · 1", lines)
        self.assertEqual(slack.renovate(state, issues, "repo", "2026-12-21"), ([], False))
        self.assertEqual(slack.renovate(state, [], "repo", "2026-12-28"), ([], False))


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.temp = Path(folder.name)
        self.output = self.temp / "output"
        self.snapshot = self.temp / "slack-state.json"
        self.env = {
            "GITHUB_REPOSITORY": "example/homelab",
            "GITHUB_SERVER_URL": "https://github.com",
            "GITHUB_WORKFLOW": "Security",
            "GITHUB_RUN_ID": "123",
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_OUTPUT": str(self.output),
            "RUNNER_TEMP": folder.name,
            "FAILED": "false",
        }

    def notify(self, run, **env):
        self.output.write_text("")
        with patch.dict(os.environ, self.env | env | {"GITHUB_RUN_NUMBER": str(run)}, clear=True):
            slack.main()
        return self.output.read_text().splitlines()

    def payload(self):
        return json.loads((self.temp / "slack.json").read_text())["text"]

    def test_multiline_provider_details(self):
        self.notify(1, PROVIDERS=json.dumps(providers("HIGH")))
        self.assertIn(
            ":large_orange_circle: *HIGH · CVE-2026-97044*\n"
            "*Provider:* `aws`\n"
            "*Package:* `golang.org/x/net`\n"
            "*Version:* `0.63.0` → `0.64.0`",
            self.payload(),
        )

    def test_each_provider_gets_its_own_limit_and_critical_first(self):
        item = next(iter(providers("HIGH").values()))
        report = {
            f"{name}-{n}": dict(item, provider=name, id=f"HIGH-{n}")
            for name, count in (("github", 8), ("aws", 6))
            for n in range(count)
        }
        report["critical"] = dict(item, provider="github", severity="CRITICAL", id="URGENT")
        self.notify(1, PROVIDERS=json.dumps(report))
        header, sections = self.payload().split("*AWS · 6 HIGH*")
        aws, github = sections.split("*GitHub · 1 CRITICAL, 8 HIGH*")
        self.assertIn("1 CRITICAL, 14 HIGH", header)
        self.assertIn("AWS (6) · GitHub (9)", header)
        self.assertEqual(aws.count("*Provider:* `aws`"), 5)
        self.assertEqual(github.count("*Provider:* `github`"), 5)
        self.assertTrue(github.lstrip().startswith(":red_circle: *CRITICAL · URGENT*"))
        self.assertIn("+1 more for AWS", aws)
        self.assertIn("+4 more for GitHub", github)
        self.assertEqual(self.notify(2, PROVIDERS=json.dumps(report)), ["save=true"])
        report["another"] = dict(item, provider="github", id="NEW")
        self.notify(3, PROVIDERS=json.dumps(report))
        self.assertIn("*GitHub · 1 HIGH*", self.payload())
        self.assertNotIn("*AWS", self.payload())

    def test_no_fix_listed_for_other_provider(self):
        item = next(iter(providers("HIGH").values()))
        self.notify(1, PROVIDERS=json.dumps({"one": dict(item, provider="other", fixed="")}))
        self.assertIn("*other · 1 HIGH*", self.payload())
        self.assertIn("*Version:* `0.63.0` → No fix listed", self.payload())

    def test_late_run_cannot_undo_newer_state_or_send(self):
        report = json.dumps(providers("HIGH"))
        self.assertEqual(self.notify(9, PROVIDERS=report), ["save=true", "send=true"])
        self.assertEqual(self.notify(10, PROVIDERS=report), ["save=true"])
        before = self.snapshot.read_text()
        self.assertEqual(self.notify(9, PROVIDERS="{}", FAILED="true"), [])
        self.assertEqual(self.snapshot.read_text(), before)
        self.assertEqual(self.notify(11, PROVIDERS=report), ["save=true"])

    def test_first_pr_can_inherit_newer_main_snapshot(self):
        self.notify(10, PROVIDERS=json.dumps(providers("HIGH")))
        outputs = self.notify(9, GITHUB_REF="refs/pull/7/merge", PR_NUMBER="7",
                              PROVIDERS=json.dumps(providers("CRITICAL")))
        self.assertIn("send=true", outputs)
        self.assertIn("PR #7", self.payload())
        self.assertIn("CRITICAL", self.payload())

    def test_failed_scan_does_not_clear_findings(self):
        report = json.dumps(providers("HIGH"))
        self.notify(1, PROVIDERS=report)
        self.assertIn("send=true", self.notify(2, FAILED="true"))
        self.assertIn("Security run failed.", self.payload())
        self.assertEqual(self.notify(3, PROVIDERS=report), ["save=true"])
