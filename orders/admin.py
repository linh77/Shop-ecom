from django.contrib import admin

from orders.models import Order, OrderHistory, OrderItem, ShippingAddress

# Register your models here.
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(ShippingAddress)
admin.site.register(OrderHistory)