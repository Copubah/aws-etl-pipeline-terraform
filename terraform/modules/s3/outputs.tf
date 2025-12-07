output "raw_bucket_name" {
  description = "Name of the raw S3 bucket"
  value       = aws_s3_bucket.raw.id
}

output "raw_bucket_arn" {
  description = "ARN of the raw S3 bucket"
  value       = aws_s3_bucket.raw.arn
}

output "clean_bucket_name" {
  description = "Name of the clean S3 bucket"
  value       = aws_s3_bucket.clean.id
}

output "clean_bucket_arn" {
  description = "ARN of the clean S3 bucket"
  value       = aws_s3_bucket.clean.arn
}
