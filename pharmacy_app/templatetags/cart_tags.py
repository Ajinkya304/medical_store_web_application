from django import template

register = template.Library()

@register.filter
def cart_total(cart_items):
    total = 0
    for item in cart_items:
        if hasattr(item, 'medicine') and hasattr(item.medicine, 'price'):
            total += item.medicine.price * item.quantity
    return total
