import json
import csv
import io
import os
import logging
from datetime import datetime
from typing import Dict, List, Any
import boto3
from botocore.exceptions import ClientError
from utils import validate_csv_structure, clean_row, generate_metadata

# Configure logging
logger = logging.getLogger()
logger.setLevel(os.environ.get('LOG_LEVEL', 'INFO'))

# Initialize S3 client
s3_client = boto3.client('s3')

# Environment variables
RAW_BUCKET = os.environ.get('RAW_BUCKET_NAME')
CLEAN_BUCKET = os.environ.get('CLEAN_BUCKET_NAME')


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Main Lambda handler for ETL processing.
    
    Args:
        event: S3 event notification
        context: Lambda context object
        
    Returns:
        Response dictionary with status and details
    """
    logger.info(f"Received event: {json.dumps(event)}")
    
    try:
        # Extract S3 event details
        record = event['Records'][0]
        bucket_name = record['s3']['bucket']['name']
        object_key = record['s3']['object']['key']
        file_size = record['s3']['object']['size']
        
        logger.info(f"Processing file: s3://{bucket_name}/{object_key} (size: {file_size} bytes)")
        
        # Validate bucket
        if bucket_name != RAW_BUCKET:
            raise ValueError(f"Unexpected bucket: {bucket_name}. Expected: {RAW_BUCKET}")
        
        # Extract data from S3
        raw_data = extract_from_s3(bucket_name, object_key)
        
        # Transform data
        transformed_data, stats = transform_data(raw_data, object_key)
        
        # Load to clean bucket
        output_key = generate_output_key(object_key)
        load_to_s3(transformed_data, CLEAN_BUCKET, output_key, stats)
        
        logger.info(f"Successfully processed {stats['rows_processed']} rows")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'ETL processing completed successfully',
                'input_file': object_key,
                'output_file': output_key,
                'statistics': stats
            })
        }
        
    except Exception as e:
        logger.error(f"Error processing file: {str(e)}", exc_info=True)
        return {
            'statusCode': 500,
            'body': json.dumps({
                'message': 'ETL processing failed',
                'error': str(e)
            })
        }


def extract_from_s3(bucket: str, key: str) -> str:
    """
    Extract CSV file from S3 bucket.
    
    Args:
        bucket: S3 bucket name
        key: S3 object key
        
    Returns:
        Raw CSV data as string
    """
    try:
        logger.info(f"Extracting data from s3://{bucket}/{key}")
        response = s3_client.get_object(Bucket=bucket, Key=key)
        raw_data = response['Body'].read().decode('utf-8')
        
        # Validate file is not empty
        if not raw_data.strip():
            raise ValueError("CSV file is empty")
            
        return raw_data
        
    except ClientError as e:
        logger.error(f"S3 extraction error: {e}")
        raise
    except UnicodeDecodeError as e:
        logger.error(f"File encoding error: {e}")
        raise ValueError("File must be UTF-8 encoded")


def transform_data(raw_data: str, filename: str) -> tuple[str, Dict[str, Any]]:
    """
    Transform and clean CSV data.
    
    Args:
        raw_data: Raw CSV string
        filename: Original filename for logging
        
    Returns:
        Tuple of (transformed CSV string, statistics dict)
    """
    logger.info("Starting data transformation")
    
    # Parse CSV
    csv_reader = csv.DictReader(io.StringIO(raw_data))
    
    # Validate structure
    fieldnames = csv_reader.fieldnames
    if not fieldnames:
        raise ValueError("CSV file has no headers")
    
    validate_csv_structure(fieldnames)
    
    # Transform rows
    transformed_rows = []
    rows_processed = 0
    rows_skipped = 0
    
    for row_num, row in enumerate(csv_reader, start=2):  # Start at 2 (after header)
        try:
            cleaned_row = clean_row(row)
            
            # Skip rows with all empty values
            if all(not value for value in cleaned_row.values()):
                rows_skipped += 1
                logger.debug(f"Skipping empty row {row_num}")
                continue
            
            # Add processing metadata
            cleaned_row['processed_at'] = datetime.utcnow().isoformat()
            cleaned_row['source_file'] = filename
            
            transformed_rows.append(cleaned_row)
            rows_processed += 1
            
        except Exception as e:
            logger.warning(f"Error processing row {row_num}: {e}")
            rows_skipped += 1
    
    # Convert back to CSV
    if not transformed_rows:
        raise ValueError("No valid rows to process after transformation")
    
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(transformed_rows[0].keys()))
    writer.writeheader()
    writer.writerows(transformed_rows)
    
    stats = {
        'rows_processed': rows_processed,
        'rows_skipped': rows_skipped,
        'total_rows': rows_processed + rows_skipped,
        'columns': len(fieldnames),
        'processing_timestamp': datetime.utcnow().isoformat()
    }
    
    logger.info(f"Transformation complete: {stats}")
    
    return output.getvalue(), stats


def load_to_s3(data: str, bucket: str, key: str, metadata: Dict[str, Any]) -> None:
    """
    Load transformed data to S3 clean bucket.
    
    Args:
        data: Transformed CSV string
        bucket: Target S3 bucket
        key: Target S3 object key
        metadata: Processing metadata
    """
    try:
        logger.info(f"Loading data to s3://{bucket}/{key}")
        
        # Convert metadata to string format for S3 metadata
        s3_metadata = {k: str(v) for k, v in metadata.items()}
        
        s3_client.put_object(
            Bucket=bucket,
            Key=key,
            Body=data.encode('utf-8'),
            ContentType='text/csv',
            Metadata=s3_metadata
        )
        
        logger.info(f"Successfully loaded {len(data)} bytes to S3")
        
    except ClientError as e:
        logger.error(f"S3 load error: {e}")
        raise


def generate_output_key(input_key: str) -> str:
    """
    Generate output S3 key with timestamp.
    
    Args:
        input_key: Original input file key
        
    Returns:
        Output key with processed/ prefix and timestamp
    """
    timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
    filename = input_key.split('/')[-1].replace('.csv', '')
    return f"processed/{filename}_{timestamp}.csv"
