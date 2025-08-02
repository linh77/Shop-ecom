from django.shortcuts import render

from store.models import Product

# Create your views here.

def index(request):
    all_product = Product.objects.all()

    return render(request, 'homeApp/home.html',{'products':all_product})

def about(request):
    return render(request,'homeApp/about.html')