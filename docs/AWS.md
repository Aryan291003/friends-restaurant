# Updating the menu on AWS

The app uses PostgreSQL on Amazon RDS; a menu CSV can be kept in Amazon S3.

## One-time setup
```bash
aws s3 mb s3://YOUR-MENU-BUCKET --region ca-central-1
aws s3api put-bucket-versioning --bucket YOUR-MENU-BUCKET \
  --versioning-configuration Status=Enabled
```
1. Create an RDS PostgreSQL instance. Keep it private and allow port 5432 only from your app server.
2. Attach `aws/iam-policy.json` (with your bucket name) to the server's IAM role. Do not put access keys in code.
3. Set the `DB_*` variables from `.env.example`, then run `python manage.py migrate`.

## Ways to update the menu
| Task | How |
|---|---|
| Quick edit | Staff dashboard → Menu manager |
| Bulk update | Edit `menu.csv`, then `MENU_BUCKET=... ./aws/update_menu.sh menu.csv` |
| Direct SQL | Queries in `aws/sql/menu_updates.sql` |

A CSV import adds new dishes and updates existing ones, matched by name. It never deletes;
set `available` to `0` to hide a dish. Renaming a dish creates a new one.
If any row is invalid, nothing is changed.

The import **overwrites** all listed fields, including prices and sold-out flags changed in the
dashboard, so keep the CSV up to date.

## Handy commands
```bash
aws s3 ls s3://YOUR-MENU-BUCKET/menu/history/
python manage.py import_menu s3://YOUR-MENU-BUCKET/menu/history/menu-YYYYMMDD-HHMMSS.csv
aws rds describe-db-instances --query "DBInstances[].Endpoint.Address"
```
