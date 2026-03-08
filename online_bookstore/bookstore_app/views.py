from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from .forms import SignUpForm,ProductForm
from .models import Product, Cart, CartItem,Order, OrderItem, Category,CheckoutForm
from django.contrib.admin.views.decorators import staff_member_required

def home(request):
    category_id = request.GET.get('category', '')  # Expect ID now
    query = request.GET.get('q', '')
    products = Product.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    if category_id:
        try:
            category_id = int(category_id)
            products = products.filter(category_id=category_id)
        except ValueError:
            products = Product.objects.none()  # invalid ID

    categories = Category.objects.all()

    cart_count = Cart.objects.filter(user=request.user).count() if request.user.is_authenticated else 0

    return render(request, 'home.html', {
        'books': products,
        'categories': categories,
        'selected_category': category_id if category_id else None
    })

def shop(request):
    books = Product.objects.all()
    categories = Category.objects.all()

    # Search filter
    query = request.GET.get('q')
    if query:
        books = books.filter(name__icontains=query)

    # Category filter
    category_id = request.GET.get('category')
    if category_id:
        books = books.filter(category_id=category_id)

    # Price filter
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        books = books.filter(price__gte=min_price)
    if max_price:
        books = books.filter(price__lte=max_price)

    context = {
        'books': books,
        'categories': categories,
        'request': request,
    }
    return render(request, 'shop.html', context)

def categories(request):
    categories = Category.objects.all()
    return render(request, "categories.html", {"categories": categories})

def category_books(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category)
    return render(request, "category_books.html", {"category": category, "products": products})

def book_detail(request, pk):
    book = get_object_or_404(Product, pk=pk)
    return render(request, 'book_detail.html', {'book': book})

def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
        else:
            print("Form Errors:", form.errors)   #  print errors in terminal
    else:
        form = SignUpForm()

    return render(request, "signup.html", {"form": form})

# Login
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("home")   #  redirect after login
        else:
            messages.error(request, "Invalid username or password")
            return redirect("login")

    return render(request, "login.html")

# Logout
def logout_view(request):
    logout(request)
    return redirect("login")


# List products (Admin)
def admin_product_list(request):
    products = Product.objects.all()
    return render(request, 'admin_product_list.html', {'products': products})

# Add product
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('admin_product_list')
    else:
        form = ProductForm()
    return render(request, 'add_product.html', {'form': form})

# Update product
def update_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('admin_product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'update_product.html', {'form': form})

# Delete product
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    return redirect('admin_product_list')

# View product (Admin)
def view_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'view_product.html', {'product': product})

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user)

    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += 1
    cart_item.save()
    return redirect('view_cart')

@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    return redirect("view_cart")

@login_required
def update_quantity(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    if request.method == "POST":
        quantity = request.POST.get("quantity")
        if quantity and quantity.isdigit():
            quantity = int(quantity)
            if quantity > 0:
                item.quantity = quantity
                item.save()
            else:
                item.delete()
    return redirect("view_cart")

@login_required
def view_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.all()
    total_price = cart.total_price()

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })

def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'order_success.html', {'order': order})

def place_order(request):
    if request.method == "POST":
        cart_items = request.session.get('cart', [])
        print("Cart Items:", cart_items)

        if not cart_items:
            return redirect('cart')  # no items, redirect back

        order = Order.objects.create(status="Pending")
        total = 0

        for item in cart_items:
            try:
                price = float(item.get('price', 0))  # safely get price
                qty = int(item.get('quantity', 1))   # default qty = 1
                total += price * qty

                OrderItem.objects.create(
                    order=order,
                    product=item.get('name', 'Unknown'),
                    price=price,
                    quantity=qty
                )
            except Exception as e:
                print("Error in item:", item, e)

        order.total = total
        order.save()

        # Clear cart after order
        request.session['cart'] = []
        request.session.modified = True

        return redirect('order_confirmation', order_id=order.id)

    return redirect('cart')


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "orders/my_orders.html", {"orders": orders})

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "orders/order_detail.html", {"order": order})

@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status == "Pending":  # allow cancel only if not shipped/delivered
        order.status = "Cancelled"
        order.save()
    return redirect("my_orders")

# ADMIN views
@staff_member_required
def admin_orders(request):
    orders = Order.objects.all().order_by("-created_at")
    return render(request, "orders/admin_orders.html", {"orders": orders})

@staff_member_required
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == "POST":
        status = request.POST.get("status")
        if status in dict(Order.STATUS_CHOICES):
            order.status = status
            order.save()
    return redirect("admin_orders")

@staff_member_required
def delete_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.delete()
    return redirect("admin_orders")

def checkout(request):
    cart = Cart.objects.get(user=request.user)
    cart_items = cart.items.all()
    user = request.user

    # for last address
    last_address = CheckoutForm.objects.filter(email=user.email).last() if user.is_authenticated else None
    # Calculate total
    total_price = sum(item.product.price * item.quantity for item in cart_items)
    if request.method == "POST":
        # Create order only when user clicks Place Order
        order = Order(user=request.user, total=total_price)
        order.save()
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
            )
        # Clear cart
        cart.items.all().delete()
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        street = request.POST.get("street")
        city = request.POST.get("city")
        state = request.POST.get("state")
        zipcode = request.POST.get("zipcode")
        country = request.POST.get("country")

        checkout = CheckoutForm.objects.create(
            name=name,
            email=email,
            phone=phone,
            street=street,
            city=city,
            state=state,
            zipcode=zipcode,
            country=country,
        )
        checkout.save()
        return redirect('order_success', order_id=order.id)
    # GET request → just show checkout page
    return render(request, "checkout.html", {
        "cart_items": cart_items,
        "total_price": total_price,
        'address': last_address,
    })
