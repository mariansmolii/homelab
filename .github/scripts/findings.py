import hashlib
import json
import sys
from pathlib import Path


def fingerprint(*parts):
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:32]


def gitleaks(report):
    return sorted({fingerprint(leak["Fingerprint"]) for leak in report})


def terraform(report):
    for result in report["Results"]:
        for check in result.get("Misconfigurations") or []:
            if check.get("Status", "FAIL") != "FAIL":
                continue
            cause = check.get("CauseMetadata") or {}
            resource = cause.get("Resource") or f"line {cause.get('StartLine', '?')}"
            target = result["Target"]
            yield fingerprint(target, check["ID"], resource), {
                "severity": check["Severity"],
                "id": check["ID"],
                "target": target,
                "resource": resource,
            }


def providers(report):
    for result in report["Results"]:
        if result.get("Type") != "gobinary":
            continue
        binary = Path(result["Target"]).name
        provider = binary.removeprefix("terraform-provider-").split("_v")[0]
        for vuln in result.get("Vulnerabilities") or []:
            key = fingerprint(provider, vuln["PkgName"], vuln["VulnerabilityID"])
            yield key, {
                "severity": vuln["Severity"],
                "id": vuln["VulnerabilityID"],
                "provider": provider,
                "package": vuln["PkgName"],
                "installed": vuln.get("InstalledVersion", ""),
                "fixed": vuln.get("FixedVersion", ""),
            }


def trivy(entries):
    findings = {}
    for key, item in entries:
        if item["severity"] == "CRITICAL" or (item["severity"] == "HIGH" and key not in findings):
            findings[key] = item
    return findings


if __name__ == "__main__":
    scanner, path = sys.argv[1:]
    report = json.loads(Path(path).read_text())
    if scanner == "gitleaks":
        findings = gitleaks(report)
    else:
        parse = {"terraform": terraform, "providers": providers}[scanner]
        findings = trivy(parse(report))
    print("findings=" + json.dumps(findings, separators=(",", ":")))
