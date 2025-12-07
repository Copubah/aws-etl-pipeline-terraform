# AWS ETL Pipeline with Terraform and Lambda

A production-ready, modular ETL pipeline that processes CSV files from S3 using AWS Lambda, built with Terraform following infrastructure-as-code best practices.

## Architecture Overview

```
┌─────────────────┐
│   Data Source   │
└────────┬────────┘
         │ Upload CSV
         ▼
┌─────────────────────────────────────────────────────────┐
│                    S3 Raw Bucket                        │
│  - Server-side encryption (AES256)                      │
│  - Versioning enabled                                   │
│  - Public access blocked                                │
└────────┬────────────────────────────────────────────────┘
         │ S3 Event (ObjectCreated)
         ▼
┌─────────────────────────────────────────────────────────┐
│              Lambda Function (Python 3.11)              │
│  ┌───────────────────────────────────────────────────┐  │
│  │  1. Extract: Read CSV from S3                     │  │
│  │  2. Transform: Clean, validate, enrich data       │  │
│  │  3. Load: Write to clean bucket                   │  │
│  └───────────────────────────────────────────────────┘  │
│                                                          │
│  Environment Variables:                                 │
│  - RAW_BUCKET_NAME                                      │
│  - CLEAN_BUCKET_NAME                                    │
│  - LOG_LEVEL                                            │
└────────┬────────────────────────────────────────────────┘
         │ Write processed data
         ▼
┌─────────────────────────────────────────────────────────┐
│                  S3 Clean Bucket                        │
│  - Processed CSV files                                  │
│  - Metadata attached                                    │
│  - Organized by timestamp                               │
└─────────────────────────────────────────────────────────┘

         │ Logs
         ▼
┌─────────────────────────────────────────────────────────┐
│                  CloudWatch Logs                        │
│  - Execution logs                                       │
│  - Error tracking                                       │
│  - Performance metrics                                  │
└─────────────────────────────────────────────────────────┘
```

The pipeline:
1. Monitors a raw S3 bucket for new CSV files
2. Triggers a Lambda function on file upload
3. Validates and transforms the data (Python)
4. Writes cleaned results to a clean S3 bucket
5. Logs all operations to CloudWatch

## Project Structure

```
.
├── terraform/
│   ├── main.tf                 # Root module configuration
│   ├── variables.tf            # Root variables
│   ├── outputs.tf              # Root outputs
│   ├── provider.tf             # AWS provider configuration
│   ├── terraform.tfvars        # Variable values (gitignored)
│   └── modules/
│       ├── s3/                 # S3 bucket module
│       ├── iam/                # IAM roles and policies module
│       └── lambda/             # Lambda function module
├── lambda/
│   ├── etl_processor/
│   │   ├── handler.py          # Lambda handler code
│   │   ├── requirements.txt    # Python dependencies
│   │   └── utils.py            # Helper functions
├── sample_data/
│   ├── input/                  # Sample CSV input
│   └── output/                 # Expected output examples
└── Makefile                    # Automation commands
```

## System Overview

This ETL pipeline implements a serverless, event-driven architecture on AWS for processing CSV files. The design follows cloud-native best practices with emphasis on modularity, security, and cost-efficiency.

## Component Details

### 1. S3 Buckets

Raw Bucket
- Purpose: Stores incoming CSV files
- Triggers: Lambda on ObjectCreated events
- Lifecycle: Can add policies to archive old files
- Security: Encrypted at rest, no public access

Clean Bucket
- Purpose: Stores processed, cleaned data
- Organization: Files prefixed with processed/ and timestamped
- Metadata: Processing stats attached to objects
- Security: Same encryption and access controls as raw bucket

### 2. Lambda Function

Runtime: Python 3.11
Memory: 512 MB (configurable)
Timeout: 300 seconds (5 minutes)
Concurrency: Unlimited (can be reserved)

Processing Flow:
1. Receives S3 event notification
2. Validates event and extracts file details
3. Downloads CSV from raw bucket
4. Validates CSV structure (headers, encoding)
5. Transforms each row:
   - Strips whitespace
   - Handles null values
   - Normalizes data
   - Adds metadata (timestamp, source file)
6. Skips invalid/empty rows
7. Uploads cleaned CSV to clean bucket
8. Returns processing statistics

Error Handling:
- Try-catch blocks at each stage
- Detailed logging for debugging
- Graceful failure with error messages
- No partial writes (atomic operations)

### 3. IAM Roles and Policies

Lambda Execution Role
- Principle: Least privilege access
- Policies:
  1. CloudWatch Logs (write only)
  2. S3 Read (raw bucket only)
  3. S3 Write (clean bucket only)

Policy Scoping:
- Read access limited to raw bucket objects
- Write access limited to clean bucket objects
- No delete permissions
- No cross-bucket access

