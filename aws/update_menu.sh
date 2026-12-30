#!/usr/bin/env bash
# Upload a menu CSV to S3 (keeps a timestamped backup), then import it.
# Usage: MENU_BUCKET=my-bucket ./aws/update_menu.sh [path/to/menu.csv]
# Run from the project root on a machine that can reach your database.
set -euo pipefail
: "${MENU_BUCKET:?Set MENU_BUCKET}"
FILE="${1:-restaurant/data/menu.csv}"

aws s3 cp "$FILE" "s3://$MENU_BUCKET/menu/history/menu-$(date +%Y%m%d-%H%M%S).csv"
aws s3 cp "$FILE" "s3://$MENU_BUCKET/menu/menu.csv"
python manage.py import_menu "s3://$MENU_BUCKET/menu/menu.csv"
