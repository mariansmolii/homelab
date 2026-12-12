resource "github_repository" "this" {
  name         = var.name
  description  = var.settings.description
  homepage_url = var.settings.homepage_url
  visibility   = var.settings.visibility
  topics       = var.settings.topics
  auto_init    = var.settings.auto_init
  is_template  = var.settings.is_template

  has_issues      = var.settings.has_issues
  has_projects    = var.settings.has_projects
  has_wiki        = var.settings.has_wiki
  has_discussions = var.settings.has_discussions

  allow_merge_commit     = contains(var.settings.merge_methods, "merge")
  allow_squash_merge     = contains(var.settings.merge_methods, "squash")
  allow_rebase_merge     = contains(var.settings.merge_methods, "rebase")
  allow_auto_merge       = var.settings.allow_auto_merge
  allow_update_branch    = var.settings.allow_update_branch
  delete_branch_on_merge = var.settings.delete_branch_on_merge

  archive_on_destroy = true

  lifecycle {
    prevent_destroy = true
  }
}
