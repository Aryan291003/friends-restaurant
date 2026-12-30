from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create the 'Restaurant Staff' group with order and menu permissions."

    def handle(self, *args, **options):
        group, _ = Group.objects.get_or_create(name="Restaurant Staff")
        group.permissions.set(Permission.objects.filter(
            content_type__app_label="restaurant",
            codename__in=["view_order", "change_order", "view_menuitem",
                          "add_menuitem", "change_menuitem", "view_category"]))
        self.stdout.write(self.style.SUCCESS("Group 'Restaurant Staff' is ready."))
