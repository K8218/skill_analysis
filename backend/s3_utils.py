import boto3
import os
from dotenv import load_dotenv
from botocore.exceptions import ClientError

load_dotenv()

s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)

BUCKET = os.getenv("S3_BUCKET")

def list_pdfs():
    """List all PDF files in the S3 bucket"""
    pdf_keys = []
    try:
        response = s3.list_objects_v2(Bucket=BUCKET)
        if "Contents" in response:
            for obj in response["Contents"]:
                if obj["Key"].lower().endswith(".pdf"):
                    pdf_keys.append(obj["Key"])
    except ClientError as e:
        raise Exception(f"Error listing files in S3: {e}")
    return pdf_keys

def get_pdf_bytes(pdf_key: str):
    """Get PDF content as bytes"""
    try:
        response = s3.get_object(Bucket=BUCKET, Key=pdf_key)
        return response['Body'].read()
    except ClientError as e:
        if e.response['Error']['Code'] == "NoSuchKey":
            raise Exception(f"File not found in S3: {pdf_key}")
        else:
            raise
