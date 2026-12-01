import json
import uuid
import random
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.db import transaction
from django.utils.translation import gettext as _
from django.contrib.auth.decorators import login_required
from django.contrib import messages 
from products.models import Product
from .models import Order, OrderItem, Payment
from .forms import CheckoutForm

CART_SESSION_ID = 'cart'

def _get_cart(session):
    return session.get(CART_SESSION_ID, {})

def _save_cart(session, cart):
    session[CART_SESSION_ID] = cart
    session.modified = True

@login_required
def checkout(request):
    cart = _get_cart(request.session)
    if not cart:
        return redirect("products:home")

    # prepare items
    items = []
    total = Decimal("0.00")
    product_ids = [int(pid) for pid in cart.keys()] if cart else []
    products = Product.objects.filter(pk__in=product_ids).select_for_update()
    products_map = {p.pk: p for p in products}

    for pid_str, data in cart.items():
        pid = int(pid_str)
        product = products_map.get(pid)
        qty = int(data.get('quantity', 0))
        price = Decimal(data.get('price', '0.00'))
        subtotal = price * qty
        items.append({
            'product': product,
            'quantity': qty,
            'price': price,
            'subtotal': subtotal,
            'title': data.get('title'),
            'sku': data.get('sku'),
        })
        total += subtotal

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # create order and items in an atomic transaction
            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    total_amount=total,
                    shipping_address=form.cleaned_data['address'],
                    notes=form.cleaned_data.get('notes', '')
                )
                for it in items:
                    OrderItem.objects.create(
                        order=order,
                        product=it['product'],
                        title=it['title'],
                        sku=it['sku'],
                        quantity=it['quantity'],
                        price_at_add_time=it['price'],
                    )
                    # reduce stock if product exists
                    if it['product']:
                        # check stock
                        if it['product'].stock < it['quantity']:
                            raise ValueError(_("Insufficient stock for %(name)s") % {"name": it['title']})
                        it['product'].stock -= it['quantity']
                        it['product'].save()
                # create payment record (pending)
                Payment.objects.create(
                    order=order,
                    amount=total,
                    status='pending'
                )

            # return order id to frontend to initiate payment simulation
            return JsonResponse({'success': True, 'order_id': order.id, 'order_number': order.order_number})
        else:
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    else:
        form = CheckoutForm(initial={'full_name': request.user.get_full_name()})
    return render(request, 'orders/checkout.html', {'form': form, 'items': items, 'total': total})

@login_required
@require_POST
def simulate_payment(request):
    """
    Simulate a payment gateway callback. Expects JSON: {'order_id': .., 'force': 'success'/'fail'/None}
    Returns JSON with payment result.
    """
    try:
        payload = json.loads(request.body.decode('utf-8'))
        order_id = int(payload.get('order_id'))
        force = payload.get('force')  # optional: "success" or "fail"
    except Exception:
        return HttpResponseBadRequest("Invalid payload")

    order = get_object_or_404(Order, pk=order_id, user=request.user)

    # simple guard
    if order.payment_status == "success":
        messages.info(request, "This order has already been paid successfully.")
        return redirect("orders:order_list")

    # simulate network/gateway processing
    if force == "success":
        result = True
    elif force == "fail":
        result = False
    else:
        # 85% chance success by default
        result = random.random() < 0.85

    with transaction.atomic():
        payment = getattr(order, 'payment', None)
        if not payment:
            payment = Payment.objects.create(order=order, amount=order.total_amount, status='pending')

        if result:
            payment.status = "success"
            payment.transaction_id = f"SIM-{uuid.uuid4().hex[:12].upper()}"
            order.payment_status = "success"
            order.status = "processing"
            # clear cart from session
            request.session.pop(CART_SESSION_ID, None)
            request.session.modified = True
            messages.success(request, "🎉 Payment successful! Your order is now being processed.")
        else:
            payment.status = "failed"
            order.payment_status = "failed"
            messages.error(request, "❌ Payment failed. Please try again.")

        payment.response = {'simulated': True, 'result': 'success' if result else 'failed'}
        payment.amount = order.total_amount
        payment.save()
        order.save()

    # Redirect to order list so alert appears there
    return redirect("orders:order_list")

@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'orders/order_list.html', {'orders': orders})

@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})
@login_required
def payment_history(request):
    payments = Payment.objects.filter(order__user=request.user).order_by('-created_at')
    return render(request, 'orders/payment_history.html', {'payments': payments})
