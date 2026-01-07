from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import IntegrityError
from django.views.decorators.csrf import csrf_exempt

# Create your views here.

def home(request):
    """Homepage view with featured and new products"""
    from store.models import Product, Wishlist
    featured_products = Product.objects.filter(is_featured=True, is_active=True)[:4]
    new_arrivals = Product.objects.filter(is_active=True).order_by('-created_at')[:3]
    
    # Get wishlist product IDs for the current user
    wishlist_product_ids = []
    if request.user.is_authenticated:
        try:
            wishlist = Wishlist.objects.get(user=request.user)
            wishlist_product_ids = list(wishlist.items.values_list('product_id', flat=True))
        except Wishlist.DoesNotExist:
            pass
    
    context = {
        'featured_products': featured_products,
        'new_arrivals': new_arrivals,
        'wishlist_product_ids': wishlist_product_ids,
    }
    return render(request, 'store/homepage.html', context)

def login_view(request):
    """Login page view with authentication"""
    # Redirect if already logged in
    if request.user.is_authenticated:
        return redirect('store:home')
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        
        # Validate inputs
        if not email or not password:
            messages.error(request, 'Please provide both email and password.')
            return render(request, 'store/login.html')
        
        # Try to find user by email (Django uses username by default)
        try:
            user_obj = User.objects.get(email=email)
            username = user_obj.username
        except User.DoesNotExist:
            messages.error(request, 'Invalid email or password.')
            return render(request, 'store/login.html')
        
        # Authenticate user
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            
            # Redirect to next page or home
            next_url = request.GET.get('next', 'store:home')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid email or password.')
    
    return render(request, 'store/login.html')

def registration_view(request):
    """Registration page view with user creation"""
    # Redirect if already logged in
    if request.user.is_authenticated:
        return redirect('store:home')
    
    if request.method == 'POST':
        full_name = request.POST.get('fullname', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        
        # Validate inputs
        if not full_name or not email or not password:
            messages.error(request, 'All fields are required.')
            return render(request, 'store/registration.html')
        
        # Validate email format
        if '@' not in email or '.' not in email:
            messages.error(request, 'Please enter a valid email address.')
            return render(request, 'store/registration.html')
        
        # Validate password strength
        if len(password) < 6:
            messages.error(request, 'Password must be at least 6 characters long.')
            return render(request, 'store/registration.html')
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, 'An account with this email already exists.')
            return render(request, 'store/registration.html')
        
        # Split full name into first and last name
        name_parts = full_name.split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''
        
        # Create username from email
        username = email.split('@')[0]
        
        # Ensure username is unique
        base_username = username
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1
        
        try:
            # Create new user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            
            # Log the user in automatically
            login(request, user)
            messages.success(request, f'Welcome to our store, {first_name}! Your account has been created.')
            return redirect('store:home')
            
        except IntegrityError:
            messages.error(request, 'An error occurred while creating your account. Please try again.')
        except Exception as e:
            messages.error(request, 'An unexpected error occurred. Please try again.')
    
    return render(request, 'store/registration.html')

