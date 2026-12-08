#!/usr/bin/env bash
# OpenTicket backup: SQLite database + uploads -> rclone remote (e.g. Cloudflare R2).
#
# Required tools: python3, tar, gzip, rclone (https://rclone.org).
# Configure rclone once:  rclone config   (remote name defaults to "r2")
#
# Environment variables (defaults shown):
#   DB_PATH        /opt/openticket/data/openticket.db
#   UPLOAD_DIR     /opt/openticket/data/uploads
#   RCLONE_REMOTE  r2:openticket-backups
#   KEEP_DAYS      30
#
# Cron example (nightly 03:00):
#   0 3 * * * DB_PATH=/opt/openticket/data/openticket.db UPLOAD_DIR=/opt/openticket/data/uploads /opt/openticket/backup.sh >> /var/log/openticket-backup.log 2>&1
set -euo pipefail

STAMP="$(date +%Y%m%d-%H%M%S)"
HOST_TAG="$(hostname -s)"
DB_PATH="${DB_PATH:-/opt/openticket/data/openticket.db}"
UPLOAD_DIR="${UPLOAD_DIR:-/opt/openticket/data/uploads}"
RCLONE_REMOTE="${RCLONE_REMOTE:-r2:openticket-backups}"
KEEP_DAYS="${KEEP_DAYS:-30}"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# Consistent SQLite snapshot via the backup API (safe while the app is running).
python3 - "$DB_PATH" "$TMP/openticket-$STAMP.db" <<'PYEOF'
import sqlite3, sys
src, dst = sys.argv[1], sys.argv[2]
with sqlite3.connect(src) as s, sqlite3.connect(dst) as d:
    s.backup(d)
PYEOF
gzip -f "$TMP/openticket-$STAMP.db"

if [ -d "$UPLOAD_DIR" ] && [ -n "$(ls -A "$UPLOAD_DIR" 2>/dev/null)" ]; then
  tar -czf "$TMP/uploads-$STAMP.tar.gz" -C "$(dirname "$UPLOAD_DIR")" "$(basename "$UPLOAD_DIR")"
fi

rclone copy "$TMP" "$RCLONE_REMOTE/$HOST_TAG/" --include "openticket-$STAMP.db.gz" --include "uploads-$STAMP.tar.gz"
rclone delete "$RCLONE_REMOTE/$HOST_TAG/" --min-age "${KEEP_DAYS}d"

echo "$(date -Is) Backup $STAMP uploaded to $RCLONE_REMOTE/$HOST_TAG/"
