#!/usr/bin/env python3
"""Send standardized DevSecOps deployment or drift notifications."""

import argparse
import json
import os
import urllib.request
from datetime import datetime, timezone


def build_payload(status: str, environment: str, summary: str) -> dict:
    """Create a generic webhook payload compatible with Slack/Teams connectors."""
    color = "#10B981" if status.upper() == "SUCCESS" else "#EF4444"
    return {
        "title": f"[{status.upper()}] Azure IaC Pipeline - {environment}",
        "themeColor": color,
        "text": summary,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Send pipeline deployment alert.")
    parser.add_argument("--status", required=True, choices=["SUCCESS", "FAILED", "DRIFT"])
    parser.add_argument("--environment", required=True)
    parser.add_argument("--summary", required=True)
    args = parser.parse_args()

    payload = build_payload(args.status, args.environment, args.summary)
    webhook_url = os.getenv("ALERT_WEBHOOK_URL", "").strip()

    if not webhook_url:
        print("ALERT_WEBHOOK_URL not set; printing notification payload:")
        print(json.dumps(payload, indent=2))
        return 0

    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        print(f"Notification sent (HTTP {resp.status}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
