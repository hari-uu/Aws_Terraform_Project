# Serverless CSV Data Pipeline on AWS

A production-ready serverless data pipeline built with **Terraform** and **AWS** that automatically processes CSV files uploaded to S3, stores the data in DynamoDB, and sends notifications via SNS.

## 🎯 Project Overview

This project demonstrates a complete **event-driven serverless architecture** using AWS managed services. Perfect for showcasing Infrastructure as Code (IaC) skills on your resume!

### Data Flow
```
CSV Upload to S3 → Lambda Triggered → Process CSV → Store in DynamoDB → SNS Notification
```

## 🏗️ Architecture

```
┌─────────────┐
│   S3 Bucket │  (CSV Upload)
└──────┬──────┘
       │ Event Trigger
       ▼
┌─────────────┐
│   Lambda    │  (Process CSV)
└──────┬──────┘
       │
       ├──────────────┐
       │              │
       ▼              ▼
┌─────────────┐  ┌──────────┐
│  DynamoDB   │  │   SNS    │
│   Table     │  │  Topic   │
└─────────────┘  └────┬─────┘
                      │
                      ▼
                 📧 Email
```

## 🚀 AWS Services Used

- **S3** - File storage and event triggering
- **Lambda** - Serverless compute for processing
- **DynamoDB** - NoSQL database for storing processed data
- **SNS** - Notification service for success/failure alerts
- **CloudWatch** - Logging and monitoring
- **IAM** - Security and access management

## 📋 Prerequisites

