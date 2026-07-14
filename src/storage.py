"""Storage backends for multi-cloud support"""

from abc import ABC, abstractmethod
import os
from pathlib import Path


class StorageBackend(ABC):
    """Base class for storage backends"""
    
    @abstractmethod
    async def upload(self, local_path: str, remote_path: str) -> str:
        """Upload file to remote storage"""
        pass
    
    @abstractmethod
    async def download(self, remote_path: str, local_path: str) -> str:
        """Download file from remote storage"""
        pass
    
    @abstractmethod
    async def list(self, prefix: str) -> list[str]:
        """List files with given prefix"""
        pass
    
    @abstractmethod
    async def delete(self, remote_path: str) -> bool:
        """Delete remote file"""
        pass


class LocalStorage(StorageBackend):
    """Local filesystem storage"""
    
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    async def upload(self, local_path: str, remote_path: str) -> str:
        """Copy file to local storage"""
        dest = self.base_path / remote_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        os.system(f"cp {local_path} {dest}")
        return str(dest)
    
    async def download(self, remote_path: str, local_path: str) -> str:
        """Copy file from local storage"""
        src = self.base_path / remote_path
        os.system(f"cp {src} {local_path}")
        return local_path
    
    async def list(self, prefix: str) -> list[str]:
        """List files in local storage"""
        search_path = self.base_path / prefix
        if not search_path.exists():
            return []
        return [str(p.relative_to(self.base_path)) for p in search_path.rglob("*") if p.is_file()]
    
    async def delete(self, remote_path: str) -> bool:
        """Delete file from local storage"""
        file_path = self.base_path / remote_path
        if file_path.exists():
            file_path.unlink()
            return True
        return False


class S3Storage(StorageBackend):
    """AWS S3 / Cloudflare R2 storage"""
    
    def __init__(self, bucket: str, aws_access_key: str, aws_secret_key: str, region: str = "us-east-1"):
        try:
            import boto3
            self.s3_client = boto3.client(
                "s3",
                region_name=region,
                aws_access_key_id=aws_access_key,
                aws_secret_access_key=aws_secret_key,
            )
            self.bucket = bucket
        except ImportError:
            raise ImportError("boto3 not installed. Install with: pip install boto3")
    
    async def upload(self, local_path: str, remote_path: str) -> str:
        """Upload to S3"""
        self.s3_client.upload_file(local_path, self.bucket, remote_path)
        return f"s3://{self.bucket}/{remote_path}"
    
    async def download(self, remote_path: str, local_path: str) -> str:
        """Download from S3"""
        self.s3_client.download_file(self.bucket, remote_path, local_path)
        return local_path
    
    async def list(self, prefix: str) -> list[str]:
        """List S3 objects"""
        response = self.s3_client.list_objects_v2(Bucket=self.bucket, Prefix=prefix)
        return [obj["Key"] for obj in response.get("Contents", [])]
    
    async def delete(self, remote_path: str) -> bool:
        """Delete from S3"""
        self.s3_client.delete_object(Bucket=self.bucket, Key=remote_path)
        return True


class StorageFactory:
    """Factory for creating storage backends"""
    
    @staticmethod
    def create_storage(backend_type: str, **kwargs) -> StorageBackend:
        """Create storage backend instance"""
        if backend_type == "local":
            return LocalStorage(kwargs.get("local_path", "./output"))
        elif backend_type == "s3":
            return S3Storage(
                bucket=kwargs.get("bucket_name"),
                aws_access_key=kwargs.get("aws_access_key"),
                aws_secret_key=kwargs.get("aws_secret_key"),
                region=kwargs.get("aws_region", "us-east-1"),
            )
        else:
            raise ValueError(f"Unsupported storage backend: {backend_type}")
