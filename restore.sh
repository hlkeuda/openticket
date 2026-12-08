#!/usr/bin/env bash
# OpenTicket restore from a backup made by backup.sh.
#
# Usage:
#   restore.sh <backup.db.gz> [uploads.tar.gz]
#
# Example (after copying the newest files from rclone to /tmp):
#   rclone copy "r2:openticket-backups/myhost/" /tmp/restore
#   DB_PATH=/opt/openticket/data/openticket.db \
#   UPLOAD_DIR=/opt/openticket/data/uploads \
#   STOP_CMD="docker compose -f /opt/openticket/docker-compose.yml stop openticket" \
#   START_CMD="docker compose -f /opt/openticket/docker-compose.yml start openticket" \
#   restore.sh /tmp/restore/openticket-20260101-030000.db.gz /tmp/restore/uploads-20260101-030000.tar.gz
set -euo pipefail

DB_GZ="${1:?usage: restore.sh <backup.db.gz> [uploads.tar.gz]}"
UPLOADS_TGZ="${2:-}"
DB_PATH="${DB_PATH:-/opt/openticket/data/openticket.db}"
UPLOAD_DIR="${UPLOAD_DIR:-/opt/openticket/data/uploads}"
STOP_CMD="${STOP_CMD:-}"
START_CMD="${START_CMD:-}"

[ -f "$DB_GZ" ] || { echo "No such file: $DB_GZ"; exit 1; }

[ -n "$STOP_CMD" ] && sh -c "$STOP_CMD"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

gunzip -c "$DB_GZ" > "$TMP/openticket.db"
mkdir -p "$(dirname "$DB_PATH")"
cp "$TMP/openticket.db" "$DB_PATH"

if [ -n "$UPLOADS_TGZ" ]; then
  [ -f "$UPLOADS_TGZ" ] || { echo "No such file: $UPLOADS_TGZ"; exit 1; }
  mkdir -p "$(dirname "$UPLOAD_DIR")"
  tar -xzf "$UPLOADS_TGZ" -C "$(dirname "$UPLOAD_DIR")"
fi

# Sanity check the restored database.
python3 - "$DB_PATH" <<'PYEOF'
import sqlite3, sys
with sqlite3.connect(sys.argv[1]) as c:
    n = c.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    print(f"OK: database opens, {n} tickets present")
PYEOF

[ -n "$START_CMD" ] && sh -c "$START_CMD"
echo "Restore finished."