- **AWS Account** with appropriate permissions
- **AWS CLI** configured (`aws configure`)
- **Terraform** >= 1.6.0 ([Install](https://www.terraform.io/downloads))
- **Python** 3.11+ (for Lambda function)

## 🔧 Setup Instructions

### 1. Clone or Download the Project

```bash
cd terraform-serverless-pipeline
```

### 2. Update Configuration

Edit `terraform.tfvars` and update your email:

```hcl
notification_email = "your-actual-email@example.com"
```

### 3. Initialize Terraform

```bash
terraform init
```

### 4. Review the Plan

```bash
terraform plan
```

### 5. Deploy Infrastructure

```bash
terraform apply
```

Type `yes` when prompted to create resources.

### 6. Confirm SNS Subscription

⚠️ **Important**: Check your email and confirm the SNS subscription!

## 🧪 Testing the Pipeline

### Upload Sample CSV

After deployment, Terraform will output the S3 bucket name. Upload the sample CSV:

```bash
# Get the bucket name
terraform output s3_bucket_name

# Upload sample file
aws s3 cp sample_data.csv s3://YOUR-BUCKET-NAME/sample_data.csv
```

Or use the AWS Console:
1. Go to S3 → Your bucket
2. Upload `sample_data.csv`
3. Wait ~10-30 seconds

### Verify Results

**Check DynamoDB:**
```bash
aws dynamodb scan --table-name $(terraform output -raw dynamodb_table_name)
```

**Check Lambda Logs:**
```bash
aws logs tail /aws/lambda/$(terraform output -raw lambda_function_name) --follow
```

**Check Email:**
You should receive an email notification with processing details!

## 📊 What You'll See

✅ Lambda function processes the CSV  
✅ Data inserted into DynamoDB table  
✅ Email notification sent via SNS  
✅ CloudWatch logs captured  

## 🗑️ Cleanup

To avoid AWS charges, destroy all resources:

```bash
terraform destroy
```

Type `yes` to confirm deletion.

## 📁 Project Structure

```
terraform-serverless-pipeline/
├── lambda/
│   ├── process_csv.py        # Python Lambda function
│   └── requirements.txt       # Python dependencies
├── main.tf                    # Main infrastructure resources
├── variables.tf               # Input variables
├── outputs.tf                 # Output values
├── providers.tf               # AWS provider configuration
├── terraform.tfvars           # Variable values (customize this)
├── sample_data.csv            # Test data file
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## 🔐 Security Features

✅ **IAM Least Privilege** - Lambda has minimal required permissions  
✅ **S3 Versioning** - File history and recovery  
✅ **Encryption** - Default AWS encryption at rest  
✅ **CloudWatch Logging** - All Lambda invocations logged  
✅ **Error Handling** - Try-catch blocks with SNS alerts  

## 💰 Cost Estimate

This project uses AWS Free Tier eligible services:

- **Lambda**: 1M free requests/month
- **DynamoDB**: 25GB free storage
- **S3**: 5GB free storage
- **SNS**: 1,000 free notifications
- **CloudWatch**: 5GB free logs

**Estimated monthly cost**: ~$0-2 (within free tier limits)

## 📈 Terraform Concepts Demonstrated

✅ Resource creation (S3, Lambda, DynamoDB, SNS, IAM)  
✅ Data sources (`aws_caller_identity`, `archive_file`)  
✅ Variables and outputs  
✅ Resource dependencies (`depends_on`)  
✅ IAM roles and policies (inline policies)  
✅ Lambda deployment (ZIP packaging)  
✅ S3 event notifications  
✅ Environment variables for Lambda  
✅ CloudWatch log groups  
✅ Tags and naming conventions  

## 🎓 Interview Talking Points

When discussing this project in interviews:

1. **Event-Driven Architecture**: S3 events trigger Lambda automatically
2. **Serverless Benefits**: No server management, auto-scaling, pay-per-use
3. **Infrastructure as Code**: Entire stack deployed with Terraform
4. **Security Best Practices**: IAM least privilege, encryption
5. **Monitoring & Alerting**: CloudWatch logs + SNS notifications
6. **Cost Optimization**: Pay only for what you use, no idle resources
7. **Scalability**: Handles 1 or 1,000 files without code changes

## 🛠️ Customization Ideas

- Add S3 lifecycle policies for archival
- Implement DLQ (Dead Letter Queue) for failed Lambda invocations
- Add API Gateway to trigger pipeline via REST API
- Use Step Functions for complex multi-step workflows
- Add data validation and error handling
- Implement cross-region replication
- Add CloudWatch dashboards and alarms

## 📝 Lambda Function Logic

The Python Lambda function:
1. Extracts S3 bucket and file info from event
2. Downloads CSV file from S3
3. Parses CSV using Python's csv module
4. Adds metadata (timestamp, source file)
5. Inserts each row into DynamoDB
6. Sends success/failure notification via SNS
7. Logs everything to CloudWatch

## 🐛 Troubleshooting

**Issue**: Lambda not triggered  
**Fix**: Check S3 event notification is configured, verify Lambda permissions

**Issue**: DynamoDB write errors  
**Fix**: Verify IAM role has `dynamodb:PutItem` permission

**Issue**: No email received  
**Fix**: Confirm SNS subscription in your email

**Issue**: Lambda timeout  
**Fix**: Increase `lambda_timeout` in `terraform.tfvars`

## 📚 Resources

- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [AWS Lambda with Python](https://docs.aws.amazon.com/lambda/latest/dg/python-handler.html)
- [DynamoDB with Boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/dynamodb.html)

## 👨‍💻 Author

**[Your Name]**  
LinkedIn: [Your LinkedIn Profile]  
GitHub: [Your GitHub Profile]

---

## ⭐ Why This Project Stands Out

✅ **Production-Ready**: Not a toy project, actual working infrastructure  
✅ **Best Practices**: Security, monitoring, error handling included  
✅ **Fully Automated**: One command deploys entire stack  
✅ **Well Documented**: Clear README and inline code comments  
✅ **Resume-Worthy**: Demonstrates multiple in-demand skills  

**Perfect for**: DevOps Engineer, Cloud Engineer, Platform Engineer, SRE roles

---

Built with ❤️ using Terraform and AWS
