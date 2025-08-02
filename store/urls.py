from django.urls import path
from .import views


app_name='store'
urlpatterns=[
    path('product/<int:pk>/',views.product,name='product_detail'),
    path('<slug:category_slug>/',views.category_view,name='category_view'),
]