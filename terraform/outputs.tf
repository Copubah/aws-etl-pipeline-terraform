output "raw_bucket_name" {
  description = "Name of the raw S3 bucket"
  value       = module.s3.raw_bucket_name
}

output "clean_bucket_name" {
  description = "Name of the clean S3 bucket"
  value       = module.s3.clean_bucket_name
}

output "lambda_function_name" {
  description = "Name of the Lambda function"
  value       = module.lambda.function_name
}

output "lambda_function_arn" {
  description = "ARN of the Lambda function"
  value       = module.lambda.function_arn
}

output "lambda_log_group" {
  description = "CloudWatch log group for Lambda"
  value       = module.lambda.log_group_name
}

output "deployment_instructions" {
  description = "Instructions for testing the pipeline"
  value       = <<-EOT
    
    ETL Pipeline deployed successfully!
    
    To test the pipeline:
    1. Upload a CSV file to the raw bucket:
       aws s3 cp sample.csv s3://${module.s3.raw_bucket_name}/
    
    2. Check Lambda logs:
       aws logs tail /aws/lambda/${module.lambda.function_name} --follow
    
    3. Verify processed file in clean bucket:
       aws s3 ls s3://${module.s3.clean_bucket_name}/
  EOT
}
