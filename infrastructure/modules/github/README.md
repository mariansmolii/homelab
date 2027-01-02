# GitHub

Each module instance manages one GitHub repository, protects its default
branch and optionally manages Dependabot alerts. Configure the owner and
authentication in the root module. The module requires Terraform 1.15 or
later in the 1.x series and `integrations/github` 6.13.0 or later.

## Use from infrastructure/github.tf

The following example adopts `homelab` and creates a public repository
called `monitoring`. Remove the `monitoring` entry to import only `homelab`.
Keep credentials outside Git. The provider can use `GITHUB_TOKEN` or the
local GitHub CLI login.

```hcl
terraform {
  required_providers {
    github = {
      source  = "integrations/github"
      version = ">= 6.13.0, < 7.0.0"
    }
  }
}

provider "github" {
  owner = "mariansmolii"
}

locals {
  repositories = {
    homelab = {}

    monitoring = {
      auto_init = true
    }
  }
}

module "github" {
  source   = "./modules/github"
  for_each = local.repositories

  name     = each.key
  settings = each.value
}

import {
  to = module.github["homelab"].github_repository.this
  id = "homelab"
}
```

For an existing repository, match its current settings and review the import
plan. If it already has a default branch ruleset, import that ruleset into
`module.github["homelab"].github_repository_ruleset.default_branch[0]` using
`homelab:<ruleset-id>`. Delete the import blocks after the first apply.

In CI, the token for Terraform covers only the repositories that are listed in
`.github/workflows/opentaco.yml`. Before you open a pull request for another
repository, give the GitHub App of `CI_APP_CLIENT_ID` access to it and add its
name to this list.

The keys in `local.repositories` are also Terraform instance keys. Use a
`moved` block when renaming a key. For a new repository, set `auto_init = true`
to create the first commit with a README. To push the first commit yourself,
set `protect_default_branch = false` until that commit is on GitHub.

Repositories are public by default. Set `visibility = "private"` for private
ones. Importing a private repository without it makes that repository public.

Repository names and settings committed to a public repository are public
even if the managed repository is private.

## Repository settings

`name` is the repository name without the owner. All fields of `settings`
are optional.

