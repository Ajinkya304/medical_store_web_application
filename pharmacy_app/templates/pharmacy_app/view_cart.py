from django.shortcuts import render
from models import Cart

def view_cart(request):
    cart_items = Cart.objects.all()  # or filter by user if needed
    total = sum(item.medicine.price * item.quantity for item in cart_items)
    
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })
