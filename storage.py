"""Dosyalari ACIK bir URL'ye yukler (S3 / Cloudflare R2 / Backblaze B2 uyumlu).

Seedance ve QR icin foto + reel'in internetten erisilebilir olmasi gerekir.
Gerekli .env degiskenleri: S3_BUCKET, S3_ACCESS_KEY, S3_SECRET_KEY,
S3_ENDPOINT_URL (R2/B2 icin; AWS S3 icin bos birak), S3_PUBLIC_BASE.
"""
import os, mimetypes

S3_ENDPOINT = os.environ.get("S3_ENDPOINT_URL", "")
S3_BUCKET = os.environ.get("S3_BUCKET", "")
S3_KEY = os.environ.get("S3_ACCESS_KEY", "")
S3_SECRET = os.environ.get("S3_SECRET_KEY", "")
S3_PUBLIC_BASE = os.environ.get("S3_PUBLIC_BASE", "")


def _client():
    import boto3
    from botocore.client import Config
    return boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT or None,
        aws_access_key_id=S3_KEY,
        aws_secret_access_key=S3_SECRET,
        config=Config(signature_version="s3v4"),
    )


def upload(local_path: str, key: str = None) -> str:
    """Dosyayi yukler, herkese acik URL'ini doner."""
    key = key or os.path.basename(local_path)
    ctype = mimetypes.guess_type(local_path)[0] or "application/octet-stream"
    extra = {"ContentType": ctype}
    # AWS S3'te public-read; R2'de bucket'i public yapip ACL gondermeyebilirsin.
    if not S3_ENDPOINT:
        extra["ACL"] = "public-read"
    _client().upload_file(local_path, S3_BUCKET, key, ExtraArgs=extra)
    base = S3_PUBLIC_BASE or f"{S3_ENDPOINT}/{S3_BUCKET}"
    return f"{base.rstrip('/')}/{key}"