| Setting                                                             | Default                         | Behavior                                                                           |
| ------------------------------------------------------------------- | ------------------------------- | ---------------------------------------------------------------------------------- |
| `visibility`                                                        | `"public"`                      | Accepts `public` or `private`.                                                     |
| `description`, `homepage_url`                                       | `null`                          | Project description and homepage.                                                  |
| `topics`                                                            | `[]`                            | Complete set of repository topics.                                                 |
| `auto_init`                                                         | `false`                         | Set to `true` to create an initial README for a new repository.                     |
| `is_template`                                                       | `false`                         | Allows creating repositories from this template.                                   |
| `archived`                                                          | `false`                         | Makes the repository read-only. See [Removal](#removal).                           |
| `has_issues`                                                        | `true`                          | Enables Issues.                                                                    |
| `has_projects`, `has_wiki`                                          | `true`                          | Enables Projects and the wiki.                                                     |
| `has_discussions`                                                   | `false`                         | Enables Discussions.                                                               |
| `dependabot_alerts`                                                 | `null`                          | Set to `true` to enable Dependabot alerts or `false` to disable them.                |
| `secret_scanning`                                                   | `null`                          | `true` enables secret scanning and push protection, `false` disables both.         |
| `merge_methods`                                                     | `["merge", "squash", "rebase"]` | Select at least one merge method.                                                  |
| `allow_auto_merge`, `allow_update_branch`                           | `false`                         | Controls automatic merging and branch update suggestions.                          |
| `delete_branch_on_merge`                                            | `true`                          | Deletes the source branch after a pull request merges. Set to `false` to keep it.  |
| `merge_commit_title`                                                | `"MERGE_MESSAGE"`               | Accepts `MERGE_MESSAGE` or `PR_TITLE`.                                             |
| `merge_commit_message`                                              | `"PR_TITLE"`                    | Accepts `PR_TITLE`, `PR_BODY`, or `BLANK`.                                         |
| `squash_merge_commit_title`                                         | `"COMMIT_OR_PR_TITLE"`          | Accepts `COMMIT_OR_PR_TITLE` or `PR_TITLE`.                                        |
| `squash_merge_commit_message`                                       | `"COMMIT_MESSAGES"`             | Accepts `COMMIT_MESSAGES`, `PR_BODY`, or `BLANK`.                                  |
| `protect_default_branch`                                            | `true`                          | Requires pull requests and blocks force pushes and deletion.                       |
| `required_approving_review_count`                                   | `0`                             | Number of approvals required on a pull request, from 0 to 10.                      |
| `required_review_thread_resolution`                                 | `false`                         | Requires resolving review threads before merging.                                  |
| `required_status_checks`                                            | `[]`                            | Set of required CI check names.                                                    |

The last three settings take effect only with `protect_default_branch = true`.
The ruleset follows the current default branch. Only require checks that
already run on pull requests. Check [ruleset availability](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
for private repositories. After the first successful `Terraform CI` run,
add this field to the existing `homelab` settings and review the plan.

```hcl
required_status_checks = ["Terraform CI"]
```

## Dependabot alerts

Set `dependabot_alerts = true` for an active repository to receive vulnerability
alerts. Automated security fixes and version update pull requests are configured
separately.

Omit this setting to leave existing alerts unmanaged when adopting a repository.
Once Terraform manages alerts, removing the setting or archiving the repository
removes the resource and disables alerts.

## Secret scanning

Set `secret_scanning = true` for a public repository to enable secret scanning
and push protection. GitHub does not offer secret scanning for private
repositories of a personal account.

Omit this setting to leave both unmanaged.

## Removal

`prevent_destroy` makes the plan fail when a key is deleted from
`local.repositories`. To retire one repository:

1. Set `archived = true` for its key and apply. Archiving only in the GitHub
   UI does not last, because the next apply restores the repository.
2. To stop managing it, run
   `terraform state rm 'module.github["monitoring"]'` and delete its key.

Do not delete the whole `module "github"` block. That bypasses
`prevent_destroy`, and `archive_on_destroy` then archives every managed
repository. Review plans for unexpected removals or replacements.

<!-- BEGIN_TF_DOCS -->
<!-- prettier-ignore-start -->


## Requirements

| Name | Version |
| ---- | ------- |
| <a name="requirement_terraform"></a> [terraform](#requirement\_terraform) | >= 1.15.0, < 2.0.0 |
| <a name="requirement_github"></a> [github](#requirement\_github) | >= 6.13.0 |

## Providers

| Name | Version |
| ---- | ------- |
| <a name="provider_github"></a> [github](#provider\_github) | >= 6.13.0 |

## Modules

No modules.

## Resources

| Name | Type |
| ---- | ---- |
| [github_repository.this](https://registry.terraform.io/providers/integrations/github/latest/docs/resources/repository) | resource |
| [github_repository_ruleset.default_branch](https://registry.terraform.io/providers/integrations/github/latest/docs/resources/repository_ruleset) | resource |
| [github_repository_vulnerability_alerts.this](https://registry.terraform.io/providers/integrations/github/latest/docs/resources/repository_vulnerability_alerts) | resource |

## Inputs

| Name | Description | Type | Default | Required |
| ---- | ----------- | ---- | ------- | :------: |
| <a name="input_name"></a> [name](#input\_name) | Repository name without the owner prefix. | `string` | n/a | yes |
| <a name="input_settings"></a> [settings](#input\_settings) | Repository settings and optional rules for the default branch. | <pre>object({<br/>    description  = optional(string)<br/>    homepage_url = optional(string)<br/>    visibility   = optional(string, "public")<br/>    topics       = optional(set(string), [])<br/>    auto_init    = optional(bool, false)<br/>    is_template  = optional(bool, false)<br/>    archived     = optional(bool, false)<br/><br/>    has_issues      = optional(bool, true)<br/>    has_projects    = optional(bool, true)<br/>    has_wiki        = optional(bool, true)<br/>    has_discussions = optional(bool, false)<br/><br/>    dependabot_alerts = optional(bool)<br/>    secret_scanning   = optional(bool)<br/><br/>    merge_methods          = optional(set(string), ["merge", "squash", "rebase"])<br/>    allow_auto_merge       = optional(bool, false)<br/>    allow_update_branch    = optional(bool, false)<br/>    delete_branch_on_merge = optional(bool, true)<br/><br/>    merge_commit_title          = optional(string, "MERGE_MESSAGE")<br/>    merge_commit_message        = optional(string, "PR_TITLE")<br/>    squash_merge_commit_title   = optional(string, "COMMIT_OR_PR_TITLE")<br/>    squash_merge_commit_message = optional(string, "COMMIT_MESSAGES")<br/><br/>    protect_default_branch            = optional(bool, true)<br/>    required_approving_review_count   = optional(number, 0)<br/>    required_review_thread_resolution = optional(bool, false)<br/>    required_status_checks            = optional(set(string), [])<br/>  })</pre> | `{}` | no |

## Outputs

| Name | Description |
| ---- | ----------- |
| <a name="output_full_name"></a> [full\_name](#output\_full\_name) | Repository name with the owner prefix. |
| <a name="output_html_url"></a> [html\_url](#output\_html\_url) | Repository URL on GitHub. |
| <a name="output_name"></a> [name](#output\_name) | Repository name. |
| <a name="output_node_id"></a> [node\_id](#output\_node\_id) | GitHub GraphQL node ID. |
| <a name="output_repo_id"></a> [repo\_id](#output\_repo\_id) | Numeric GitHub repository ID. |
| <a name="output_ssh_clone_url"></a> [ssh\_clone\_url](#output\_ssh\_clone\_url) | SSH URL for cloning the repository. |
<!-- prettier-ignore-end -->
<!-- END_TF_DOCS -->
