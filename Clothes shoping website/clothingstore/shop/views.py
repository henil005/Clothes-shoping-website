from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib.auth import authenticate, login
from decimal import Decimal
from .models import Product, Category, Coupon
from .forms import RegisterForm
from .models import Product, Category
# Home page with category filter
def home(request):
    selected_category = request.GET.get('category')
    search_query = request.GET.get('q')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    categories = Category.objects.all()

    products = Product.objects.all()

    if selected_category:
        products = products.filter(category__name=selected_category)

    if search_query:
        products = products.filter(title__icontains=search_query)

    if min_price:
        products = products.filter(price__gte=min_price)

    if max_price:
        products = products.filter(price__lte=max_price)

    return render(request, 'shop/home.html', {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
        'search_query': search_query,
        'min_price': min_price,
        'max_price': max_price,
    })



# Register new user
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Signup successful! Welcome.')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'shop/register.html', {'form': form})


# User profile page
@login_required
def profile_view(request):
    return render(request, 'shop/profile.html')  # You need to create this template

from django.views.decorators.http import require_POST
# Add item to cart
@require_POST
@login_required
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    request.session['cart'] = cart
    messages.success(request, "Product added to cart.")
    return redirect(request.META.get('HTTP_REFERER', 'home'))



# View cart with coupon and discount applied

@login_required
def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = Decimal('0.00')

    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            subtotal = product.price * quantity
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
            })
            total += subtotal
        except Product.DoesNotExist:
            continue

    discount = Decimal('0.00')
    coupon_id = request.session.get('coupon_id')
    if coupon_id:
        try:
            coupon = Coupon.objects.get(id=coupon_id)
            discount = (Decimal(coupon.discount) / Decimal('100')) * total
        except Coupon.DoesNotExist:
            pass

    final_total = total - discount

    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total': total,
        'discount': discount,
        'final_total': final_total,
    })



# Remove item from cart
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    product_id_str = str(product_id)
    if product_id_str in cart:
        del cart[product_id_str]
        request.session['cart'] = cart
        messages.success(request, "Item removed from cart.")
    else:
        messages.warning(request, "Item not found in cart.")

    return redirect('view_cart')


# Filter products by category ID (used on product list page)
def filtered_products(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category)
    return render(request, 'shop/product_list.html', {
        'products': products,
        'title': category.name,
    })


# Apply coupon code to cart
def apply_coupon(request):
    code = request.POST.get('coupon_code')
    now = timezone.now()

    try:
        coupon = Coupon.objects.get(code__iexact=code, valid_from__lte=now, valid_to__gte=now, active=True)
        request.session['coupon_id'] = coupon.id
        messages.success(request, f"Coupon '{coupon.code}' applied successfully!")
    except Coupon.DoesNotExist:
        request.session['coupon_id'] = None
        messages.error(request, "Invalid or expired coupon.")

    return redirect('view_cart')




# from django.shortcuts import render, redirect
from django.shortcuts import render, redirect
from django.contrib import messages

from .models import Order, OrderItem, Product
def place_order(request):
    if request.method == "POST":
        cart = request.session.get('cart', {})
        payment_method = request.POST.get("payment_method")

        if not payment_method:
            messages.error(request, "Please select a payment method.")
            return redirect('view_cart')

        total = 0
        discount = 0
        coupon_id = request.session.get('coupon_id')

        # Calculate total
        for product_id, quantity in cart.items():
            try:
                product = Product.objects.get(id=product_id)
                subtotal = product.price * quantity
                total += subtotal
            except Product.DoesNotExist:
                continue

        # Apply discount if coupon exists
        if coupon_id:
            try:
                coupon = Coupon.objects.get(id=coupon_id)
                discount = (Decimal(coupon.discount) / Decimal(100)) * total
            except Coupon.DoesNotExist:
                coupon_id = None  # invalid coupon

        final_total = total - discount

        # Create the order
        order = Order.objects.create(
            user=request.user,
            payment_method=payment_method,
            total=final_total,
            status='Pending'
        )

        # Save order items
        for product_id, quantity in cart.items():
            try:
                product = Product.objects.get(id=product_id)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price
                )
            except Product.DoesNotExist:
                continue

        # Clear cart & coupon
        request.session['cart'] = {}
        request.session['coupon_id'] = None
        request.session.modified = True

        return redirect('thank_you')

    return redirect('view_cart')



def thank_you(request):
    return render(request, 'shop/thank_you.html')


def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shop/order_history.html', {'orders': orders})


def about_us(request):
    return render(request, 'shop/about_us.html')

