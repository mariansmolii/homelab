locals {
  github_oidc_host = "token.actions.githubusercontent.com"

  github_subject = "repo:mariansmolii@112328727/homelab@1493709559"
  state_object   = "${aws_s3_bucket.state.arn}/infrastructure/terraform.tfstate"

  github_roles = {
    plan = {
      subject = "${local.github_subject}:environment:terraform-plan"
      ref     = "refs/pull/*/merge"
      actions = ["s3:GetObject"]
    }
    apply = {
      subject = "${local.github_subject}:environment:terraform-apply"
      ref     = "refs/heads/main"
      actions = ["s3:GetObject", "s3:PutObject"]
    }
    drift = {
      subject = "${local.github_subject}:environment:terraform-drift"
      ref     = "refs/heads/main"
      actions = ["s3:GetObject"]
    }
  }
}
