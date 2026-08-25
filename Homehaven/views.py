from django.shortcuts import render,redirect,get_object_or_404
from django.core.paginator import Paginator
from django.http import HttpResponse
from .models import Category,Users,Product,Contact,Cart,Order
from django.contrib import messages
from django.contrib.auth.hashers import check_password,make_password
from django.db.models import Sum,Q
from datetime import datetime
from django.core.mail import send_mail
from django.conf import settings

#Home
def home(request):
    categories = Category.objects.all()
    return render(request, 'Homehaven/index.html', {'categories': categories})

#contact
def contact(request):
    if request.method == 'POST':
        fnm = request.POST.get('txt_fname')
        lnm = request.POST.get('txt_lname')
        em = request.POST.get('txt_email')
        msg = request.POST.get('txt_message')
        contact = Contact(con_fname=fnm, con_lname=lnm, con_email=em, con_message=msg) # Save to database
        contact.save() 
        # Send email
        subject = "New Contact Us Message"
        body = f"""
First Name: {fnm}
Last Name: {lnm}
Email: {em}

Message:
{msg}
"""

        send_mail(
            subject,
            body,
            settings.EMAIL_HOST_USER,
            ['tanvi0080@gmail.com'],   # replace with your email
            fail_silently=False,
        )
        return redirect('contact')
    return render(request, 'Homehaven/contact.html')

#register
def register(request):
    if request.method == 'POST':
        # Create user
        user = Users.objects.create(
            user_fname=request.POST.get('txt_fname'),
            user_lname=request.POST.get('txt_lname'),
            user_email=request.POST.get('txt_email'),
            user_password=make_password(request.POST.get('txt_password')),  # hashed
            user_phone=request.POST.get('txt_phone')
        )
        # Store all user data in session
        request.session['user_id'] = user.user_id
        request.session['user_fname'] = user.user_fname
        request.session['user_lname'] = user.user_lname
        request.session['user_email'] = user.user_email
        request.session['user_phone'] = user.user_phone
        # You can also add other fields if your Users model has more
        # Redirect to home page after successful registration
        return redirect('home')
    return render(request, 'Homehaven/register.html')

#login
def login(request):
    error = ""
    if request.method == 'POST':
        email = request.POST.get('txt_email')
        password = request.POST.get('txt_password')
        try:
            user = Users.objects.get(   user_email=email,  user_password=password ) # ✅ Fetch registered user
            # ✅ Store login session
            request.session['user_id'] = user.user_id
            request.session['user_name'] = user.user_fname
            return redirect('home')
        except Users.DoesNotExist:
            error = "Invalid Email or Password"
    return render(request, 'Homehaven/login.html', {'error': error})

#logout
def logout(request):
    request.session.flush()
    return redirect('home')

#shop
def shop(request):
    products = Product.objects.all()
    categories = Category.objects.all()

    # CATEGORY FILTER
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(pro_category_id=category_id)

    # SEARCH FILTER
    search = request.GET.get('search')
    if search:
        search = search.strip()
        products = products.filter(pro_name__icontains=search)

    # SORTING
    sort = request.GET.get('sort')
    if sort == 'price_low':
        products = products.order_by('pro_price')
    elif sort == 'price_high':
        products = products.order_by('-pro_price')
    elif sort == 'name':
        products = products.order_by('pro_name')
    elif sort == 'latest':
        products = products.order_by('-product_id')

    # PAGINATION (8 products per page)
    paginator = Paginator(products, 4)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'products': page_obj,
        'categories': categories,
        'page_obj': page_obj,
    }
    return render(request, 'Homehaven/shop.html', context)

    

#category processor
def categories_processor(request):
    return {'categories': Category.objects.all()}
#product
def product(request, pk):
    product = get_object_or_404(Product, pk=pk)

    related_page = Product.objects.filter(
        pro_category=product.pro_category
    ).exclude(pk=pk)

    return render(request, 'Homehaven/product.html', {
        'product': product,
        'related_page': related_page
    })

