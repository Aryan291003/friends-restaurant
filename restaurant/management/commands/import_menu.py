from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from restaurant.menu_import import import_menu


class Command(BaseCommand):
    help = "Import/update the menu from a local CSV or an S3 object (s3://bucket/key)."

    def add_arguments(self, parser):
        parser.add_argument("source", nargs="?", default="restaurant/data/menu.csv")

    def handle(self, *args, source, **options):
        try:
            if source.startswith("s3://"):
                import boto3

                bucket, _, key = source[5:].partition("/")
                body = boto3.client("s3").get_object(Bucket=bucket, Key=key)["Body"]
                text = body.read().decode("utf-8-sig")
            else:
                text = Path(source).read_text(encoding="utf-8-sig")
            created, updated = import_menu(text)
        except Exception as exc:
            raise CommandError(f"Import failed, nothing changed. {exc}") from exc
        self.stdout.write(self.style.SUCCESS(f"Menu imported: {created} new, {updated} updated."))
