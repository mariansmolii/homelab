provider "aws" {
  region              = "eu-central-1"
  allowed_account_ids = ["997439899129"]

  default_tags {
    tags = {
      project   = "homelab"
      component = "bootstrap"
      terraform = "true"
    }
  }
}

provider "github" {
  owner = "mariansmolii"
}
