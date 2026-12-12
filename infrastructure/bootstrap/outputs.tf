output "bucket_name" {
  description = "S3 bucket for Terraform state."
  value       = aws_s3_bucket.state.bucket
}

output "bucket_arn" {
  description = "Bucket ARN for scoping future IAM policies."
  value       = aws_s3_bucket.state.arn
}
