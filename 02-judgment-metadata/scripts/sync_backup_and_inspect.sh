#!/usr/bin/env bash
set -euo pipefail

# Automated placement check, backup, and read-only legacy workbook inspection
# Run from inside jpais-ijc/02-judgment-metadata/ on Dell Precision 7540:
#   bash scripts/sync_backup_and_inspect.sh /path/to/legacy_jpais_workbook.xlsx

WORKBOOK_PATH="${1:-}"
if [[ -z "$WORKBOOK_PATH" || ! -f "$WORKBOOK_PATH" ]]; then
  echo "Usage: bash scripts/sync_backup_and_inspect.sh /path/to/legacy_jpais_workbook.xlsx"
  exit 1
fi

PARENT_DIR="$(cd .. && pwd)"
echo "Checking sibling directories under $PARENT_DIR ..."
for req in "00-governance-and-standards" "01-public-judgment-corpus"; do
  if [[ -d "$PARENT_DIR/$req" ]]; then
    echo "  [OK] Found $PARENT_DIR/$req"
  else
    echo "  [WARN] Missing $PARENT_DIR/$req (unresolved items remain PENDING_GOVERNANCE_APPROVAL)"
  fi
done

mkdir -p backups
TS="$(date -u +%Y%m%dT%H%M%SZ)"
BASENAME="$(basename "$WORKBOOK_PATH")"
BACKUP_FILE="backups/${TS}_${BASENAME}"

cp -p "$WORKBOOK_PATH" "$BACKUP_FILE"
chmod 444 "$BACKUP_FILE"
sha256sum "$WORKBOOK_PATH" "$BACKUP_FILE" > "${BACKUP_FILE}.sha256"
echo "Created immutable backup: $BACKUP_FILE"

python3 -m importers.legacy_workbook_inspector "$WORKBOOK_PATH" --out reports/LEGACY_WORKBOOK_ASSESSMENT.md
echo "Inspection complete. Review reports/LEGACY_WORKBOOK_ASSESSMENT.md before approving importers/import_mapping.py rules."
