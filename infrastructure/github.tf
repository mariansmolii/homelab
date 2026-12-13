locals {
  repositories = {
    homelab = {
      dependabot_alerts      = true
      required_status_checks = ["Terraform CI", "Lint GitHub Actions", "Scan for secrets"]
    }
  }
}

module "github" {
  source   = "./modules/github"
  for_each = local.repositories

  name     = each.key
  settings = each.value
}
