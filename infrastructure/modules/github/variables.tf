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
    visibility   = optional(string, "private")
    topics       = optional(set(string), [])
    auto_init    = optional(bool, true)
    is_template  = optional(bool, false)

    has_issues      = optional(bool, true)
    has_projects    = optional(bool, false)
    has_wiki        = optional(bool, false)
    has_discussions = optional(bool, false)

    merge_methods          = optional(set(string), ["merge", "squash", "rebase"])
    allow_auto_merge       = optional(bool, false)
    allow_update_branch    = optional(bool, false)
    delete_branch_on_merge = optional(bool, false)

    protect_default_branch            = optional(bool, false)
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
    condition = (
      length(var.settings.merge_methods) > 0 &&
      length(setsubtract(var.settings.merge_methods, ["merge", "squash", "rebase"])) == 0
    )
    error_message = "Select at least one merge method from merge, squash, and rebase."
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
