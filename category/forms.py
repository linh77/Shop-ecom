from django.forms import forms
from .models import Category

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        field = ['category_name','slug','description']
        widget ={
                'category_name': forms.TextInput(attrs={'placeholder': 'Category Name', 'class': 'form-control'}),
                'description': forms.Textarea(attrs={'rows':4,'cols':40}),
        }