#add to cart
def addcart(request, product_id):
    if 'user_id' not in request.session:
        messages.warning(request, "Please login to continue shopping")
        return redirect('login')
    product = get_object_or_404(Product, product_id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    cart = request.session.get('cart', {})
    pid = str(product_id)
    if pid in cart:
        cart[pid]['quantity'] += quantity
    else:
        cart[pid] = { 'name': product.pro_name, 'price': float(product.pro_price), 'image': product.pro_image.url, 'quantity': quantity  }
    # ✅ ADD ITEM-WISE TOTAL
    grand_total = 0
    for item in cart.values():
        item['total'] = item['price'] * item['quantity']
        grand_total += item['total']
    request.session['cart'] = cart
    request.session.modified = True
    return render(request, 'Homehaven/addcart.html', { 'cart': cart,  'total': grand_total })

#view cart
def view_cart(request):
    cart = request.session.get('cart', {})
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    return render(request, 'Homehaven/addcart.html', {'cart': cart, 'total': total})

#remove from cart
def removefromcart(request, product_id):
    cart = request.session.get('cart', {})
    product_id = str(product_id)
    if product_id in cart:
        del cart[product_id]
        request.session['cart'] = cart
        request.session.modified = True
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    return render(request, 'Homehaven/addcart.html', {'cart': cart, 'total': total})

#update cart
def updatecart(request):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        for key, value in request.POST.items():
            if key.startswith('qty_'):
                product_id = key.split('_')[1]
                if str(product_id) in cart:
                    qty = int(value)
                    if qty > 0:
                        cart[str(product_id)]['qty'] = qty
                    else:
                        del cart[str(product_id)]
        request.session['cart'] = cart
    return redirect('cart')

#checkout
def checkout(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    user = get_object_or_404(Users, user_id=user_id)
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('shop')

    order_items = []
    total_amount = 0

    for pid, item in cart.items():
        subtotal = item['price'] * item['quantity']
        total_amount += subtotal
        order_items.append({
            'name': item['name'],
            'price': item['price'],
            'quantity': item['quantity'],
            'total': subtotal
        })

    if request.method == 'POST':
        name = request.POST.get('c_name')
        phone = request.POST.get('c_phone')
        city = request.POST.get('c_city')
        address = request.POST.get('c_address')

        if not all([name, phone, city, address]):
            messages.error(request, "All fields are required")
            return redirect('checkout')
        last_order = None
        for pid, item in cart.items():
            product = get_object_or_404(Product, product_id=pid)
            last_order = Order.objects.create(
                order_product=product,
                order_user=user,
                order_name=name,
                order_phone=phone,
                order_quantity=item['quantity'],
                order_city=city,
                order_address=address,
            )
        return redirect('thankyou', order_id=last_order.order_id)
    return render( request, 'Homehaven/checkout.html', {'user': user,'order_items': order_items,'total_amount': total_amount })

#my order
def myorder(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    orders = Order.objects.filter(order_user=user_id).order_by('-order_id')
    for order in orders:
         order.total_price = order.order_product.pro_price * order.order_quantity
    return render(request, 'Homehaven/myorder.html', {'orders': orders})

#order succesfully
def thankyou(request, order_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    # fetch all order rows with same order_id
    orders = Order.objects.filter(order_id=order_id, order_user_id=user_id)
    if not orders.exists():
        return redirect('shop')
    return render(request, 'Homehaven/thankyou.html', { 'orders': orders, 'order_id': order_id  })

#user profile
def profile(request):
    user_id = request.session.get('user_id')
    user = get_object_or_404(Users, user_id=user_id)
    orders = Order.objects.filter(order_user=user)
    for order in orders:
        order.total_price = order.order_product.pro_price * order.order_quantity
    return render(request, 'Homehaven/profile.html', {'user': user, 'orders': orders})

#change password
def changepassword(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    user = get_object_or_404(Users, user_id=user_id)
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        if old_password != user.user_password:
            messages.error(request, "Current password is incorrect")
            return redirect('changepassword')
        if new_password != confirm_password:
            messages.error(request, "New passwords do not match")
            return redirect('changepassword')
        user.user_password = new_password
        user.save()
        messages.success(request, "Password changed successfully")
        return redirect('profile')  # or logout
    return render(request, 'Homehaven/changepassword.html')

#download bill
def downloadbill(request, order_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    order = get_object_or_404(Order, pk=order_id, order_user_id=user_id)

    # Calculate item total
    order.item_total = order.order_product.pro_price * order.order_quantity
    grand_total = order.item_total  # If one order per bill

    return render(request, 'Homehaven/downloadbill.html', {
        'orders': [order],  # pass a list
        'order_id': order.order_id,
        'customer': order.order_user,
        'date': order.created_at,
        'grand_total': grand_total,
    })

#about
def about(request):
    return render(request, 'Homehaven/about.html')
def blog(request):
    return render(request, 'Homehaven/blog.html')
def services(request):
    return render(request, 'Homehaven/services.html')