### 4. CloudWatch Integration

Log Groups:
- Automatic creation by Lambda
- Retention: 14 days (configurable)
- Structure: JSON formatted logs

Log Levels:
- INFO: Normal operations
- WARNING: Skipped rows, minor issues
- ERROR: Processing failures

## Data Flow

### Input Processing

1. File Upload: User/system uploads CSV to raw bucket
2. Event Trigger: S3 generates ObjectCreated event
3. Lambda Invocation: Event triggers Lambda function
4. Validation: Lambda validates file exists and is readable

### Transformation Logic

```python
For each row in CSV:
    1. Strip whitespace from all fields
    2. Normalize null representations (null, N/A, none → "")
    3. Validate data types (if rules defined)
    4. Skip rows with all empty values
    5. Add metadata:
       - processed_at: ISO timestamp
       - source_file: Original filename
    6. Append to output buffer
```

### Output Generation

1. CSV Creation: Rebuild CSV with cleaned data
2. Metadata Attachment: Add processing stats to S3 object metadata
3. Upload: Write to clean bucket with timestamped key
4. Logging: Record success with statistics

## Terraform Module Structure

```
terraform/
├── main.tf              # Root module - orchestrates all modules
├── variables.tf         # Input variables
├── outputs.tf           # Output values
├── provider.tf          # AWS provider configuration
└── modules/
    ├── s3/              # S3 bucket management
    │   ├── main.tf      # Bucket resources
    │   ├── variables.tf # Module inputs
    │   └── outputs.tf   # Module outputs
    ├── iam/             # IAM roles and policies
    │   ├── main.tf      # Role and policy resources
    │   ├── variables.tf # Module inputs
    │   └── outputs.tf   # Module outputs
    └── lambda/          # Lambda function
        ├── main.tf      # Function and log group
        ├── variables.tf # Module inputs
        └── outputs.tf   # Module outputs
```

Module Benefits:
- Reusability across environments
- Clear separation of concerns
- Easy to test individual components
- Simplified maintenance

## Prerequisites

1. AWS Account: Active AWS account with appropriate permissions
2. AWS CLI: Installed and configured
   ```bash
   aws configure
   ```
3. Terraform: Version 1.0 or higher
   ```bash
   terraform version
   ```
4. Python: Version 3.11 for local testing

## Step-by-Step Deployment

### 1. Clone and Navigate

```bash
cd terraform
```

### 2. Configure Variables

Create terraform.tfvars:

```hcl
aws_region           = "us-east-1"
project_name         = "my-etl"
environment          = "dev"
lambda_timeout       = 300
lambda_memory_size   = 512
enable_s3_versioning = true
```

### 3. Initialize Terraform

```bash
terraform init
```

This downloads required providers and initializes modules.

### 4. Validate Configuration

```bash
terraform validate
```

### 5. Plan Deployment

```bash
terraform plan -out=tfplan
```

Review the resources to be created:
- 2 S3 buckets (raw and clean)
- 1 Lambda function
- 1 IAM role with 3 policies
- CloudWatch log group
- S3 event notification
- Lambda permission

### 6. Apply Infrastructure

```bash
terraform apply tfplan
```

Type yes to confirm. Deployment takes approximately 2-3 minutes.

### 7. Verify Deployment

```bash
terraform output
```

You should see bucket names and Lambda function details.

## Testing the Pipeline

### Upload Test File

```bash
# Get bucket name from output
RAW_BUCKET=$(terraform output -raw raw_bucket_name)

# Upload sample CSV
aws s3 cp ../sample_data/input/sample.csv s3://$RAW_BUCKET/
```

### Monitor Processing

```bash
# Get Lambda function name
FUNCTION_NAME=$(terraform output -raw lambda_function_name)

# Tail logs
aws logs tail /aws/lambda/$FUNCTION_NAME --follow
```

### Verify Output

```bash
# Get clean bucket name
CLEAN_BUCKET=$(terraform output -raw clean_bucket_name)

# List processed files
aws s3 ls s3://$CLEAN_BUCKET/processed/

# Download and inspect
aws s3 cp s3://$CLEAN_BUCKET/processed/sample_*.csv ./output.csv
cat output.csv
```

## Troubleshooting

### Lambda Not Triggering

1. Check S3 event notification:
   ```bash
   aws s3api get-bucket-notification-configuration --bucket $RAW_BUCKET
   ```

2. Verify Lambda permission:
   ```bash
   aws lambda get-policy --function-name $FUNCTION_NAME
   ```

### Permission Errors

Check IAM role policies:
```bash
aws iam list-role-policies --role-name my-etl-dev-lambda-role
```

### Lambda Timeout

