from django.shortcuts import render
from django.shortcuts import render, redirect, get_object_or_404
from store.models import Product
from .models import Cart, CartItem
from django.core.exceptions import ObjectDoesNotExist
from django.contrib import messages
from django.contrib.auth.decorators import login_required


# Create your views here.
def _cart_id(request):
    cart_id = request.session.session_key
    if not cart_id:
        request.session.create()
        cart_id = request.session.session_key
    return cart_id

def remove_cart(request, product_id):
    """
    Decreases quantity of item in cart, or removes it if quantity becomes 0
    """
    product = get_object_or_404(Product, id=product_id)
    try:
        if request.user.is_authenticated:
            cart = Cart.objects.get(user=request.user)
        else:
            cart = Cart.objects.get(cart_id=_cart_id(request))
            
        cart_item = CartItem.objects.get(product=product, cart=cart)
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
        messages.success(request, 'Cart updated successfully!')
    except (Cart.DoesNotExist, CartItem.DoesNotExist):
        messages.error(request, 'Item not found in cart.')
    
    return redirect('cart:cart_detail')

def remove_cart_item(request, product_id):
    """
    Completely removes an item from cart regardless of quantity
    """
    product = get_object_or_404(Product, id=product_id)
    try:
        if request.user.is_authenticated:
            cart = Cart.objects.get(user=request.user)
        else:
            cart = Cart.objects.get(cart_id=_cart_id(request))
            
        cart_item = CartItem.objects.get(product=product, cart=cart)
        cart_item.delete()
        messages.success(request, 'Product removed from cart!')
    except (Cart.DoesNotExist, CartItem.DoesNotExist):
        messages.error(request, 'Item not found in cart.')
    
    return redirect('cart:cart_detail')

@login_required(login_url='accounts:login')
def cart(request, total=0, quantity=0, cart_items=None):
    try:
        tax = 0
        grand_total = 0
        if request.user.is_authenticated:
            cart = Cart.objects.get(user=request.user)
        else:
            cart = Cart.objects.get(cart_id=_cart_id(request))
            
        cart_items = CartItem.objects.filter(cart=cart)
        for cart_item in cart_items:
            total += cart_item.subtotal
            quantity += cart_item.quantity
        
        tax = (2 * total) / 100  # 2% tax
        grand_total = total + tax
        
    except (ObjectDoesNotExist, Cart.DoesNotExist):
        pass

    context = {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items,
        'tax': tax,
        'grand_total': grand_total,
    }
    return render(request, 'cart/cart.html', context)

@login_required(login_url='accounts:login')
def add_cart(request,product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product,id=product_id)
        cart, created = Cart.objects.get_or_create(user= request.user)
        try:
            quantity = int(request.POST.get('quantity',1))
    
        except ValueError as ve:
            return messages.error(request, ve)
            

        

        exist_item = CartItem.objects.filter(cart=cart,product=product).first()
        login_required
        total_quantity = quantity

        if exist_item:
            total_quantity += exist_item.quantity
        
        if total_quantity > product.stock:
            return redirect('cart:cart_detail')

        if exist_item:
            exist_item.quantity = total_quantity
            exist_item.save()
        else:
            CartItem.objects.create(
                cart=cart,
                product=product,
                quantity=quantity)
        messages.success(request, 'Product added to cart successfully')
        return redirect('cart:cart_detail')
            
    return render(request,'cart/cart.html',product_id=product_id)






                
                