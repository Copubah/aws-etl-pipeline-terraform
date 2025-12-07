variable "name_prefix" {
  description = "Prefix for resource names"
  type        = string
}

variable "raw_bucket_arn" {
  description = "ARN of the raw S3 bucket"
  type        = string
}

variable "clean_bucket_arn" {
  description = "ARN of the clean S3 bucket"
  type        = string
}
