from django.shortcuts import get_object_or_404, render

from category.models import Category
from store.models import Product

# Create your views here.
def product(request, pk):
    """
    Render the product page with details of a specific product.
    """
    product = get_object_or_404(Product, id=pk, is_active=True)
    return render(request, 'store/product.html', {'product': product})

def category_view(request,category_slug):
    """
    Render category
    """
    category = get_object_or_404(Category, slug=category_slug, is_active=True)
    products = Product.objects.filter(category=category,is_active=True)

    return render(request,'store/category.html',{'category':category,'products':products})