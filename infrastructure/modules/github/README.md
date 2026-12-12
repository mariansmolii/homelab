# GitHub

Each module instance manages one GitHub repository and an optional ruleset
for its default branch. Configure the owner and authentication in the root
module. The module requires Terraform 1.15 or later in the 1.x series and
`integrations/github` 6.13.0 or later.

## Use from infrastructure/github

The following example adopts `homelab` and creates a private repository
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
  source   = "../modules/github"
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
settings, and review the import plan before applying it. Enable protection
in a separate change after import. The keys in `local.repositories` are also
Terraform instance keys. Use a `moved` block when renaming a key.

Repository names and settings committed to a public repository are public
even if the managed repository is private.

## Inputs

`name` is the repository name without the owner. All fields of `settings`
are optional.

| Setting | Default | Behavior |
| --- | --- | --- |
| `visibility` | `"private"` | Accepts `public` or `private`. |
| `description`, `homepage_url` | `null` | Project description and homepage. |
| `topics` | `[]` | Complete set of repository topics. |
| `auto_init` | `true` | Creates an initial README for a new repository. |
| `is_template` | `false` | Allows creating repositories from this template. |
| `has_issues` | `true` | Enables Issues. |
| `has_projects`, `has_wiki`, `has_discussions` | `false` | Enables each feature independently. |
| `merge_methods` | `["merge", "squash", "rebase"]` | Select at least one merge method. |
| `allow_auto_merge`, `allow_update_branch`, `delete_branch_on_merge` | `false` | Controls automatic merging, branch update suggestions, and source branch deletion. |
| `protect_default_branch` | `false` | Requires pull requests and blocks force pushes and deletion. |
| `required_approving_review_count` | `0` | Number of approvals required on a pull request, from 0 to 10. |
| `required_review_thread_resolution` | `false` | Requires resolving review threads before merging. |
| `required_status_checks` | `[]` | Set of required CI check names. |

The last three settings take effect only with `protect_default_branch = true`.
The ruleset follows the current default branch. Only require checks that
already run on pull requests. Check [ruleset availability](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
for private repositories.

## Outputs and removal

The module exports `name`, `full_name`, `repo_id`, `node_id`, `html_url`, and
`ssh_clone_url`. For example, use `module.github["homelab"].ssh_clone_url`.

`prevent_destroy` blocks planned destruction while the resource configuration
is present. Removing the configuration can bypass this safeguard.
`archive_on_destroy` instructs the provider to archive the repository on
destroy. Review plans for unexpected removals or replacements.
