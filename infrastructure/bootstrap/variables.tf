variable "billing_email" {
  description = "Email address for budget alerts and the daily cost anomaly summary."
  type        = string
  nullable    = false
  sensitive   = true

  validation {
    condition     = can(regex("^[^@[:space:]]+@[^@[:space:]]+[.][^@[:space:]]+$", var.billing_email))
    error_message = "Provide a valid email address for billing alerts."
  }
}

variable "monthly_budget_usd" {
  description = "Monthly AWS cost budget in USD before credits and refunds."
  type        = number
  default     = 5
  nullable    = false

  validation {
    condition     = var.monthly_budget_usd > 0
    error_message = "The monthly budget must be positive."
  }
}

variable "anomaly_threshold_usd" {
  description = "Minimum total cost impact in USD for an anomaly to trigger an alert."
  type        = number
  default     = 1
  nullable    = false

  validation {
    condition     = var.anomaly_threshold_usd > 0
    error_message = "The anomaly threshold must be positive."
  }
}
