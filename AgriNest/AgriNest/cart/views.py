from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .models import Product
from .cart import Cart

def product_list(request):
    products = Product.objects.all()
    return render(request, 'products/product_list.html', {'products': products})

@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.add(product=product, quantity=1)
    return redirect(request.META.get('HTTP_REFERER', 'cart:product_list'))

def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect('cart:cart_detail')

def cart_detail(request):
    cart = Cart(request)
    return render(request, 'cart/cart_detail.html', {'cart': cart})

def checkout(request):
    cart = Cart(request)
    return render(request, 'cart/checkout.html', {'cart': cart})

def proceed_to_pay(request):
    cart = Cart(request)
    return render(request, 'proceed_to_pay.html', {'cart': cart})

# For demo → preload products (visit once: /seed/)
def seed_products(request):
    if not Product.objects.exists():
        Product.objects.create(name="Rice Bag", price=500, description="25kg Rice", image="https://via.placeholder.com/200")
        Product.objects.create(name="Wheat Bag", price=400, description="20kg Wheat", image="https://via.placeholder.com/200")
        Product.objects.create(name="Sugar Pack", price=300, description="10kg Sugar", image="https://via.placeholder.com/200")
    return redirect('cart:product_list')
def cart_decrease(request, product_id):
    """
    View to decrease the quantity of a product by one.
    """
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    
    # Use the new method from cart.py
    cart.decrease_quantity(product) 
    
    return redirect('cart:cart_detail') # Redirect back to the cart page
