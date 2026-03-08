from django.contrib.auth import views as auth_views
from django.urls import path
from . import views  # your app views
urlpatterns = [
    path('', views.home, name='home'),
     path('signup/', views.signup, name="signup"),
    path('login/', views.login_view, name="login"),
    path('logout/', views.logout_view, name="logout"),
    path("categories/", views.categories, name="categories"),
    path("my_orders/", views.my_orders, name="my_orders"),
    path("shop/", views.shop, name="shop"),
    path('cart/', views.view_cart, name='cart'),
    # User
    path('book/<int:pk>/', views.book_detail, name='book_detail'),
    path("cart/", views.view_cart, name="view_cart"),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("cart/update/<int:item_id>/", views.update_quantity, name="update_quantity"),
    path("checkout/", views.checkout, name="checkout"),
    path("place_order/", views.place_order, name="place_order"),
    path("order/<int:order_id>/", views.order_detail, name="order_detail"),
    path("cancel_order/<int:order_id>/", views.cancel_order, name="cancel_order"),
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),
    path("categories/<int:category_id>/", views.category_books, name="category_books"),
    # admin
    path("admin/orders/", views.admin_orders, name="admin_orders"),
    path("admin/order/<int:order_id>/update/", views.update_order_status, name="update_order_status"),
    path("admin/order/<int:order_id>/delete/", views.delete_order, name="delete_order"),
    path('admin/products/', views.admin_product_list, name='admin_product_list'),
    path('admin/product/add/', views.add_product, name='add_product'),
    path('admin/product/<int:pk>/update/', views.update_product, name='update_product'),
    path('admin/product/<int:pk>/delete/', views.delete_product, name='delete_product'),
    path('admin/product/<int:pk>/view/', views.view_product, name='view_product'),
]
