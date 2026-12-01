import json
from decimal import Decimal
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponseBadRequest
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from django.db import models
from django.utils.translation import get_language

from .models import Category, Product, ProductImage

CART_SESSION_ID = 'cart'

# ----------------------------
# Cart Session Helpers
# ----------------------------


def _get_cart(session):
    
    return session.get(CART_SESSION_ID, {})

def _save_cart(session, cart):
    session[CART_SESSION_ID] = cart
    session.modified = True

# ----------------------------
# Homepage
# ----------------------------
def home(request):
    current_language = get_language()
    featured = Product.objects.filter(featured=True, is_active=True)[:8]
    latest = Product.objects.filter(is_active=True).order_by('-created_at')[:12]

    main_category_slugs = ['seeds', 'insecticides', 'pesticides', 'fertilizers',
                           'herbicides', 'farm-equipment', 'fungicides']
    main_categories = Category.objects.filter(slug__in=main_category_slugs).order_by('name')

    category_products = {cat.id: Product.objects.filter(category=cat, is_active=True)[:6]
                         for cat in main_categories}

    context = {
        'featured': featured,
        'latest': latest,
        'categories': main_categories,
        'category_products': category_products,
        'current_language': current_language,
    }
    return render(request, 'products/home.html', context)

# ----------------------------
# Product List
# ----------------------------
def product_list(request):
    current_language = get_language()
    query = request.GET.get('q', '').strip()
    cat_slug = request.GET.get('category')
    season = request.GET.get('season', 'all')
    wholesale = request.GET.get('wholesale')

    qs = Product.objects.filter(is_active=True)

    if query:
        qs = qs.filter(
            models.Q(name__icontains=query) |
            models.Q(description__icontains=query) |
            models.Q(name_te__icontains=query) |
            models.Q(description_te__icontains=query)
        )

    selected_category = None
    if cat_slug:
        try:
            cat = Category.objects.get(slug=cat_slug)
            qs = qs.filter(category=cat)
            selected_category = cat_slug
        except Category.DoesNotExist:
            try:
                qs = qs.filter(category__id=int(cat_slug))
                selected_category = cat_slug
            except:
                pass

    selected_season = season
    if season and season.lower() != 'all':
        qs = qs.filter(season_tag=season.lower())
    else:
        selected_season = 'all'

    is_wholesale = wholesale == '1'
    if is_wholesale:
        qs = qs.filter(is_wholesale=True)

    qs = qs.distinct().select_related('category').order_by('-created_at')

    paginator = Paginator(qs, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.filter(products__is_active=True).distinct().order_by('name')
    seasons = ['kharif', 'rabi', 'zaid', 'all']

    context = {
        'products': page_obj,
        'categories': categories,
        'query': query,
        'selected_category': selected_category,
        'selected_season': selected_season,
        'seasons': seasons,
        'is_wholesale': is_wholesale,
        'page_obj': page_obj,
        'current_language': current_language,
    }
    return render(request, 'products/product_list.html', context)

# ----------------------------
# Product Detail
# ----------------------------
def product_detail(request, pk):
    current_language = get_language()
    product = get_object_or_404(Product, pk=pk, is_active=True)
    images = product.images.all()
    related = Product.objects.filter(category=product.category).exclude(pk=product.pk)[:4]

    context = {
        'product': product,
        'images': images,
        'related': related,
        'current_language': current_language,
    }
    return render(request, 'products/product_detail.html', context)

# ----------------------------
# Add to Cart Page
# ----------------------------
def add_to_cart(request, product_id=None):
    current_language = get_language()
    products = Product.objects.filter(is_active=True)
    product = get_object_or_404(Product, pk=product_id, is_active=True) if product_id else None

    context = {
        'products': products,
        'product': product,
        'current_language': current_language,
    }
    return render(request, 'products/add_product.html', context)

# ----------------------------
# Cart AJAX Endpoints
# ----------------------------
@require_POST
def cart_add_ajax(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
        product_id = str(payload.get('product_id'))
        qty = int(payload.get('quantity', 1))
    except:
        return HttpResponseBadRequest('Invalid JSON')

    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if qty < 1:
        return HttpResponseBadRequest('Quantity must be >= 1')

    cart = _get_cart(request.session)

    if product_id in cart:
       
        cart[product_id]['quantity'] += qty
        total_qty = cart[product_id]['quantity']
        cart[product_id]['price'] = str(product.get_effective_price(total_qty))
    else:
        cart[product_id] = {
            'quantity': qty,
            'price': str(product.get_effective_price(qty)),
            'title': product.get_display_name(),
            'unit': product.unit,
            'sku': product.sku
        }

    _save_cart(request.session, cart)

    total_items = sum(item['quantity'] for item in cart.values())
    total_amount = sum(Decimal(item['price']) * item['quantity'] for item in cart.values())
    subtotal = Decimal(cart[product_id]['price']) * cart[product_id]['quantity']

    return JsonResponse({
        'success': True,
        'cart_item_count': total_items,
        'total': str(total_amount),
        'subtotal': str(subtotal),
    })


@require_POST
def cart_update_ajax(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
        product_id = str(payload.get('product_id'))
        qty = int(payload.get('quantity', 1))
    except:
        return HttpResponseBadRequest('Invalid JSON')

    cart = _get_cart(request.session)
    if product_id not in cart:
        return HttpResponseBadRequest('Product not in cart')

    product = get_object_or_404(Product, pk=product_id)

    if qty <= 0:
        cart.pop(product_id, None)
        subtotal = 0
    else:
        
        cart[product_id]['quantity'] = qty
        cart[product_id]['price'] = str(product.get_effective_price(qty))
        subtotal = Decimal(cart[product_id]['price']) * qty

    _save_cart(request.session, cart)
    total_items = sum(item['quantity'] for item in cart.values())
    total_amount = sum(Decimal(item['price']) * item['quantity'] for item in cart.values())

    return JsonResponse({
        'success': True,
        'cart_item_count': total_items,
        'total': str(total_amount),
        'subtotal': str(subtotal),
    })

@require_POST
def cart_remove_ajax(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
        product_id = str(payload.get('product_id'))
    except:
        return HttpResponseBadRequest('Invalid JSON')

    cart = _get_cart(request.session)
    if product_id in cart:
        cart.pop(product_id)
        _save_cart(request.session, cart)

    total_items = sum(item['quantity'] for item in cart.values())
    total_amount = sum(Decimal(item['price']) * item['quantity'] for item in cart.values())

    return JsonResponse({
        'success': True,
        'cart_item_count': total_items,
        'total': str(total_amount),
    })

# ----------------------------
# View Cart Page
# ----------------------------
def view_cart(request):
    current_language = get_language()
    cart = _get_cart(request.session)

    items = []
    total = Decimal('0.00')

    product_ids = [int(pid) for pid in cart.keys()] if cart else []
    products = Product.objects.filter(pk__in=product_ids)
    products_map = {p.pk: p for p in products}

    for pid_str, data in cart.items():
        pid = int(pid_str)
        product = products_map.get(pid)
        qty = int(data.get('quantity', 0))
        unit_price = Decimal(data.get('price', '0.00'))
        subtotal = unit_price * qty

        if product:
            items.append({
                'product': product,
                'quantity': qty,
                'price': unit_price,
                'subtotal': subtotal,
                'unit': getattr(product, 'unit', 'unit'),
            })
        else:
            items.append({
                'product': None,
                'title': data.get('title'),
                'quantity': qty,
                'price': unit_price,
                'subtotal': subtotal,
                'unit': data.get('unit', 'unit')
            })
        total += subtotal

    context = {
        'items': items,
        'total': total,
        'current_language': current_language,
    }

    return render(request, 'products/cart.html', context)
