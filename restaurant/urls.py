from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("menu/", views.menu, name="menu"),
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:pk>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:pk>/", views.cart_update, name="cart_update"),
    path("checkout/", views.checkout, name="checkout"),
    path("order/<uuid:token>/", views.order_status, name="order_status"),
    path("my-orders/", views.my_orders, name="my_orders"),
    path("signup/", views.signup, name="signup"),
    path("staff/", views.dashboard, name="dashboard"),
    path("staff/orders/", views.order_board, name="order_board"),
    path("staff/orders/<int:pk>/status/", views.order_set_status, name="order_set_status"),
    path("staff/menu/", views.menu_manage, name="menu_manage"),
    path("staff/menu/new/", views.menu_edit, name="menu_new"),
    path("staff/menu/<int:pk>/", views.menu_edit, name="menu_edit"),
    path("staff/menu/<int:pk>/toggle/", views.menu_toggle, name="menu_toggle"),
]
