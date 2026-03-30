import json
import os
import uuid
import re
from datetime import datetime, timezone
from urllib.parse import unquote_plus

import boto3

s3 = boto3.client("s3")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])


def extract_provider_name(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[0] if lines else None


def extract_total_amount(text):
    patterns = [
        r"TOTAL AMOUNT DUE:\s*\$?(\d+\.\d{2})",
        r"TOTAL AMOUNT:\s*\$?(\d+\.\d{2})",
        r"Total Charges:\s*\$?(\d+\.\d{2})",
        r"Patient Responsibility:\s*\$?(\d+\.\d{2})",
        r"Patient Balance Due:\s*\$?(\d+\.\d{2})"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return f"${match.group(1)}"

    money_matches = re.findall(r"\$?(\d+\.\d{2})", text)
    if money_matches:
        return f"${money_matches[-1]}"

    return None


def lambda_handler(event, context):
    print("Received event:", json.dumps(event))

    for record in event.get("Records", []):
        bucket_name = record["s3"]["bucket"]["name"]
        object_key = unquote_plus(record["s3"]["object"]["key"])
        file_name = object_key.split("/")[-1]

        item = {
            "bill_id": str(uuid.uuid4()),
            "file_name": file_name,
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
            "s3_bucket": bucket_name,
            "s3_key": object_key,
            "parse_status": "UPLOADED"
        }

        try:
            response = s3.get_object(Bucket=bucket_name, Key=object_key)
            file_content = response["Body"].read().decode("utf-8")

            provider_name = extract_provider_name(file_content)
            total_amount = extract_total_amount(file_content)

            item["provider_name"] = provider_name
            item["total_amount"] = total_amount
            item["parse_status"] = "PARSED"

        except Exception as e:
            print(f"Error parsing file {file_name}: {str(e)}")
            item["parse_status"] = "ERROR"
            item["error_message"] = str(e)

        table.put_item(Item=item)
        print(f"Inserted item for {file_name}")

    return {
        "statusCode": 200,
        "body": json.dumps("Success")
    }