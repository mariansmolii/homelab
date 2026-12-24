# Contributing to Homelab

Write branch names, commit messages, and pull requests in English. Keep each
change focused on one goal so it’s easy to review and revert.

## Setup

After cloning, run `mise generate git-pre-commit --write`. The hook runs
gitleaks on staged changes before each commit. If a secret reaches GitHub,
rotate it, because removing it from the history doesn't make it private again.

## Branches

Start from an up-to-date `main`. Use `<type>/<short-description>` with lowercase
words separated by hyphens. Use the same types as for commits.

```text
feat/add-dns-records
fix/restore-state-locking
docs/update-setup-guide
```

## Commits

Follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).
Use `<type>: <summary>` or `<type>(<scope>): <summary>` when naming the affected
component helps.

| Type       | Use for                               |
| ---------- | ------------------------------------- |
| `feat`     | New functionality                     |
| `fix`      | Bug fixes                             |
| `docs`     | Documentation                         |
| `refactor` | Restructuring that preserves behavior |
| `test`     | Tests                                 |
| `ci`       | CI workflows                          |
| `chore`    | Maintenance and dependency updates    |

Start the summary with an imperative verb, keep it short, and omit the final
period. Add a body only when the reason or impact needs explanation. Separate
it from the summary with a blank line.

```text
feat(dns): add a record for the dashboard
fix(bootstrap): preserve the current state version
docs: clarify the setup steps
```

Mark breaking changes with `!` and explain how to migrate.

```text
refactor(network)!: rename the subnet input

BREAKING CHANGE: Replace subnet_id with subnet_ids and pass a list.
```

## Pull requests

- Open a PR against `main` and use the commit format for its title.
- Keep the description brief. Explain why the change matters only if the
  title leaves that unclear. Link a related issue when useful.
- Run `mise run check` after changing Terraform. Summarize the results and
  mention any checks you skipped and why.
- Read the plan on the pull request before merging. Merging into `main`
  applies Terraform changes right away.
- Flag downtime, resource replacements, data loss risks, or manual steps
  before merging. Include rollback instructions when needed.
- Review the diff for unrelated changes, credentials, state files, and saved
  plans. Share a sanitized summary of infrastructure changes.
- Resolve review comments and failing checks before merging. Delete the
  branch after merge.

## Slack notifications

Renovate and Security use the same `SLACK_WEBHOOK_URL` as Terraform. After a
live run, Renovate reports new security PRs or a failed run. Its Monday run
also summarizes other open PRs and major updates awaiting approval. Empty
digests and dry runs stay silent.

Security reports new Gitleaks matches by count only. Trivy alerts include
new HIGH and CRITICAL findings and escalations from HIGH to CRITICAL.
Slack shows up to five configuration findings and five findings per
affected provider, with critical ones first in each group. Provider
alerts list the package, installed version and available fixes. Open the
linked run for the full report. Renovate lists up to eight PRs per group
and links to the rest.

Security sends alerts on `main` and in same-repository PRs. Fork and
Dependabot PRs run the checks without Slack delivery. Scheduled scan
failures also trigger an alert.

GitHub Actions caches finding fingerprints and Renovate PR numbers after
successful notification jobs. The first run after setup or cache eviction
reports all current findings. A PR has its own cache after its first run, so
an issue introduced by a PR can be reported again when it reaches `main`.
Older runs on the same ref cannot overwrite newer cached results.

Run the notification tests locally without a webhook or GitHub token.

```sh
python3 -B -m unittest discover -s .github/scripts -v
```
