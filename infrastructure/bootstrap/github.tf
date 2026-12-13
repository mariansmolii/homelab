resource "github_repository_environment" "terraform" {
  for_each = local.github_roles

  repository  = "homelab"
  environment = "terraform-${each.key}"

  deployment_branch_policy {
    protected_branches     = false
    custom_branch_policies = true
  }
}

resource "github_repository_environment_deployment_policy" "terraform" {
  for_each = local.github_roles

  repository     = "homelab"
  environment    = github_repository_environment.terraform[each.key].environment
  branch_pattern = trimprefix(each.value.ref, "refs/heads/")
}

resource "github_repository_environment" "renovate" {
  repository  = "homelab"
  environment = "renovate"

  deployment_branch_policy {
    protected_branches     = false
    custom_branch_policies = true
  }
}

resource "github_repository_environment_deployment_policy" "renovate" {
  repository     = "homelab"
  environment    = github_repository_environment.renovate.environment
  branch_pattern = "main"
}
