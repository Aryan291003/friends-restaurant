from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, permission_required
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cart import Cart, totals
from .forms import CheckoutForm, MenuItemForm, SignUpForm
from .models import Category, MenuItem, Order, OrderItem


def _int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _back(request, fallback):
    target = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(target, {request.get_host()}, request.is_secure()):
        return redirect(target)
    return redirect(fallback)


# ---------- Customer ----------
def home(request):
    return render(request, "restaurant/home.html", {
        "featured": MenuItem.objects.filter(is_featured=True, is_available=True)
        .select_related("category")[:6],
        "categories": Category.objects.all(),
    })


def menu(request):
    q = request.GET.get("q", "").strip()
    veg = request.GET.get("veg") == "1"
    active = request.GET.get("category", "")
    items = MenuItem.objects.filter(is_available=True).select_related("category")
    if q:
        items = items.filter(Q(name__icontains=q) | Q(description__icontains=q))
    if veg:
        items = items.filter(is_vegetarian=True)
    if active:
        items = items.filter(category__slug=active)
    return render(request, "restaurant/menu.html", {
        "items": items, "categories": Category.objects.all(), "q": q, "veg": veg, "active": active})


@require_POST
def cart_add(request, pk):
    item = get_object_or_404(MenuItem, pk=pk, is_available=True)
    Cart(request).add(item.pk, max(1, _int(request.POST.get("qty"), 1)))
    messages.success(request, f"{item.name} added to your cart.")
    return _back(request, "menu")


@require_POST
def cart_update(request, pk):
    Cart(request).set(pk, _int(request.POST.get("qty")))
    return redirect("cart")


def cart_view(request):
    lines = Cart(request).lines()
    return render(request, "restaurant/cart.html", {"lines": lines, "totals": totals(lines)})


def checkout(request):
    cart = Cart(request)
    lines = cart.lines()
    if not lines:
        messages.info(request, "Your cart is empty.")
        return redirect("menu")
    has_alcohol = any(l["item"].is_alcoholic for l in lines)
    initial = {"order_type": "dine_in" if has_alcohol else "pickup"}
    if request.user.is_authenticated:
        initial["customer_name"] = request.user.get_full_name() or request.user.username
    form = CheckoutForm(request.POST or None, initial=initial, has_alcohol=has_alcohol)

    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            order = form.save(commit=False)
            for field, value in totals(lines, order.order_type).items():
                setattr(order, field, value)
            if request.user.is_authenticated:
                order.user = request.user
            order.save()
            OrderItem.objects.bulk_create([
                OrderItem(order=order, menu_item=l["item"], name=l["item"].name,
                          price=l["item"].price, quantity=l["qty"]) for l in lines])
        cart.clear()
        return redirect("order_status", token=order.token)

    kind = form["order_type"].value() or "pickup"
    return render(request, "restaurant/checkout.html", {
        "form": form, "lines": lines, "totals": totals(lines, kind),
        "delivery_fee": settings.DELIVERY_FEE})


def order_status(request, token):
    # The random UUID in the URL is the access key, so guests can track orders.
    order = get_object_or_404(Order.objects.prefetch_related("items"), token=token)
    steps = [s for s in Order.Status if s != Order.Status.CANCELLED]
    current = steps.index(order.status) if order.status in steps else -1
    return render(request, "restaurant/order_status.html", {
        "order": order, "steps": [(s.label, i <= current) for i, s in enumerate(steps)]})


@login_required
def my_orders(request):
    return render(request, "restaurant/my_orders.html",
                  {"orders": request.user.orders.prefetch_related("items")})


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})


# ---------- Staff ----------
@staff_member_required(login_url="login")
def dashboard(request):
    today = Order.objects.filter(created_at__date=timezone.localdate()).exclude(status="cancelled")
    stats = today.aggregate(count=Count("id"), revenue=Sum("total"))
    top = (OrderItem.objects.filter(order__in=today).values("name")
           .annotate(sold=Sum("quantity")).order_by("-sold")[:5])
    return render(request, "restaurant/dashboard/index.html", {
        "stats": stats, "top": top,
        "open_count": Order.objects.filter(status__in=["received", "preparing", "ready"]).count(),
        "sold_out": MenuItem.objects.filter(is_available=False).count()})


@permission_required("restaurant.change_order", raise_exception=True)
@staff_member_required(login_url="login")
def order_board(request):
    orders = Order.objects.prefetch_related("items")
    columns = [(label, orders.filter(status=value).order_by("created_at"))
               for value, label in Order.Status.choices[:3]]
    return render(request, "restaurant/dashboard/orders.html", {"columns": columns})


@require_POST
@permission_required("restaurant.change_order", raise_exception=True)
@staff_member_required(login_url="login")
def order_set_status(request, pk):
    with transaction.atomic():
        order = get_object_or_404(Order.objects.select_for_update(), pk=pk)
        new = request.POST.get("status")
        if new in dict(order.next_statuses):
            order.status = new
            order.save(update_fields=["status"])
        else:
            messages.error(request, "That status change is not allowed.")
    return redirect("order_board")


@permission_required("restaurant.change_menuitem", raise_exception=True)
@staff_member_required(login_url="login")
def menu_manage(request):
    return render(request, "restaurant/dashboard/menu.html",
                  {"items": MenuItem.objects.select_related("category")})


@permission_required("restaurant.change_menuitem", raise_exception=True)
@staff_member_required(login_url="login")
def menu_edit(request, pk=None):
    item = get_object_or_404(MenuItem, pk=pk) if pk else None
    if item is None and not request.user.has_perm("restaurant.add_menuitem"):
        return redirect("menu_manage")
    form = MenuItemForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Menu item saved.")
        return redirect("menu_manage")
    return render(request, "restaurant/dashboard/menu_form.html", {"form": form, "item": item})


@require_POST
@permission_required("restaurant.change_menuitem", raise_exception=True)
@staff_member_required(login_url="login")
def menu_toggle(request, pk):
    item = get_object_or_404(MenuItem, pk=pk)
    item.is_available = not item.is_available
    item.save(update_fields=["is_available", "updated_at"])
    return redirect("menu_manage")
