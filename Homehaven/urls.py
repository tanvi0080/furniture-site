from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('contact/', views.contact, name='contact'),
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('about/', views.about, name='about'),
    path('blog/', views.blog, name='blog'),
    path('services/', views.services, name='services'),
    path('shop/', views.shop, name='shop'),
    path('product/<int:pk>/', views.product, name='product'),
    path('addcart/<int:product_id>/', views.addcart, name='addcart'),
    path('Homehaven/cart/', views.view_cart, name='view_cart'),
    path('removecart/<int:product_id>/', views.removefromcart, name='removecart'),
    path('updatecart/', views.updatecart, name='updatecart'),
    path('checkout/', views.checkout, name='checkout'),
    path('myorder/', views.myorder, name='myorder'),
    path('changepassword/', views.changepassword, name='changepassword'),
    path('thankyou/<int:order_id>/', views.thankyou, name='thankyou'),
    path('downloadbill/<int:order_id>/', views.downloadbill, name='downloadbill'),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
