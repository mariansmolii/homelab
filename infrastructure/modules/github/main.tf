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

  merge_commit_title          = var.settings.merge_commit_title
  merge_commit_message        = var.settings.merge_commit_message
  squash_merge_commit_title   = var.settings.squash_merge_commit_title
  squash_merge_commit_message = var.settings.squash_merge_commit_message

  archived           = var.settings.archived
  archive_on_destroy = true

  # The provider reads both statuses, so a missing block shows up as a change in each plan.
  dynamic "security_and_analysis" {
    for_each = var.settings.secret_scanning != null ? [var.settings.secret_scanning ? "enabled" : "disabled"] : []

    content {
      secret_scanning {
        status = security_and_analysis.value
      }

      secret_scanning_push_protection {
        status = security_and_analysis.value
      }
    }
  }

  lifecycle {
    prevent_destroy = true
    ignore_changes  = [template]
  }
}

resource "github_repository_vulnerability_alerts" "this" {
  count = var.settings.dependabot_alerts != null && !var.settings.archived ? 1 : 0

  repository = github_repository.this.name
  enabled    = var.settings.dependabot_alerts
}
