# Package Lambda function code
data "archive_file" "lambda_package" {
  type        = "zip"
  source_dir  = var.source_code_path
  output_path = "${path.module}/lambda_function.zip"
}

# Lambda Function
resource "aws_lambda_function" "etl_processor" {
  filename         = data.archive_file.lambda_package.output_path
  function_name    = "${var.name_prefix}-etl-processor"
  role            = var.lambda_role_arn
  handler         = "handler.lambda_handler"
  source_code_hash = data.archive_file.lambda_package.output_base64sha256
  runtime         = "python3.11"
  timeout         = var.timeout
  memory_size     = var.memory_size

  environment {
    variables = {
      RAW_BUCKET_NAME   = var.raw_bucket_name
      CLEAN_BUCKET_NAME = var.clean_bucket_name
      LOG_LEVEL         = "INFO"
      ENVIRONMENT       = var.name_prefix
    }
  }

  tags = {
    Name = "${var.name_prefix}-etl-processor"
  }
}

# CloudWatch Log Group
resource "aws_cloudwatch_log_group" "lambda_logs" {
  name              = "/aws/lambda/${aws_lambda_function.etl_processor.function_name}"
  retention_in_days = 14

  tags = {
    Name = "${var.name_prefix}-lambda-logs"
  }
}
