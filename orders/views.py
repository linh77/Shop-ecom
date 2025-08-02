from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from accounts.models import Address
from carts.models import Cart, CartItem
from orders.models import Order, OrderItem, ShippingAddress


# Create your views here.
@login_required
def order_create(request):
    try:
        cart = Cart.objects.get(user=request.user)
        cart_items = CartItem.objects.filter(cart=cart)
        
        if not cart_items.exists():
            messages.warning(request, 'Your cart is empty!')
            return redirect('cart:cart_detail')
        
        # Get user's default address
        default_address = Address.objects.filter(user=request.user, is_default=True).first()
        
        total = sum(item.subtotal for item in cart_items)
        tax = (2 * total) / 100
        grand_total = total + tax
        
        if request.method == 'POST':
            order = Order.objects.create(
                user=request.user,
                total_price=grand_total
            )
            
            # Use default address if no new address provided
            shipping_data = {
                'full_name': request.POST.get('full_name') or default_address.full_name,
                'phone': request.POST.get('phone') or default_address.phone,
                'address_line1': request.POST.get('address_line1') or default_address.address_line1,
                'address_line2': request.POST.get('address_line2') or default_address.address_line2,
                'city': request.POST.get('city') or default_address.city,
                'state': request.POST.get('state') or default_address.state,
                'postal_code': request.POST.get('postal_code') or default_address.postal_code,
                'country': request.POST.get('country') or default_address.country,
            }
            
            # Create shipping address
            ShippingAddress.objects.create(order=order, **shipping_data)
            
            # Create order items
            for cart_item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    price=cart_item.product.price,
                    quantity=cart_item.quantity
                )
            
            # Clear the cart
            cart_items.delete()
            
            messages.success(request, 'Order placed successfully!')
            return redirect('orders:order_detail', order.id)
        
        context = {
            'cart_items': cart_items,
            'total': total,
            'tax': tax,
            'grand_total': grand_total,
            'default_address': default_address,
        }
        return render(request, 'orders/order.html', context)
        
    except Cart.DoesNotExist:
        messages.warning(request, 'You dont have any active cart!')
        return redirect('store:product_list')

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # Calculate tax and grand total
    tax = (2 * order.total_price) / 100
    order.tax = tax
    order.grand_total = order.total_price + tax
    
    context = {
        'order': order,
    }
    return render(request, 'orders/detail.html', context)

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created')
    return render(request, 'orders/history.html', {'orders': orders})