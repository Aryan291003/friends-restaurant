from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .menu_import import import_menu
from .models import Category, MenuItem, Order


class OrderingTests(TestCase):
    def setUp(self):
        cat = Category.objects.create(name="Curries", slug="curries")
        self.dish = MenuItem.objects.create(category=cat, name="Butter Chicken", price=Decimal("10.00"))
        self.beer = MenuItem.objects.create(category=cat, name="Beer", price=Decimal("8.00"), is_alcoholic=True)

    def add(self, item, qty=2):
        self.client.post(reverse("cart_add", args=[item.pk]), {"qty": qty})

    def checkout(self, **extra):
        data = {"customer_name": "Sam", "phone": "780-555-0100", "order_type": "pickup", **extra}
        return self.client.post(reverse("checkout"), data)

    def test_pages_load(self):
        for name in ["home", "menu", "cart", "login", "signup"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_checkout_calculates_totals_on_server(self):
        self.add(self.dish)
        response = self.checkout(total="0.01")
        order = Order.objects.get()
        self.assertRedirects(response, reverse("order_status", args=[order.token]))
        self.assertEqual(order.total, Decimal("21.00"))

    def test_delivery_fee_and_address(self):
        self.add(self.dish)
        self.checkout(order_type="delivery")
        self.assertFalse(Order.objects.exists())
        self.checkout(order_type="delivery", address="1 Test Ave")
        self.assertEqual(Order.objects.get().total, Decimal("26.24"))

    def test_alcohol_is_dine_in_only(self):
        self.add(self.beer)
        self.checkout(age_confirm="on")
        self.assertFalse(Order.objects.exists())
        self.checkout(order_type="dine_in", table_number=4, age_confirm="on")
        self.assertEqual(Order.objects.count(), 1)

    def test_add_to_cart_requires_post_and_blocks_open_redirect(self):
        url = reverse("cart_add", args=[self.dish.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        response = self.client.post(url, {"next": "https://example.org/"})
        self.assertEqual(response.url, reverse("menu"))

    def test_staff_pages_are_protected(self):
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)
        User.objects.create_user("plain", password="x-Very-long-pass1", is_staff=True)
        self.client.login(username="plain", password="x-Very-long-pass1")
        self.assertEqual(self.client.get(reverse("order_board")).status_code, 403)

    def test_status_must_follow_workflow(self):
        self.add(self.dish)
        self.checkout()
        order = Order.objects.get()
        User.objects.create_superuser("boss", password="x-Very-long-pass1")
        self.client.login(username="boss", password="x-Very-long-pass1")
        url = reverse("order_set_status", args=[order.pk])
        self.client.post(url, {"status": "completed"})
        order.refresh_from_db()
        self.assertEqual(order.status, "received")
        self.client.post(url, {"status": "preparing"})
        order.refresh_from_db()
        self.assertEqual(order.status, "preparing")


class MenuImportTests(TestCase):
    def test_upsert_and_rollback(self):
        header = "category,name,price\n"
        self.assertEqual(import_menu(header + "Breads,Naan,3.99\n"), (1, 0))
        self.assertEqual(import_menu(header + "Breads,Naan,4.25\n"), (0, 1))
        with self.assertRaises(ValueError):
            import_menu(header + "Breads,Naan,9.00\nBreads,Roti,-1\n")
        self.assertEqual(MenuItem.objects.get(name="Naan").price, Decimal("4.25"))
