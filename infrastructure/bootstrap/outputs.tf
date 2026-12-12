output "bucket_name" {
  description = "S3 bucket for Terraform state."
  value       = aws_s3_bucket.state.bucket
}

output "bucket_arn" {
  description = "Bucket ARN for scoping future IAM policies."
  value       = aws_s3_bucket.state.arn
}

output "github_actions_role_arns" {
  description = "OIDC roles for Terraform plan and apply in GitHub Actions."
  value       = { for name, role in aws_iam_role.terraform : name => role.arn }
}
