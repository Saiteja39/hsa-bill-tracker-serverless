# HSA Bill Tracker (Serverless)

This project demonstrates a serverless pipeline for processing and tracking medical bills using AWS.

## 🚀 Architecture

S3 → Lambda → DynamoDB

## 🛠 Tech Stack

- AWS Lambda (Python)
- Amazon S3 (event triggers)
- DynamoDB
- Python (boto3, regex)

## ⚙️ How it Works

1. Upload a medical bill file to S3
2. S3 triggers a Lambda function
3. Lambda reads the file and extracts:
   - provider name
   - total amount
4. Data is stored in DynamoDB

## 📊 Sample Output

{
  "provider_name": "Reardon Dental Clinic",
  "total_amount": "$245.00",
  "parse_status": "PARSED"
}

## 🔮 Future Enhancements

- OCR using AWS Textract
- EOB (insurance) matching
- HSA reimbursement tracking
- Dashboard visualization

## 🎯 Purpose

Built to explore serverless architecture and real-world document processing use cases.