"""Session cart. Only ids and quantities are stored; prices always come from the DB."""
from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings

from .models import MenuItem

KEY = "cart"
CENT = Decimal("0.01")


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.data = dict(self.session.get(KEY, {}))

    def _save(self):
        self.session[KEY] = self.data

    def set(self, item_id, qty):
        qty = max(0, min(qty, settings.MAX_QTY_PER_ITEM))
        if qty:
            self.data[str(item_id)] = qty
        else:
            self.data.pop(str(item_id), None)
        self._save()

    def add(self, item_id, qty=1):
        self.set(item_id, self.data.get(str(item_id), 0) + qty)

    def clear(self):
        self.data = {}
        self._save()

    def lines(self):
        items = MenuItem.objects.filter(pk__in=self.data.keys(), is_available=True).select_related("category")
        return [{"item": i, "qty": self.data[str(i.pk)], "total": i.price * self.data[str(i.pk)]}
                for i in items]

    def __len__(self):
        return sum(self.data.values())


def totals(lines, order_type="pickup"):
    subtotal = sum((l["total"] for l in lines), Decimal("0.00"))
    fee = settings.DELIVERY_FEE if order_type == "delivery" else Decimal("0.00")
    tax = ((subtotal + fee) * settings.TAX_RATE).quantize(CENT, ROUND_HALF_UP)
    return {"subtotal": subtotal, "delivery_fee": fee, "tax": tax, "total": subtotal + fee + tax}
