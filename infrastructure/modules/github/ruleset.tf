resource "github_repository_ruleset" "default_branch" {
  count = var.settings.protect_default_branch ? 1 : 0

  name        = "protect-default-branch"
  repository  = github_repository.this.name
  target      = "branch"
  enforcement = "active"

  conditions {
    ref_name {
      include = ["~DEFAULT_BRANCH"]
      exclude = []
    }
  }

  rules {
    deletion         = true
    non_fast_forward = true

    pull_request {
      required_approving_review_count   = var.settings.required_approving_review_count
      required_review_thread_resolution = var.settings.required_review_thread_resolution
    }

    dynamic "required_status_checks" {
      for_each = length(var.settings.required_status_checks) > 0 ? [var.settings.required_status_checks] : []

      content {
        dynamic "required_check" {
          for_each = required_status_checks.value

          content {
            context = required_check.value
          }
        }
      }
    }
  }
}
