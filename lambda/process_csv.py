"""
AWS Lambda Function for Serverless CSV Processing Pipeline

This function is triggered when a CSV file is uploaded to S3.
It processes the CSV data and stores it in DynamoDB, then sends 
an email notification via SNS about the processing status.

Author: Automated Pipeline
Purpose: Data ingestion and processing for CSV files
"""

import json
import boto3
import csv
import os
from datetime import datetime
from io import StringIO

# ============================================
# Initialize AWS Service Clients
# ============================================
# boto3 is the AWS SDK for Python - it allows interaction with AWS services
s3_client = boto3.client('s3')          # Client to read files from S3 bucket
dynamodb = boto3.resource('dynamodb')   # Resource to interact with DynamoDB tables
sns_client = boto3.client('sns')        # Client to send email notifications

# ============================================
# Get Configuration from Environment Variables
# ============================================
# These are set by Terraform and passed to Lambda at runtime
DYNAMODB_TABLE = os.environ['DYNAMODB_TABLE']  # Name of the DynamoDB table to store data
SNS_TOPIC_ARN = os.environ['SNS_TOPIC_ARN']    # ARN of SNS topic for notifications

def lambda_handler(event, context):
    """
    Main Lambda handler function - Entry point for Lambda execution
    
    Args:
        event (dict): Contains information about the S3 event that triggered this function
                      Includes bucket name, file key, and other metadata
        context (object): Provides runtime information about the Lambda function
                         (not used in this implementation)
    
    Returns:
        dict: HTTP-style response with statusCode and body
              200 for success, 500 for errors
    """
    
    try:
        # ============================================
        # STEP 1: Extract File Information from S3 Event
        # ============================================
        # When S3 triggers Lambda, it sends event data with file details
        # The event structure is: event['Records'][0]['s3']['bucket']['name']
        bucket = event['Records'][0]['s3']['bucket']['name']  # S3 bucket name
        key = event['Records'][0]['s3']['object']['key']      # S3 object key (file path)
        
        # Log the processing start (visible in CloudWatch Logs)
        print(f"Processing file: {key} from bucket: {bucket}")
        
        # ============================================
        # STEP 2: Download and Read CSV from S3
        # ============================================
        # get_object retrieves the file content from S3
        response = s3_client.get_object(Bucket=bucket, Key=key)
        
        # Read the file content and decode from bytes to string (UTF-8 encoding)
        csv_content = response['Body'].read().decode('utf-8')
        
        # ============================================
        # STEP 3: Parse CSV Content
        # ============================================
        # StringIO converts string to file-like object for csv.DictReader
        # DictReader reads CSV and converts each row to a dictionary
        # Keys = column headers, Values = cell values
        csv_reader = csv.DictReader(StringIO(csv_content))
        
        # ============================================
        # STEP 4: Get Reference to DynamoDB Table
        # ============================================
        # Create a table resource object to interact with DynamoDB
        table = dynamodb.Table(DYNAMODB_TABLE)
        
        # ============================================
        # STEP 5: Process Each Row and Store in DynamoDB
        # ============================================
        records_processed = 0  # Counter to track number of records inserted
        
        # Loop through each row in the CSV file
        for row in csv_reader:
            # Create an item (record) for DynamoDB with metadata
            item = {
                # Create unique ID by combining original ID with timestamp
                # This ensures no duplicates and maintains data lineage
                'id': f"{row.get('id', '')}_{datetime.now().isoformat()}",
                
                # Add timestamp for when this record was processed
                'timestamp': datetime.now().isoformat(),
                
                # Track which file this data came from (data lineage)
                'source_file': key,
                
                # **row unpacks all CSV columns and adds them to the item
                # This preserves all original data from the CSV
                **row  # Spread operator: adds all key-value pairs from row dict
            }
            
            # Insert the item into DynamoDB table
            # put_item is the DynamoDB operation to insert/update records
            table.put_item(Item=item)
            
            # Increment counter for each successfully processed record
            records_processed += 1
        
        # ============================================
        # STEP 6: Send Success Notification via SNS
        # ============================================
        # Create a formatted success message with processing details
        success_message = f"""
        ✅ CSV Processing Successful!
        
        File: {key}
        Bucket: {bucket}
        Records Processed: {records_processed}
        Timestamp: {datetime.now().isoformat()}
        """
        
        # Publish message to SNS topic (sends email to subscribers)
        sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,            # Where to send the notification
            Subject='✅ Data Pipeline Success',  # Email subject line
            Message=success_message             # Email body content
        )
        
        # Log success to CloudWatch
        print(f"Successfully processed {records_processed} records")
        
        # ============================================
        # STEP 7: Return Success Response
        # ============================================
        # Lambda returns an HTTP-style response
        return {
            'statusCode': 200,  # HTTP 200 = Success
            'body': json.dumps({
                'message': 'CSV processed successfully',
                'records_processed': records_processed,
                'file': key
            })
        }
        
    except Exception as e:
        # ============================================
        # ERROR HANDLING: Catch Any Exceptions
        # ============================================
        # If anything goes wrong, catch the error and handle gracefully
        error_message = f"❌ Error processing CSV: {str(e)}"
        print(error_message)  # Log error to CloudWatch
        
        # Send failure notification via SNS to alert administrators
        sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject='❌ Data Pipeline Failed',  # Clear error subject
            Message=f"""
            Error Processing File
            
            File: {key if 'key' in locals() else 'Unknown'}
            Bucket: {bucket if 'bucket' in locals() else 'Unknown'}
            Error: {str(e)}
            Timestamp: {datetime.now().isoformat()}
            """
        )
        
        # Return error response
        return {
            'statusCode': 500,  # HTTP 500 = Internal Server Error
            'body': json.dumps({
                'message': 'Error processing CSV',
                'error': str(e)
            })
        }