def logout_view(request):
    """Logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('store:home')

def product_listing(request):
    """Product listing page view with filtering and search"""
    from store.models import Product, Category
    
    # Get all active products
    products = Product.objects.filter(is_active=True).select_related('category')
    
    # Get filter parameters
    category_slug = request.GET.get('category')
    search_query = request.GET.get('search')
    sort_by = request.GET.get('sort', '-created_at')
    
    # Filter by category
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    # Search functionality
    if search_query:
        products = products.filter(
            name__icontains=search_query
        ) | products.filter(
            description__icontains=search_query
        )
    
    # Price range filter
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except ValueError:
            pass
    
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except ValueError:
            pass
    
    # Sorting
    valid_sort_options = {
        'price_low': 'price',
        'price_high': '-price',
        'name': 'name',
        'newest': '-created_at',
        'featured': '-is_featured',
    }
    
    if sort_by in valid_sort_options:
        products = products.order_by(valid_sort_options[sort_by])
    else:
        products = products.order_by('-created_at')
    
    # Get all categories for filter
    categories = Category.objects.filter(is_active=True)
    
    # Get wishlist product IDs for the current user
    wishlist_product_ids = []
    if request.user.is_authenticated:
        from store.models import Wishlist
        try:
            wishlist = Wishlist.objects.get(user=request.user)
            wishlist_product_ids = list(wishlist.items.values_list('product_id', flat=True))
        except Wishlist.DoesNotExist:
            pass
    
    context = {
        'products': products,
        'categories': categories,
        'current_category': category_slug,
        'search_query': search_query,
        'sort_by': sort_by,
        'min_price': min_price or '',
        'max_price': max_price or '',
        'total_products': products.count(),
        'wishlist_product_ids': wishlist_product_ids,
    }
    return render(request, 'store/productlisting.html', context)

def product_detail(request, product_id):
    """Product detail page view with related products"""
    from store.models import Product, ProductReview
    
    # Get product or 404
    product = get_object_or_404(Product, id=product_id, is_active=True)
    
    # Get product reviews
    reviews = ProductReview.objects.filter(
        product=product,
        is_approved=True
    ).select_related('user').order_by('-created_at')
    
    # Get related products (same category, exclude current)
    related_products = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(id=product.id)[:4]
    
    # Check if user has already reviewed
    user_has_reviewed = False
    is_in_wishlist = False
    if request.user.is_authenticated:
        user_has_reviewed = ProductReview.objects.filter(
            product=product,
            user=request.user
        ).exists()
        
        # Check if product is in wishlist
        from store.models import Wishlist
        try:
            wishlist = Wishlist.objects.get(user=request.user)
            is_in_wishlist = wishlist.items.filter(product=product).exists()
        except Wishlist.DoesNotExist:
            pass
    
    context = {
        'product': product,
        'reviews': reviews,
        'related_products': related_products,
        'user_has_reviewed': user_has_reviewed,
        'total_reviews': reviews.count(),
        'average_rating': product.average_rating,
        'is_in_wishlist': is_in_wishlist,
    }
    return render(request, 'store/productdetail.html', context)

@login_required
def checkout(request):
    """Checkout page view - requires login"""
    from store.models import Cart, Order, OrderItem
    from decimal import Decimal
    
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()
    
    # Check if cart is empty
    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('store:cart')
    
    # Calculate totals
    # Explicitly calculate subtotal to ensure it includes quantity
    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    
    # Calculate total quantity
    total_quantity = sum(item.quantity for item in cart_items)
    
    # Calculate shipping based on quantity
    # Free shipping for 5 or more items, otherwise $5 per item
    if total_quantity >= 5:
        shipping_cost = 0
    else:
        shipping_cost = total_quantity * 5.00
    
    tax = float(subtotal) * 0.08
    total = float(subtotal) + shipping_cost + tax
    
    if request.method == 'POST':
        # Get form data
        email = request.POST.get('email', '').strip()
        full_name = request.POST.get('full_name', '').strip()
        address = request.POST.get('address', '').strip()
        city = request.POST.get('city', '').strip()
        postal_code = request.POST.get('postal_code', '').strip()
        phone = request.POST.get('phone', '').strip()
        
        # Validate required fields
        if not all([email, full_name, address, city, postal_code]):
            messages.error(request, 'Please fill in all required fields.')
            context = {
                'cart_items': cart_items,
                'subtotal': subtotal,
                'shipping_cost': shipping_cost,
                'tax': tax,
                'total': total,
                'total_quantity': total_quantity,
            }
            return render(request, 'store/checkout.html', context)
        
        # Create the order
        order = Order.objects.create(
            user=request.user,
            shipping_email=email,
            shipping_full_name=full_name,
            shipping_address=address,
            shipping_city=city,
            shipping_postal_code=postal_code,
            shipping_phone=phone,
            subtotal=Decimal(str(subtotal)),
            shipping_cost=Decimal(str(shipping_cost)),
            tax=Decimal(str(tax)),
            total=Decimal(str(total)),
            payment_status='pending',  # Cash on delivery
            status='pending'
        )
        
        # Create order items from cart items
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                product_name=cart_item.product.name,
                product_price=cart_item.product.price,
                quantity=cart_item.quantity
            )
        
        # Clear the cart
        cart.items.all().delete()
        
        # Redirect to order confirmation
        messages.success(request, f'Order {order.order_number} placed successfully!')
        return redirect('store:order_confirmation', order_number=order.order_number)
    
    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping_cost': shipping_cost,
        'tax': tax,
        'total': total,
        'total_quantity': total_quantity,
    }
    return render(request, 'store/checkout.html', context)


@login_required
def wishlist(request):
    """Wishlist page view - requires login"""
    from store.models import Wishlist
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    wishlist_items = wishlist.items.select_related('product').all()
    
    context = {
        'wishlist_items': wishlist_items
    }
    return render(request, 'store/wishlist.html', context)

@login_required
def add_to_cart(request, product_id):
    """Add a product to the shopping cart"""
    from store.models import Product, Cart, CartItem
    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    messages.success(request, f'{product.name} added to your cart.')
    return redirect(request.META.get('HTTP_REFERER', 'store:cart'))

@login_required
def remove_from_cart(request, product_id):
    """Remove a product from the shopping cart"""
    from store.models import Cart, CartItem
    cart = get_object_or_404(Cart, user=request.user)
    cart_item = get_object_or_404(CartItem, cart=cart, product_id=product_id)
    cart_item.delete()
    
    messages.success(request, 'Item removed from your cart.')
    return redirect('store:cart')

def cart(request):
    """Shopping cart page view"""
    if request.user.is_authenticated:
        from store.models import Cart
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart_items = cart.items.select_related('product').all()
        cart_total = cart.total
    else:
        cart_items = []
        cart_total = 0
        
    context = {
        'cart_items': cart_items,
        'cart_total': cart_total,
    }
    return render(request, 'store/cart.html', context)



@csrf_exempt
@login_required
def update_cart_quantity(request, product_id):
    """Update the quantity of a product in the cart"""
    from store.models import Cart, CartItem
    import json
    from django.http import JsonResponse
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            quantity = int(data.get('quantity', 1))
            
            if quantity < 1:
                return JsonResponse({'error': 'Quantity must be at least 1'}, status=400)
            
            cart = Cart.objects.get(user=request.user)
            cart_item = CartItem.objects.get(cart=cart, product_id=product_id)
            cart_item.quantity = quantity
            cart_item.save()
            
            return JsonResponse({
                'success': True,
                'quantity': cart_item.quantity,
                'item_total': float(cart_item.total_price),
                'cart_total': float(cart.subtotal)
            })
        except (Cart.DoesNotExist, CartItem.DoesNotExist):
            return JsonResponse({'error': 'Item not found in cart'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request method'}, status=405)

@login_required
def add_to_wishlist(request, product_id):
    """Toggle a product in the wishlist (add if not present, remove if present)"""
    from store.models import Product, Wishlist, WishlistItem
    product = get_object_or_404(Product, id=product_id)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    
    # Check if item already exists
    try:
        wishlist_item = WishlistItem.objects.get(wishlist=wishlist, product=product)
        # Item exists, so remove it
        wishlist_item.delete()
        messages.success(request, f'{product.name} removed from your wishlist.')
    except WishlistItem.DoesNotExist:
        # Item doesn't exist, so add it
        WishlistItem.objects.create(wishlist=wishlist, product=product)
        messages.success(request, f'{product.name} added to your wishlist.')
    
    return redirect(request.META.get('HTTP_REFERER', 'store:wishlist'))


@login_required
def remove_from_wishlist(request, product_id):
    """Remove a product from the wishlist"""
    from store.models import Wishlist, WishlistItem
    wishlist = get_object_or_404(Wishlist, user=request.user)
    wishlist_item = get_object_or_404(WishlistItem, wishlist=wishlist, product_id=product_id)
    wishlist_item.delete()
    
    messages.success(request, 'Item removed from your wishlist.')
    return redirect('store:wishlist')

@login_required
def order_list(request):
    """Customer order history"""
    from store.models import Order
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'orders': orders,
    }
    return render(request, 'store/order_list.html', context)

@login_required
def order_detail(request, order_number):
    """Customer order detailed view"""
    from store.models import Order
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    order_items = order.items.select_related('product').all()
    
    order_date = order.created_at.strftime("%B %d, %Y at %H:%M")
    
    context = {
        'order': order,
        'order_date_str': order_date,
        'order_items': order_items,
    }
    return render(request, 'store/order_detail.html', context)

@login_required
def order_confirmation(request, order_number):
    """Order confirmation page"""
    from store.models import Order
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    order_items = order.items.select_related('product').all()
    
    context = {
        'order': order,
        'order_items': order_items,
    }
    return render(request, 'store/order_confirmation.html', context)
