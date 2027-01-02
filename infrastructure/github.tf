locals {
  repositories = {
    homelab = {
      dependabot_alerts      = true
      required_status_checks = ["Terraform CI", "Lint GitHub Actions", "Scan for secrets"]
    }

    ai-kit = {
      description            = "Personal skills, MCP servers and shared rules for Claude Code and Codex"
      topics                 = ["ai-tools"]
      has_wiki               = false
      dependabot_alerts      = true
      secret_scanning        = true
      required_status_checks = ["Run all checks"]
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
  to = module.github["ai-kit"].github_repository.this
  id = "ai-kit"
}
