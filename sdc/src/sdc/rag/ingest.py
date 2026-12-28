"""Upload SOPs to S3 and start a Knowledge Base ingestion job (increment 2.3).

Usage: uv run python -m sdc.rag.ingest --bucket <bucket> --kb-id <id> --data-source-id <id>
"""

import argparse
from pathlib import Path

import boto3

from sdc.config import get_settings


def upload_sops(sop_dir: Path, bucket: str, prefix: str = "sops/") -> int:
    s3 = boto3.client("s3", region_name=get_settings().aws_region)
    count = 0
    for path in sorted(sop_dir.glob("*")):
        if path.suffix in {".md", ".pdf", ".txt"}:
            s3.upload_file(str(path), bucket, f"{prefix}{path.name}")
            count += 1
    return count


def start_ingestion(kb_id: str, data_source_id: str) -> str:
    agent = boto3.client("bedrock-agent", region_name=get_settings().aws_region)
    job = agent.start_ingestion_job(knowledgeBaseId=kb_id, dataSourceId=data_source_id)
    return job["ingestionJob"]["ingestionJobId"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--kb-id", required=True)
    parser.add_argument("--data-source-id", required=True)
    parser.add_argument("--sop-dir", type=Path, default=get_settings().data_dir / "sops")
    args = parser.parse_args()
    print(f"uploaded {upload_sops(args.sop_dir, args.bucket)} SOPs")
    print(f"ingestion job {start_ingestion(args.kb_id, args.data_source_id)} started")


if __name__ == "__main__":
    main()
