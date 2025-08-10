from django.shortcuts import render,get_object_or_404
from django.shortcuts import render,redirect
from .models import *
from django.core.paginator import Paginator
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm
from decimal import Decimal






def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully. Please log in.')
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'auth/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'auth/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')


def home(request):
      return render(request, 'home.html')


        
@login_required(login_url='login')
def product_list(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    brands = Brand.objects.all()

    category_filter = request.GET.get('category')
    brand_filter = request.GET.getlist('brand')
    min_price = request.GET.get('min')
    max_price = request.GET.get('max')
    verified = request.GET.get('verified')

    if category_filter:
        products = products.filter(category__name=category_filter)

    if brand_filter:
        products = products.filter(brand__name__in=brand_filter)

    if min_price:
        products = products.filter(price__gte=min_price)

    if max_price:
        products = products.filter(price__lte=max_price)

    if verified:
        products = products.filter(is_verified=True)

    
    paginator = Paginator(products, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'product_detail.html', {
        'products': page_obj,
        'categories': categories,
        'brands': brands,
    })




@login_required
def product_detail_view(request):
    product_qs = Product.objects.all()
    paginator = Paginator(product_qs, 10)
    page = request.GET.get('page')
    products = paginator.get_page(page)

    context = {
        'products': products,
        'total_products': product_qs.count(),
        'category': 'Mobile accessory',
        'selected_tags': ['Samsung', 'Apple', 'Pocoo', 'Metallic', '4 star', '3 star'],
        'categories': [
            {'name': 'Mobile accessory', 'selected': True},
            {'name': 'Electronics', 'selected': False},
            {'name': 'Smartphones', 'selected': False},
            {'name': 'Modern tech', 'selected': False},
        ],
        'brands': [
            {'name': 'Samsung', 'selected': True},
            {'name': 'Apple', 'selected': True},
            {'name': 'Huawei', 'selected': False},
            {'name': 'Pocoo', 'selected': True},
            {'name': 'Lenovo', 'selected': False},
        ],
        'features': [
            {'name': 'Metallic', 'selected': True},
            {'name': 'Plastic cover', 'selected': False},
            {'name': '8GB RAM', 'selected': False},
            {'name': 'Super power', 'selected': False},
            {'name': 'Large Memory', 'selected': False},
        ],
    }
    return render(request, 'productlist.html', context)
@login_required
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart_item = CartItem.objects.filter(user=request.user, product=product).first()

    return render(request, 'product_detail_page.html', {
        'product': product,
        "cart_items": cart_item
        })


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    SavedItem.objects.filter(user=request.user, product=product).delete()

    quantity = int(request.POST.get('quantity', 1))

    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product
    )

    if created:
        cart_item.quantity = quantity  
    else:
        cart_item.quantity += quantity  

    cart_item.save()
    return redirect('my_cart')



@login_required
def my_cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    saved_items = SavedItem.objects.filter(user=request.user)  # 👈 Saved list

    subtotal = sum(item.total_price() for item in cart_items)
    discount = Decimal('60.00') if subtotal > Decimal('100.00') else Decimal('0')
    tax = Decimal('14.00') if subtotal > 0 else Decimal('0')
    total = subtotal - discount + tax

    context = {
        "cart_items": cart_items,
        "saved_items": saved_items,  
        "subtotal": subtotal,
        "discount": discount,
        "tax": tax,
        "total": total
    }
    return render(request, "my_cart.html", context)




def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    item.delete()
    return redirect("my_cart")  # tumhara cart ka page

def save_for_later(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)

    # SavedItem model me move karna
    SavedItem.objects.create(
        user=request.user,
        product=cart_item.product,
        quantity=cart_item.quantity
    )
    cart_item.delete()
    return redirect("my_cart")

@login_required(login_url='login')
def update_cart_quantity(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'increase':
            cart_item.quantity += 1
        elif action == 'decrease' and cart_item.quantity > 1:
            cart_item.quantity -= 1
        cart_item.save()

    return redirect('my_cart')




