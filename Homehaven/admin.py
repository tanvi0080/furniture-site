from django.contrib import admin

# Register your models here.
from .models import Category,Product,Users,Contact,Cart,Order

# Register your models here.
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Users)
admin.site.register(Contact)
admin.site.register(Cart)
admin.site.register(Order)