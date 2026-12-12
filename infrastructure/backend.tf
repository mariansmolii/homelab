terraform {
  backend "s3" {
    bucket              = "homelab-tfstate-997439899129-eu-central-1-an"
    key                 = "infrastructure/terraform.tfstate"
    region              = "eu-central-1"
    allowed_account_ids = ["997439899129"]
    encrypt             = true
    use_lockfile        = true
  }
}
