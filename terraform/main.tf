locals {
  name_prefix = "${var.project_name}-${var.environment}"
}

# S3 Buckets Module
module "s3" {
  source = "./modules/s3"

  name_prefix         = local.name_prefix
  enable_versioning   = var.enable_s3_versioning
  lambda_function_arn = module.lambda.function_arn
}

# IAM Roles and Policies Module
module "iam" {
  source = "./modules/iam"

  name_prefix         = local.name_prefix
  raw_bucket_arn      = module.s3.raw_bucket_arn
  clean_bucket_arn    = module.s3.clean_bucket_arn
}

# Lambda Function Module
module "lambda" {
  source = "./modules/lambda"

  name_prefix       = local.name_prefix
  lambda_role_arn   = module.iam.lambda_role_arn
  raw_bucket_name   = module.s3.raw_bucket_name
  clean_bucket_name = module.s3.clean_bucket_name
  timeout           = var.lambda_timeout
  memory_size       = var.lambda_memory_size
  source_code_path  = "${path.module}/../lambda/etl_processor"
}

# S3 Event Notification Permission
resource "aws_lambda_permission" "allow_s3" {
  statement_id  = "AllowExecutionFromS3"
  action        = "lambda:InvokeFunction"
  function_name = module.lambda.function_name
  principal     = "s3.amazonaws.com"
  source_arn    = module.s3.raw_bucket_arn
}
