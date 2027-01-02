variable "name" {
  description = "Repository name without the owner prefix."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-zA-Z0-9_.-]+$", var.name))
    error_message = "Use a repository name containing only letters, numbers, underscores, periods, and hyphens."
  }
}

variable "settings" {
  description = "Repository settings and optional rules for the default branch."
  type = object({
    description  = optional(string)
    homepage_url = optional(string)
    visibility   = optional(string, "public")
    topics       = optional(set(string), [])
    auto_init    = optional(bool, false)
    is_template  = optional(bool, false)
    archived     = optional(bool, false)

    has_issues      = optional(bool, true)
    has_projects    = optional(bool, true)
    has_wiki        = optional(bool, true)
    has_discussions = optional(bool, false)

    dependabot_alerts = optional(bool)
    secret_scanning   = optional(bool)

    merge_methods          = optional(set(string), ["merge", "squash", "rebase"])
    allow_auto_merge       = optional(bool, false)
    allow_update_branch    = optional(bool, false)
    delete_branch_on_merge = optional(bool, true)

    merge_commit_title          = optional(string, "MERGE_MESSAGE")
    merge_commit_message        = optional(string, "PR_TITLE")
    squash_merge_commit_title   = optional(string, "COMMIT_OR_PR_TITLE")
    squash_merge_commit_message = optional(string, "COMMIT_MESSAGES")

    protect_default_branch            = optional(bool, true)
    required_approving_review_count   = optional(number, 0)
    required_review_thread_resolution = optional(bool, false)
    required_status_checks            = optional(set(string), [])
  })
  default  = {}
  nullable = false

  validation {
    condition     = contains(["public", "private"], var.settings.visibility)
    error_message = "Visibility must be public or private."
  }

  validation {
    condition     = var.settings.secret_scanning != true || var.settings.visibility == "public"
    error_message = "Secret scanning can be enabled only for public repositories."
  }

  validation {
    condition = (
      length(var.settings.merge_methods) > 0 &&
      length(setsubtract(var.settings.merge_methods, ["merge", "squash", "rebase"])) == 0
    )
    error_message = "Select at least one merge method from merge, squash, and rebase."
  }

  validation {
    condition = (
      contains(["MERGE_MESSAGE", "PR_TITLE"], var.settings.merge_commit_title) &&
      contains(["PR_TITLE", "PR_BODY", "BLANK"], var.settings.merge_commit_message)
    )
    error_message = "The merge commit title must be MERGE_MESSAGE or PR_TITLE, and the message must be PR_TITLE, PR_BODY, or BLANK."
  }

  validation {
    condition = (
      contains(["COMMIT_OR_PR_TITLE", "PR_TITLE"], var.settings.squash_merge_commit_title) &&
      contains(["COMMIT_MESSAGES", "PR_BODY", "BLANK"], var.settings.squash_merge_commit_message)
    )
    error_message = "The squash commit title must be COMMIT_OR_PR_TITLE or PR_TITLE, and the message must be COMMIT_MESSAGES, PR_BODY, or BLANK."
  }

  validation {
    condition     = contains(range(0, 11), var.settings.required_approving_review_count)
    error_message = "The required approval count must be an integer between 0 and 10."
  }

  validation {
    condition     = alltrue([for check in var.settings.required_status_checks : try(trimspace(check) != "", false)])
    error_message = "Status check names cannot be empty."
  }
}
