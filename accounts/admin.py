from django.contrib import admin

from accounts.models import Address, CustomProfile, CustomUser

# Register your models here.
admin.site.site_header = "E-Commerce Admin"
admin.site.site_title = "E-Commerce Admin Portal"
admin.site.index_title = "Welcome to E-Commerce Admin Portal"
admin.site.register(CustomUser)
admin.site.register(CustomProfile)
admin.site.register(Address)