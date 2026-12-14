#!/usr/bin/env bash
set -uo pipefail

TARGET_DIR="${1:-.}"

if [[ ! -d "$TARGET_DIR" ]]; then
  echo "Target directory does not exist: $TARGET_DIR" >&2
  exit 2
fi

echo "Running Terraform drift check in: $TARGET_DIR"
terraform -chdir="$TARGET_DIR" init -input=false >/dev/null

set +e
terraform -chdir="$TARGET_DIR" plan -detailed-exitcode -input=false -out=drift.tfplan
EXIT_CODE=$?
set -e

case "$EXIT_CODE" in
  0)
    echo "NO DRIFT: Infrastructure matches remote state."
    rm -f "$TARGET_DIR/drift.tfplan"
    exit 0
    ;;
  2)
    echo "DRIFT DETECTED: Out-of-band infrastructure changes found!"
    terraform -chdir="$TARGET_DIR" show -json drift.tfplan > drift-report.json || true
    rm -f "$TARGET_DIR/drift.tfplan"
    exit 2
    ;;
  *)
    echo "ERROR: Terraform plan failed with exit code $EXIT_CODE." >&2
    exit "$EXIT_CODE"
    ;;
esac
