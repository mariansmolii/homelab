# GitHub

Each module instance manages one GitHub repository and an optional ruleset
for its default branch. Configure the owner and authentication in the root
module. The module requires Terraform 1.15 or later in the 1.x series and
`integrations/github` 6.13.0 or later.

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
    homelab = {
      visibility   = "public"
      auto_init    = false
      has_projects = true
      has_wiki     = true
    }

    monitoring = {}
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

For an existing repository, set `auto_init = false`, match the current
settings, and review the import plan before applying it. Delete the `import`
block after the first apply, because the plan fails if its key is later
renamed or removed. Enable protection in a separate change after import.

The keys in `local.repositories` are also Terraform instance keys. Use a
`moved` block when renaming a key. For a new repository with
`auto_init = false`, push the first commit before enabling protection.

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
| `auto_init`                                                         | `true`                          | Creates an initial README for a new repository.                                    |
| `is_template`                                                       | `false`                         | Allows creating repositories from this template.                                   |
| `archived`                                                          | `false`                         | Makes the repository read-only. See [Removal](#removal).                           |
| `has_issues`                                                        | `true`                          | Enables Issues.                                                                    |
| `has_projects`, `has_wiki`, `has_discussions`                       | `false`                         | Enables each feature independently.                                                |
| `merge_methods`                                                     | `["merge", "squash", "rebase"]` | Select at least one merge method.                                                  |
| `allow_auto_merge`, `allow_update_branch`, `delete_branch_on_merge` | `false`                         | Controls automatic merging, branch update suggestions, and source branch deletion. |
| `merge_commit_title`                                                | `"MERGE_MESSAGE"`               | Accepts `MERGE_MESSAGE` or `PR_TITLE`.                                             |
| `merge_commit_message`                                              | `"PR_TITLE"`                    | Accepts `PR_TITLE`, `PR_BODY`, or `BLANK`.                                         |
| `squash_merge_commit_title`                                         | `"COMMIT_OR_PR_TITLE"`          | Accepts `COMMIT_OR_PR_TITLE` or `PR_TITLE`.                                        |
| `squash_merge_commit_message`                                       | `"COMMIT_MESSAGES"`             | Accepts `COMMIT_MESSAGES`, `PR_BODY`, or `BLANK`.                                  |
| `protect_default_branch`                                            | `false`                         | Requires pull requests and blocks force pushes and deletion.                       |
| `required_approving_review_count`                                   | `0`                             | Number of approvals required on a pull request, from 0 to 10.                      |
| `required_review_thread_resolution`                                 | `false`                         | Requires resolving review threads before merging.                                  |
| `required_status_checks`                                            | `[]`                            | Set of required CI check names.                                                    |

The last three settings take effect only with `protect_default_branch = true`.
The ruleset follows the current default branch. Only require checks that
already run on pull requests. Check [ruleset availability](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
for private repositories. After the first successful `Terraform CI` run,
add these fields to the existing `homelab` settings and review the plan.

```hcl
protect_default_branch = true
required_status_checks = ["Terraform CI"]
```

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

## Requirements

| Name                                                                     | Version            |
| ------------------------------------------------------------------------ | ------------------ |
| <a name="requirement_terraform"></a> [terraform](#requirement_terraform) | >= 1.15.0, < 2.0.0 |
| <a name="requirement_github"></a> [github](#requirement_github)          | >= 6.13.0          |

## Providers

| Name                                                      | Version   |
| --------------------------------------------------------- | --------- |
| <a name="provider_github"></a> [github](#provider_github) | >= 6.13.0 |

## Modules

No modules.

## Resources

| Name                                                                                                                                             | Type     |
| ------------------------------------------------------------------------------------------------------------------------------------------------ | -------- |
| [github_repository.this](https://registry.terraform.io/providers/integrations/github/latest/docs/resources/repository)                           | resource |
| [github_repository_ruleset.default_branch](https://registry.terraform.io/providers/integrations/github/latest/docs/resources/repository_ruleset) | resource |

## Inputs

| Name                                                      | Description                                                    | Type                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | Default | Required |
| --------------------------------------------------------- | -------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------- | :------: |
| <a name="input_name"></a> [name](#input_name)             | Repository name without the owner prefix.                      | `string`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | n/a     |   yes    |
| <a name="input_settings"></a> [settings](#input_settings) | Repository settings and optional rules for the default branch. | <pre>object({<br/> description = optional(string)<br/> homepage_url = optional(string)<br/> visibility = optional(string, "public")<br/> topics = optional(set(string), [])<br/> auto_init = optional(bool, true)<br/> is_template = optional(bool, false)<br/> archived = optional(bool, false)<br/><br/> has_issues = optional(bool, true)<br/> has_projects = optional(bool, false)<br/> has_wiki = optional(bool, false)<br/> has_discussions = optional(bool, false)<br/><br/> merge_methods = optional(set(string), ["merge", "squash", "rebase"])<br/> allow_auto_merge = optional(bool, false)<br/> allow_update_branch = optional(bool, false)<br/> delete_branch_on_merge = optional(bool, false)<br/><br/> merge_commit_title = optional(string, "MERGE_MESSAGE")<br/> merge_commit_message = optional(string, "PR_TITLE")<br/> squash_merge_commit_title = optional(string, "COMMIT_OR_PR_TITLE")<br/> squash_merge_commit_message = optional(string, "COMMIT_MESSAGES")<br/><br/> protect_default_branch = optional(bool, false)<br/> required_approving_review_count = optional(number, 0)<br/> required_review_thread_resolution = optional(bool, false)<br/> required_status_checks = optional(set(string), [])<br/> })</pre> | `{}`    |    no    |

## Outputs

| Name                                                                       | Description                            |
| -------------------------------------------------------------------------- | -------------------------------------- |
| <a name="output_full_name"></a> [full_name](#output_full_name)             | Repository name with the owner prefix. |
| <a name="output_html_url"></a> [html_url](#output_html_url)                | Repository URL on GitHub.              |
| <a name="output_name"></a> [name](#output_name)                            | Repository name.                       |
| <a name="output_node_id"></a> [node_id](#output_node_id)                   | GitHub GraphQL node ID.                |
| <a name="output_repo_id"></a> [repo_id](#output_repo_id)                   | Numeric GitHub repository ID.          |
| <a name="output_ssh_clone_url"></a> [ssh_clone_url](#output_ssh_clone_url) | SSH URL for cloning the repository.    |

<!-- END_TF_DOCS -->
