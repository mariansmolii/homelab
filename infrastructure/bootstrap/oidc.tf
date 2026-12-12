resource "aws_iam_openid_connect_provider" "github" {
  url            = "https://${local.github_oidc_host}"
  client_id_list = ["sts.amazonaws.com"]
}

resource "aws_iam_role" "terraform" {
  for_each = local.github_roles

  name = "homelab-terraform-${each.key}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRoleWithWebIdentity"
      Principal = { Federated = aws_iam_openid_connect_provider.github.arn }
      Condition = {
        StringEquals = {
          "${local.github_oidc_host}:aud" = "sts.amazonaws.com"
          "${local.github_oidc_host}:sub" = each.value.subject
        }
        StringLike = {
          "${local.github_oidc_host}:ref"              = each.value.ref
          "${local.github_oidc_host}:job_workflow_ref" = "mariansmolii/homelab/.github/workflows/opentaco.yml@${each.value.ref}"
        }
      }
    }]
  })
}

resource "aws_iam_role_policy" "terraform_state" {
  for_each = local.github_roles

  name = "terraform-state"
  role = aws_iam_role.terraform[each.key].id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "ListStateAndWorkspaces"
        Effect   = "Allow"
        Action   = "s3:ListBucket"
        Resource = aws_s3_bucket.state.arn
        Condition = {
          StringLike = { "s3:prefix" = ["infrastructure/*", "env:/"] }
        }
      },
      {
        Sid      = "State"
        Effect   = "Allow"
        Action   = each.value.actions
        Resource = local.state_object
      },
      {
        Sid      = "Lock"
        Effect   = "Allow"
        Action   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"]
        Resource = "${local.state_object}.tflock"
      }
    ]
  })
}