Increase timeout in terraform.tfvars:
```hcl
lambda_timeout = 600  # 10 minutes
```

Then reapply:
```bash
terraform apply
```

## Security Considerations

### Data Protection
- S3 server-side encryption (AES256)
- TLS in transit (HTTPS only)
- No public bucket access
- Versioning for data recovery

### Access Control
- IAM roles with least privilege
- No hardcoded credentials
- Resource-level permissions
- Service-to-service authentication

### Monitoring
- CloudWatch logs for audit trail
- Failed invocation tracking
- Error alerting (optional)

## Scalability

Current Limits:
- Lambda: 1000 concurrent executions (default)
- S3: Unlimited storage
- Processing: approximately 1000 files/second

Scaling Considerations:
- Large files (greater than 100MB): Increase Lambda memory/timeout
- High volume: Add SQS queue for buffering
- Complex transformations: Use Step Functions
- Multiple file types: Add routing logic

## Cost Analysis

Monthly Estimates (1000 files, 1MB each):

| Service | Usage | Cost |
|---------|-------|------|
| S3 Storage | 2GB | $0.05 |
| S3 Requests | 2000 PUT/GET | $0.01 |
| Lambda Invocations | 1000 | $0.00 (free tier) |
| Lambda Duration | 1000 x 5s | $0.01 |
| CloudWatch Logs | 100MB | $0.05 |
| Total | | approximately $0.12 |

Cost Optimization:
- Use S3 Lifecycle policies to archive old files
- Set CloudWatch log retention to 7 days for dev
- Use Lambda reserved concurrency to control costs
- Enable S3 Intelligent-Tiering for long-term storage
- Reduce log retention
- Optimize Lambda memory
- Batch small files

## Monitoring and Observability

Key Metrics:
- Lambda invocations (count)
- Lambda errors (count)
- Lambda duration (ms)
- S3 bucket size (bytes)
- Processing throughput (files/hour)

Alerting (optional):
- Error rate greater than 5%
- Duration greater than 4 minutes
- Failed invocations

## Disaster Recovery

Backup Strategy:
- S3 versioning enabled
- Cross-region replication (optional)
- Terraform state in S3 (recommended)

Recovery Procedures:
1. Restore from S3 versions
2. Redeploy infrastructure with Terraform
3. Replay failed files from raw bucket

## Cleanup

Remove all resources:

```bash
# Empty S3 buckets first
aws s3 rm s3://$RAW_BUCKET --recursive
aws s3 rm s3://$CLEAN_BUCKET --recursive

# Destroy infrastructure
terraform destroy
```

## Production Considerations

1. State Management: Use S3 backend for Terraform state
2. Secrets: Use AWS Secrets Manager for sensitive data
3. Monitoring: Add CloudWatch alarms for failures
4. VPC: Deploy Lambda in VPC for enhanced security
5. DLQ: Add Dead Letter Queue for failed invocations
6. Versioning: Enable Lambda versioning and aliases

## Optional Enhancements

### 1. DynamoDB Tracking Table

Track processing metadata in DynamoDB for audit and monitoring.

Add to terraform/main.tf:

```hcl
resource "aws_dynamodb_table" "etl_tracking" {
  name           = "${local.name_prefix}-etl-tracking"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "file_id"
  range_key      = "processing_timestamp"

  attribute {
    name = "file_id"
    type = "S"
  }

  attribute {
    name = "processing_timestamp"
    type = "S"
  }

  tags = {
    Name = "${local.name_prefix}-etl-tracking"
  }
}
```

Update IAM policy in modules/iam/main.tf:

```hcl
resource "aws_iam_role_policy" "lambda_dynamodb" {
  name = "${var.name_prefix}-lambda-dynamodb"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:PutItem",
          "dynamodb:GetItem",
          "dynamodb:UpdateItem"
        ]
        Resource = var.dynamodb_table_arn
      }
    ]
  })
}
```

Update Lambda handler:

```python
import boto3
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TRACKING_TABLE'])

# After successful processing
table.put_item(
    Item={
        'file_id': object_key,
        'processing_timestamp': datetime.utcnow().isoformat(),
        'status': 'SUCCESS',
        'rows_processed': stats['rows_processed'],
        'rows_skipped': stats['rows_skipped'],
        'file_size': file_size,
        'processing_duration': processing_time
    }
)
```

### 2. CloudWatch Custom Metrics

Publish custom metrics for monitoring and alerting.

Add to Lambda handler:

