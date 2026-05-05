#!/usr/bin/env python3
"""
ATHENA — AWS S3 Deployment Script
===================================
Uploads all website assets + ATHENA.exe to your S3 bucket.

Usage:
    1. pip install boto3
    2. Set your AWS credentials (see README)
    3. Edit the CONFIG section below
    4. python deploy.py
"""

import os
import sys
import mimetypes
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# =============================================================================
# ⚙️  CONFIG — Edit these values before running
# =============================================================================
BUCKET_NAME     = "athena-voice-assistant-05-05-2026"    # ← your S3 bucket name
REGION          = "ap-south-1"                # ← AWS region (Mumbai for India)
WEBSITE_DIR     = os.path.dirname(__file__)   # root of this repo
EXE_PATH        = os.path.join(WEBSITE_DIR, "release", "ATHENA.exe")
EXE_S3_KEY      = "release/ATHENA.exe"       # S3 path for the .exe

# Files/folders to skip
SKIP_PATTERNS   = {".git", "__pycache__", ".DS_Store", "deploy.py",
                   "AWS_README.md", "implementation_plan.md", "task.md",
                   "walkthrough.md", "release"}

# =============================================================================
# MIME TYPE MAP
# =============================================================================
EXTRA_TYPES = {
    ".html": "text/html",
    ".css":  "text/css",
    ".js":   "application/javascript",
    ".json": "application/json",
    ".png":  "image/png",
    ".jpg":  "image/jpeg",
    ".jpeg": "image/jpeg",
    ".svg":  "image/svg+xml",
    ".ico":  "image/x-icon",
    ".woff": "font/woff",
    ".woff2":"font/woff2",
    ".ttf":  "font/ttf",
    ".txt":  "text/plain",
    ".exe":  "application/octet-stream",
}

def get_mime(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    return EXTRA_TYPES.get(ext, mimetypes.guess_type(file_path)[0] or "application/octet-stream")

# =============================================================================
# S3 HELPERS
# =============================================================================
def create_bucket_if_missing(s3, bucket: str, region: str):
    try:
        s3.head_bucket(Bucket=bucket)
        print(f"  ✓ Bucket '{bucket}' already exists.")
    except ClientError as e:
        if e.response["Error"]["Code"] == "404":
            print(f"  → Creating bucket '{bucket}' in {region}...")
            if region == "us-east-1":
                s3.create_bucket(Bucket=bucket)
            else:
                s3.create_bucket(
                    Bucket=bucket,
                    CreateBucketConfiguration={"LocationConstraint": region}
                )
            print(f"  ✓ Bucket created.")
        else:
            raise


def disable_block_public_access(s3, bucket: str):
    print("  → Disabling block-public-access settings...")
    s3.put_public_access_block(
        Bucket=bucket,
        PublicAccessBlockConfiguration={
            "BlockPublicAcls": False,
            "IgnorePublicAcls": False,
            "BlockPublicPolicy": False,
            "RestrictPublicBuckets": False,
        }
    )
    print("  ✓ Public access unblocked.")


def enable_static_website(s3, bucket: str):
    print("  → Enabling static website hosting...")
    s3.put_bucket_website(
        Bucket=bucket,
        WebsiteConfiguration={
            "IndexDocument": {"Suffix": "index.html"},
            "ErrorDocument": {"Key": "index.html"},
        }
    )
    print("  ✓ Static website hosting enabled.")


def put_public_policy(s3, bucket: str):
    import json
    policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "PublicReadGetObject",
                "Effect": "Allow",
                "Principal": "*",
                "Action": "s3:GetObject",
                "Resource": f"arn:aws:s3:::{bucket}/*"
            }
        ]
    }
    print("  → Applying public-read bucket policy...")
    s3.put_bucket_policy(Bucket=bucket, Policy=json.dumps(policy))
    print("  ✓ Bucket policy applied.")


def upload_file(s3, local_path: str, s3_key: str, bucket: str):
    mime = get_mime(local_path)
    extra = {"ContentType": mime}
    try:
        s3.upload_file(local_path, bucket, s3_key, ExtraArgs=extra)
        print(f"  ✅  {s3_key}  [{mime}]")
    except Exception as e:
        print(f"  ❌  FAILED {s3_key}: {e}")


def collect_website_files(root: str):
    """Walk the website root and collect (local_path, s3_key) pairs."""
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        # Prune skipped dirs in-place
        dirnames[:] = [d for d in dirnames if d not in SKIP_PATTERNS]
        for filename in filenames:
            if filename in SKIP_PATTERNS:
                continue
            local_path = os.path.join(dirpath, filename)
            rel_path   = os.path.relpath(local_path, root).replace("\\", "/")
            files.append((local_path, rel_path))
    return files

# =============================================================================
# MAIN
# =============================================================================
def main():
    print("\n🚀  ATHENA — S3 Deployment")
    print("=" * 50)

    # --- Validate AWS credentials exist
    try:
        s3 = boto3.client("s3", region_name=REGION)
        s3.list_buckets()            # quick creds check
    except NoCredentialsError:
        print("\n❌  No AWS credentials found.")
        print("    Run: aws configure  (or set AWS_ACCESS_KEY_ID + AWS_SECRET_ACCESS_KEY env vars)")
        sys.exit(1)

    # --- Bucket setup
    print("\n[1/4] Setting up S3 bucket...")
    create_bucket_if_missing(s3, BUCKET_NAME, REGION)
    disable_block_public_access(s3, BUCKET_NAME)
    enable_static_website(s3, BUCKET_NAME)
    put_public_policy(s3, BUCKET_NAME)

    # --- Upload website files
    print(f"\n[2/4] Collecting website files from: {WEBSITE_DIR}")
    web_files = collect_website_files(WEBSITE_DIR)
    print(f"  → Found {len(web_files)} files.\n[3/4] Uploading website assets...")
    for local_path, s3_key in web_files:
        upload_file(s3, local_path, s3_key, BUCKET_NAME)

    # --- Upload ATHENA.exe
    print(f"\n[4/4] Uploading ATHENA.exe...")
    if os.path.exists(EXE_PATH):
        upload_file(s3, EXE_PATH, EXE_S3_KEY, BUCKET_NAME)
    else:
        print(f"  ⚠️   ATHENA.exe not found at: {EXE_PATH}")
        print(f"       Place your ATHENA.exe in the 'release/' folder and re-run.")

    # --- Done
    website_url = f"http://{BUCKET_NAME}.s3-website.{REGION}.amazonaws.com"
    print("\n" + "=" * 50)
    print("✅  Deployment complete!")
    print(f"🌐  Website URL : {website_url}")
    print(f"📦  EXE URL     : https://{BUCKET_NAME}.s3.{REGION}.amazonaws.com/{EXE_S3_KEY}")
    print("\n📝  Next steps:")
    print("    1. Copy the EXE URL above into js/app.js  → ATHENA_DOWNLOAD_URL")
    print("    2. Update Firebase config in js/app.js")
    print("    3. (Optional) Point a custom domain via CloudFront or Route 53")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    main()
