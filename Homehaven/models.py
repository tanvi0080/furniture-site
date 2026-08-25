from django.db import models
from django.contrib.auth.models import User

#category
class Category(models.Model):
    cat_id = models.AutoField(primary_key=True)
    cat_name = models.CharField(max_length=100)
    def __str__(self):
        return self.cat_name

#product
class Product(models.Model):
    product_id = models.AutoField(primary_key=True)
    pro_category = models.ForeignKey(Category,on_delete=models.CASCADE,related_name='products')
    pro_name = models.CharField(max_length=100)
    pro_price = models.DecimalField(max_digits=10, decimal_places=2)
    pro_image = models.ImageField(upload_to='products/',null=True,blank=True)
    def __str__(self):
        return self.pro_name

#register  
class Users(models.Model):
    user_id = models.AutoField(primary_key=True)
    user_fname = models.CharField(max_length=100)
    user_lname = models.CharField(max_length=100)
    user_email = models.EmailField()
    user_password = models.CharField(max_length=20)
    user_phone = models.CharField(max_length=15)
    def __str__(self):
        return self.user_fname

#contact
class Contact(models.Model):
    con_id = models.AutoField(primary_key=True)
    con_fname = models.CharField(max_length=100)
    con_lname = models.CharField(max_length=100)
    con_email = models.EmailField()
    con_message = models.TextField()
    def __str__(self):
        return self.con_fname
    
#cart
class Cart(models.Model):
    cart_id = models.AutoField(primary_key=True)
    cart_user = models.ForeignKey(User, on_delete=models.CASCADE,related_name='cart')
    cart_product = models.ForeignKey(Product, on_delete=models.CASCADE,related_name='cart')
    cart_quantity = models.PositiveIntegerField(default=1)
    def __str__(self):
        return f"{self.cart_user.username} - {self.cart_product.pro_name} x {self.cart_quantity}"

#order    
class Order(models.Model):
    STATUS_CHOICES = ( ('pending', 'Pending'),('completed', 'Completed'), )
    order_id = models.AutoField(primary_key=True)
    order_product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='orders')
    order_user = models.ForeignKey(Users, on_delete=models.CASCADE, related_name='orders')
    order_name = models.CharField(max_length=100, default="Guest")
    order_phone = models.CharField(max_length=15, default="0000000000")
    order_quantity = models.PositiveIntegerField(default=1)
    order_city = models.CharField(max_length=100)
    order_address = models.TextField()
    order_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.order_id} - {self.order_product.pro_name}"