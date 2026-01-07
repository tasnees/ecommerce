from django.urls import path
from . import views
from . import admin_views

app_name = 'store'

urlpatterns = [
    # Homepage
    path('', views.home, name='home'),
    
    # Authentication
    path('login/', views.login_view, name='login'),
    path('register/', views.registration_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Products
    path('products/', views.product_listing, name='product_listing'),
    path('products/<int:product_id>/', views.product_detail, name='product_detail'),
    
    # Shopping
    path('checkout/', views.checkout, name='checkout'),
    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:product_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    
    # Orders
    path('orders/', views.order_list, name='purchase_history'),
    path('orders/<str:order_number>/', views.order_detail, name='order_detail'),
    path('order/confirmation/<str:order_number>/', views.order_confirmation, name='order_confirmation'),
    
    # Wishlist
    path('wishlist/', views.wishlist, name='wishlist'),
    path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    
    # Admin Interface
    path('admin-dashboard/', admin_views.dashboard, name='admin_dashboard'),
    path('admin-dashboard/inventory/', admin_views.inventory, name='admin_inventory'),
    path('admin-dashboard/inventory/add/', admin_views.product_add, name='admin_product_add'),
    path('admin-dashboard/inventory/edit/<int:product_id>/', admin_views.product_edit, name='admin_product_edit'),
    path('admin-dashboard/inventory/delete/<int:product_id>/', admin_views.product_delete, name='admin_product_delete'),
    path('admin-dashboard/orders/', admin_views.orders, name='admin_orders'),
    path('admin-dashboard/orders/<int:order_id>/', admin_views.order_detail, name='admin_order_detail'),
    path('admin-dashboard/customers/', admin_views.customers, name='admin_customers'),
    path('admin-dashboard/analytics/', admin_views.analytics, name='admin_analytics'),
    path('admin-dashboard/login/', admin_views.admin_login, name='admin_login'),
    path('admin-dashboard/logout/', admin_views.admin_logout, name='admin_logout'),
]
