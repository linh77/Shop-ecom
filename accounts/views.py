from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.forms import AddressForm, CustomProfileForm, LoginForm, PasswordChangeForm, RegisterForm
from accounts.models import Address

# Create your views here.

def login(request):
    if request.user.is_authenticated:
        return redirect('home:index')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            user = authenticate(request,email=email, password=password)
            if user is not None:
                auth_login(request,user)
                return redirect('home:index')
            else:
                form.add_error(None, "Invalid email or password")
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def register(request):
    if request.user.is_authenticated:
        return redirect('home:index')
    
    if request.method=='POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()    
                auth_login(request, user)            
                return redirect('home:index')
            except Exception as e:
                return redirect('accounts:register')
    else:
        form = RegisterForm()
    
    return render(request,'accounts/register.html',{'form': form})

@login_required
def logout(request):
    if request.user.is_authenticated:
        auth_logout(request)
    return redirect('home:index')

 
@login_required
def profile(request):
    profile = request.user.customer_profile
    if request.method == 'POST':
         form = CustomProfileForm(
            request.POST,
            request.FILES,
            instance=profile, 
            initial={'profile_image': request.POST.get('profile_image')})
         if form.is_valid():
              form.save()
              messages.success(request,'Profile updated successfully!')
              return redirect('accounts:profile')
    else:
        initial_data = {
            'first_name': profile.user.first_name,
            'last_name': profile.user.last_name,
            'email': profile.user.email,
        }
        form = CustomProfileForm(instance=profile,initial=initial_data)
    return render(request, 'accounts/profile.html', {'form': form,'profile': profile,})

@login_required
def address_list(request):
    profile = request.user.customer_profile
    addresses = request.user.addresses.all()

    return render(request, 'accounts/address.html', {'addresses': addresses,'profile': profile})

@login_required
def add_address(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            try:
                address = form.save(commit=False)
                address.user = request.user

                if address.is_default:
                    Address.objects.filter(user=request.user,is_default=True).update(is_default=False)

                address.save()
                messages.success(request, 'Address added successfully!')

                return redirect('accounts:address_list')
            except Exception as e:
                messages.error(request, f'Error adding address: {str(e)}')
        else:
            form = AddressForm()
        return render(request, 'accounts:address_form.html',{'form':form})


@login_required
def edit_address(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            address = form.save(commit=False)
            
            if address.is_default:
                Address.objects.filter(user=request.user, is_default=True).exclude(pk=pk).update(is_default=False)
            
            address.save()
            return redirect('accounts:address_list')
    else:
        form = AddressForm(instance=address)
    
    return render(request, 'accounts/address_form.html', {'form': form, 'address': address})

@login_required
def delete_address(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    if request.method == 'POST':
        address.delete()
    return redirect('accounts:address_list')

@login_required
def change_password(request):
    profile = request.user.customer_profile
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password1']
            request.user.set_password(new_password)
            request.user.save()
            auth_login(request, request.user)
            return redirect('accounts:profile')
    else:
        form = PasswordChangeForm(user=request.user)
    
    return render(request, 'accounts/change_password.html', {'form': form,'profile': profile})


