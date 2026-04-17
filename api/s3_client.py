import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
import uuid
from datetime import datetime, timedelta


class S3Client:
    def __init__(self, bucket_name: str, region: str = "us-east-1"):
        self.bucket_name = bucket_name
        self.s3 = boto3.client(
            "s3",
            region_name=region,
            config=Config(signature_version="s3v4")
        )

    def generate_presigned_upload_url(
        self,
        file_key: str,
        content_type: str = "application/octet-stream",
        expiration: int = 3600
    ) -> dict:
        try:
            presigned_url = self.s3.generate_presigned_url(
                "put_object",
                Params={
                    "Bucket": self.bucket_name,
                    "Key": file_key,
                    "ContentType": content_type,
                    "ServerSideEncryption": "AES256"
                },
                ExpiresIn=expiration
            )
            return {
                "upload_url": presigned_url,
                "file_key": file_key,
                "expires_in": expiration
            }
        except ClientError as e:
            raise Exception(f"Failed to generate upload URL: {e}")

    def generate_presigned_download_url(
        self,
        file_key: str,
        expiration: int = 900
    ) -> dict:
        try:
            presigned_url = self.s3.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": self.bucket_name,
                    "Key": file_key
                },
                ExpiresIn=expiration
            )
            return {
                "download_url": presigned_url,
                "file_key": file_key,
                "expires_in": expiration
            }
        except ClientError as e:
            raise Exception(f"Failed to generate download URL: {e}")

    def delete_object(self, file_key: str) -> bool:
        try:
            self.s3.delete_object(Bucket=self.bucket_name, Key=file_key)
            return True
        except ClientError:
            return False

    def list_objects(self, prefix: str = "") -> list:
        try:
            response = self.s3.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            return response.get("Contents", [])
        except ClientError:
            return []

    def ensure_bucket_policy(self, allowed_ips: list = None):
        policy = {
            "Version": "2012-10-17",
            "Id": f"{self.bucket_name}-policy",
            "Statement": [
                {
                    "Sid": "EnforceTLS",
                    "Effect": "Deny",
                    "Principal": "*",
                    "Action": "s3:*",
                    "Resource": f"arn:aws:s3:::{self.bucket_name}/*",
                    "Condition": {"Bool": {"aws:SecureTransport": "false"}}
                }
            ]
        }
        if allowed_ips:
            policy["Statement"].append({
                "Sid": "RestrictByIP",
                "Effect": "Allow",
                "Principal": "*",
                "Action": "s3:GetObject",
                "Resource": f"arn:aws:s3:::{self.bucket_name}/*",
                "Condition": {"IpAddress": {"aws:SourceIp": allowed_ips}}
            })
        self.s3.put_bucket_policy(Bucket=self.bucket_name, Policy=json.dumps(policy))