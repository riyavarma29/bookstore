from django.contrib import admin
from .models import CheckoutForm, Product, Category, Cart, CartItem, Order, OrderItem
from .forms import ProductForm

# Product Admin
class ProductAdmin(admin.ModelAdmin):
    form = ProductForm
    list_display = ('name', 'category', 'price')  # Columns shown in admin list
    list_filter = ('category',)                   # Filter by category
    search_fields = ('name', 'description')      # Search box
    ordering = ('name',)                          # Default ordering

# Category Admin
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    ordering = ('name',)
from django.utils.html import format_html

class CartItemAdmin(admin.ModelAdmin):
    list_display = ("id", "cart_user", "product_name", "product_image", "quantity", "price", "subtotal", "created_at")
    list_filter = ("cart__user", "product__category", "created_at")
    search_fields = ("cart__user__username", "product__name")
    ordering = ("-created_at",)

    def cart_user(self, obj):
        return obj.cart.user.username
    cart_user.short_description = "User"

    def product_name(self, obj):
        return obj.product.name
    product_name.short_description = "Product"

    def product_image(self, obj):
        if obj.product.image:
            return format_html('<img src="{}" style="height:50px;width:50px;object-fit:cover;" />', obj.product.image.url)
        return "-"
    product_image.short_description = "Image"

    def price(self, obj):
        return obj.product.price
    price.short_description = "Unit Price"

    def subtotal(self, obj):
        return obj.product.price * obj.quantity
    subtotal.short_description = "Subtotal (₹)"

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ("product_image", "subtotal")

    def product_image(self, obj):
        if obj.product.image:
            return format_html('<img src="{}" style="height:40px;width:40px;" />', obj.product.image.url)
        return "-"
    product_image.short_description = "Image"

    def subtotal(self, obj):
        return obj.product.price * obj.quantity
    subtotal.short_description = "Subtotal (₹)"

class CartAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "item_count", "total_price_display")
    search_fields = ("user__username",)
    ordering = ("user",)
    inlines = [CartItemInline]

    def item_count(self, obj):
        return obj.items.count()
    item_count.short_description = "No. of Items"

    def total_price_display(self, obj):
        return obj.total_price()
    total_price_display.short_description = "Total Price"

# Order Admin
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "total", "created_at")   # show these columns
    list_filter = ("status", "created_at", "user")                  # filter sidebar
    search_fields = ("user__username", "items__product__name")      # search by username or product
    ordering = ("user", "-created_at")                              # default order: user then latest
    inlines = [OrderItemInline]    
                                 # show order items inside
class checkout_details(admin.TabularInline):
    model=CheckoutForm
    extra=0
class checkout(admin.ModelAdmin):
    list_display=('name','email','phone','city','street','state','country')
    inlines=[checkout_details]

admin.site.register(Order, OrderAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(CartItem)
admin.site.register(Cart, CartAdmin)
admin.site.register(CheckoutForm)
