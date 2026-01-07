from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Count
from .models import Product, Order, OrderItem, Category
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from functools import wraps

def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('store:admin_login')
        if not request.user.is_staff:
            messages.error(request, "Access denied. Administrator privileges required.")
            return redirect('store:admin_login')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

@admin_required
def dashboard(request):
    """Admin Dashboard Overview"""
    total_revenue = Order.objects.filter(payment_status='paid').aggregate(Sum('total'))['total__sum'] or 0
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    total_customers = User.objects.filter(is_staff=False).count()
    
    recent_orders = Order.objects.all().order_by('-created_at')[:5]
    low_stock_products = Product.objects.filter(stock__lt=10).order_by('stock')[:5]
    
    context = {
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'total_products': total_products,
        'total_customers': total_customers,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
        'active_tab': 'dashboard'
    }
    return render(request, 'store/admin/dashboard.html', context)

@admin_required
def inventory(request):
    """Inventory Management"""
    products = Product.objects.all().order_by('-created_at')
    categories = Category.objects.all()
    
    # Simple search
    query = request.GET.get('q')
    if query:
        products = products.filter(name__icontains=query)
        
    context = {
        'products': products,
        'categories': categories,
        'active_tab': 'inventory'
    }
    return render(request, 'store/admin/inventory_v2.html', context)

@admin_required
def product_add(request):
    """Add a new product"""
    if request.method == 'POST':
        # Handled in a simplified way for now
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        stock = request.POST.get('stock')
        category_id = request.POST.get('category')
        
        category = get_object_or_404(Category, id=category_id)
        
        product = Product.objects.create(
            name=name,
            description=description,
            price=price,
            stock=stock,
            category=category
        )
        
        if 'main_image' in request.FILES:
            product.main_image = request.FILES['main_image']
            product.save()
            
        messages.success(request, f'Product "{name}" created successfully!')
        return redirect('store:admin_inventory')
        
    categories = Category.objects.all()
    for cat in categories:
        cat.is_selected = False
        
    return render(request, 'store/admin/product_form_final.html', {'categories': categories, 'title': 'Add Product'})

@admin_required
def product_edit(request, product_id):
    """Edit an existing product"""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        product.name = request.POST.get('name')
        product.description = request.POST.get('description')
        product.price = request.POST.get('price')
        product.stock = request.POST.get('stock')
        category_id = request.POST.get('category')
        product.category = get_object_or_404(Category, id=category_id)
        
        if 'main_image' in request.FILES:
            product.main_image = request.FILES['main_image']
            
        product.save()
        messages.success(request, f'Product "{product.name}" updated successfully!')
        return redirect('store:admin_inventory')
        
    categories = Category.objects.all()
    for cat in categories:
        cat.is_selected = (product.category_id == cat.id)
        
    return render(request, 'store/admin/product_form_final.html', {
        'product': product, 
        'categories': categories, 
        'title': 'Edit Product'
    })

@admin_required
def product_delete(request, product_id):
    """Delete a product"""
    product = get_object_or_404(Product, id=product_id)
    name = product.name
    product.delete()
    messages.success(request, f'Product "{name}" deleted successfully.')
    return redirect('store:admin_inventory')

@admin_required
def orders(request):
    """Order Tracking"""
    orders_list = Order.objects.all().order_by('-created_at')
    
    status_filter = request.GET.get('status')
    if status_filter:
        orders_list = orders_list.filter(status=status_filter)
        
    context = {
        'orders': orders_list,
        'active_tab': 'orders'
    }
    return render(request, 'store/admin/orders.html', context)

@admin_required
def order_detail(request, order_id):
    """Order Detail and Status Update"""
    order = get_object_or_404(Order, id=order_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        new_payment_status = request.POST.get('payment_status')
        
        if new_status:
            order.status = new_status
            if new_status == 'shipped' and not order.shipped_at:
                order.shipped_at = timezone.now()
            elif new_status == 'delivered' and not order.delivered_at:
                order.delivered_at = timezone.now()
                
        if new_payment_status:
            order.payment_status = new_payment_status
            
        order.save()
        messages.success(request, f'Order {order.order_number} updated.')
        return redirect('store:admin_order_detail', order_id=order.id)
        
    return render(request, 'store/admin/order_detail_fixed.html', {'order': order})

@admin_required
def customers(request):
    """Customer Management"""
    customers_list = User.objects.filter(is_staff=False).order_by('-date_joined')
    
    # Annotate with order count and total spend
    for customer in customers_list:
        customer.order_count = customer.orders.count()
        customer.total_spent = customer.orders.filter(payment_status='paid').aggregate(Sum('total'))['total__sum'] or 0
        
    context = {
        'customers': customers_list,
        'active_tab': 'customers'
    }
    return render(request, 'store/admin/customers.html', context)

def admin_login(request):
    """Custom Admin Login View"""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('store:admin_dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        
        if not email or not password:
            messages.error(request, 'Please provide both email and password.')
            return render(request, 'store/admin/login.html')
            
        try:
            user_obj = User.objects.get(email=email)
            username = user_obj.username
        except User.DoesNotExist:
            messages.error(request, 'Invalid email or password.')
            return render(request, 'store/admin/login.html')
            
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_staff:
                login(request, user)
                messages.success(request, f'Admin access granted. Welcome, {user.first_name or user.username}!')
                next_url = request.GET.get('next', 'store:admin_dashboard')
                return redirect(next_url)
            else:
                messages.error(request, 'Access denied. You do not have administrator privileges.')
        else:
            messages.error(request, 'Invalid email or password.')
            
    return render(request, 'store/admin/login.html')

def admin_logout(request):
    """Admin Logout View"""
    logout(request)
    messages.success(request, 'You have been logged out from the admin panel.')
    return redirect('store:admin_login')