```python
import boto3
cloudwatch = boto3.client('cloudwatch')

def publish_metrics(stats: Dict[str, Any]) -> None:
    """Publish custom CloudWatch metrics."""
    cloudwatch.put_metric_data(
        Namespace='ETL/Pipeline',
        MetricData=[
            {
                'MetricName': 'RowsProcessed',
                'Value': stats['rows_processed'],
                'Unit': 'Count',
                'Timestamp': datetime.utcnow()
            },
            {
                'MetricName': 'ProcessingDuration',
                'Value': stats['duration_seconds'],
                'Unit': 'Seconds',
                'Timestamp': datetime.utcnow()
            },
            {
                'MetricName': 'DataQualityScore',
                'Value': calculate_quality_score(stats),
                'Unit': 'Percent',
                'Timestamp': datetime.utcnow()
            }
        ]
    )
```

Add IAM permission:

```hcl
{
  Effect = "Allow"
  Action = [
    "cloudwatch:PutMetricData"
  ]
  Resource = "*"
}
```

### 3. SNS Notifications

Send alerts on processing failures or completion.

Add SNS topic:

```hcl
resource "aws_sns_topic" "etl_alerts" {
  name = "${local.name_prefix}-etl-alerts"
}

resource "aws_sns_topic_subscription" "email" {
  topic_arn = aws_sns_topic.etl_alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}
```

Update Lambda to send notifications:

```python
sns = boto3.client('sns')

def send_alert(subject: str, message: str) -> None:
    """Send SNS notification."""
    sns.publish(
        TopicArn=os.environ['SNS_TOPIC_ARN'],
        Subject=subject,
        Message=message
    )

# On error
except Exception as e:
    send_alert(
        subject=f"ETL Processing Failed: {object_key}",
        message=f"Error: {str(e)}\nFile: {object_key}\nTimestamp: {datetime.utcnow()}"
    )
```

### 4. Data Quality Validation

Add comprehensive data quality checks.

Create lambda/etl_processor/validators.py:

```python
from typing import Dict, List, Any

class DataQualityValidator:
    def __init__(self, rules: Dict[str, Any]):
        self.rules = rules
        self.issues = []
    
    def validate_row(self, row: Dict[str, str], row_num: int) -> bool:
        """Validate a single row against quality rules."""
        is_valid = True
        
        # Check required fields
        for field in self.rules.get('required_fields', []):
            if not row.get(field):
                self.issues.append(f"Row {row_num}: Missing required field '{field}'")
                is_valid = False
        
        # Check data types
        for field, dtype in self.rules.get('data_types', {}).items():
            if row.get(field) and not self._validate_type(row[field], dtype):
                self.issues.append(f"Row {row_num}: Invalid type for '{field}'")
                is_valid = False
        
        # Check value ranges
        for field, range_rule in self.rules.get('ranges', {}).items():
            if row.get(field):
                value = float(row[field])
                if not (range_rule['min'] <= value <= range_rule['max']):
                    self.issues.append(f"Row {row_num}: '{field}' out of range")
                    is_valid = False
        
        return is_valid
    
    def _validate_type(self, value: str, dtype: str) -> bool:
        """Validate value matches expected type."""
        try:
            if dtype == 'int':
                int(value)
            elif dtype == 'float':
                float(value)
            elif dtype == 'email':
                return '@' in value and '.' in value
            return True
        except ValueError:
            return False
```

### 5. VPC Configuration

Deploy Lambda in VPC for enhanced security.

Add VPC resources:

```hcl
resource "aws_vpc" "etl_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true
}

resource "aws_subnet" "private" {
  count             = 2
  vpc_id            = aws_vpc.etl_vpc.id
  cidr_block        = "10.0.${count.index + 1}.0/24"
  availability_zone = data.aws_availability_zones.available.names[count.index]
}

resource "aws_security_group" "lambda_sg" {
  name        = "${local.name_prefix}-lambda-sg"
  vpc_id      = aws_vpc.etl_vpc.id

  egress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
```

Update Lambda configuration:

```hcl
vpc_config {
  subnet_ids         = aws_subnet.private[*].id
  security_group_ids = [aws_security_group.lambda_sg.id]
}
```

### 6. Step Functions Orchestration

Use Step Functions for complex multi-step ETL workflows.

Define state machine:

```hcl
resource "aws_sfn_state_machine" "etl_workflow" {
  name     = "${local.name_prefix}-etl-workflow"
  role_arn = aws_iam_role.step_functions_role.arn

  definition = jsonencode({
    StartAt = "ValidateFile"
    States = {
      ValidateFile = {
        Type     = "Task"
        Resource = aws_lambda_function.validator.arn
        Next     = "TransformData"
      }
      TransformData = {
        Type     = "Task"
        Resource = aws_lambda_function.transformer.arn
        Next     = "LoadData"
      }
      LoadData = {
        Type     = "Task"
        Resource = aws_lambda_function.loader.arn
        End      = true
      }
    }
  })
}
```

These enhancements can be added incrementally based on your requirements.
