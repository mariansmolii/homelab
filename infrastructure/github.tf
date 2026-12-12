locals {
  repositories = {
    homelab = {
      visibility   = "public"
      auto_init    = false
      has_projects = true
      has_wiki     = true

      protect_default_branch = true
      required_status_checks = ["Terraform CI"]
    }
  }
}

module "github" {
  source   = "./modules/github"
  for_each = local.repositories

  name     = each.key
  settings = each.value
}
