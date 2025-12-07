variable "name_prefix" {
  description = "Prefix for resource names"
  type        = string
}

variable "lambda_role_arn" {
  description = "ARN of the Lambda execution role"
  type        = string
}

variable "raw_bucket_name" {
  description = "Name of the raw S3 bucket"
  type        = string
}

variable "clean_bucket_name" {
  description = "Name of the clean S3 bucket"
  type        = string
}

variable "timeout" {
  description = "Lambda function timeout in seconds"
  type        = number
  default     = 300
}

variable "memory_size" {
  description = "Lambda function memory size in MB"
  type        = number
  default     = 512
}

variable "source_code_path" {
  description = "Path to Lambda source code directory"
  type        = string
}
