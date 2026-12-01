from decimal import Decimal
from .models import Product

class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get('cart')
        if not cart:
            cart = self.session['cart'] = {}
        self.cart = cart

    def add(self, product, quantity=1):
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {'quantity': 0, 'price': str(product.price)}
        self.cart[product_id]['quantity'] += quantity
        self.save()

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        for product in products:
            item = self.cart[str(product.id)]
            item['product'] = product
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['quantity']
            yield item

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())

    def clear(self):
        self.session['cart'] = {}
        self.save()

    def get_total_price(self):
    
    # Fix: Use Decimal() conversion to ensure correct arithmetic
    # The sum should be: (item_price * item_quantity) for every item
        return sum(
            Decimal(item['price']) * item['quantity']
            for item in self.cart.values()
        )
    def decrease_quantity(self, product):
        product_id = str(product.id)
    
        if product_id in self.cart:
         # Decrease the quantity by 1
            self.cart[product_id]['quantity'] -= 1
        
        # Check if quantity drops to zero
            if self.cart[product_id]['quantity'] <= 0:
                del self.cart[product_id]
        
            self.save() 