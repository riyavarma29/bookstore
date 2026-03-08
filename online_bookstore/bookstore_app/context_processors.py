from django.db import models
from .models import Cart

def cart_count(request):
    """
    Returns total quantity of items in the cart.
    Always returns 0 if cart is empty.
    """
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        total = cart.items.aggregate(total=models.Sum('quantity')).get('total')
        # Defensive: handle None
        count = total if total is not None else 0
    else:
        count = 0
    return {'cart_count': count}
