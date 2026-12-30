from django.conf import settings

from .cart import Cart


def site(request):
    return {"SITE_NAME": settings.RESTAURANT_NAME, "cart_count": len(Cart(request))}
