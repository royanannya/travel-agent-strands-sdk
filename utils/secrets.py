"""AWS Secrets Manager helper for secure API key retrieval."""

import json
import boto3
from botocore.exceptions import ClientError

from config import AWS_REGION


def get_secret(secret_name: str) -> str:
    """
    Fetch API keys securely from AWS Secrets Manager.

    Args:
        secret_name: The name/ARN of the secret in Secrets Manager.

    Returns:
        The API key string stored in the secret.

    Raises:
        ClientError: If the secret cannot be retrieved.
    """
    client = boto3.client("secretsmanager", region_name=AWS_REGION)

    try:
        response = client.get_secret_value(SecretId=secret_name)
        secret_data = json.loads(response["SecretString"])
        return secret_data["api_key"]
    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        if error_code == "ResourceNotFoundException":
            raise ValueError(
                f"Secret '{secret_name}' not found. "
                "Please create it in AWS Secrets Manager."
            ) from e
        raise
