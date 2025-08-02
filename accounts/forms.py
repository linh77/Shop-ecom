from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.models import User

from accounts.models import Address, CustomProfile, CustomUser


class LoginForm(forms.Form):
    """
    A form for user login.
    It includes fields for username and password.
    clean method checks if the username and password are valid.
    """
    email = forms.CharField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Email',
            'autocomplete': 'email',
            'autofocus': True
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Password',
            'autocomplete': 'current-password'
        })
    )

    def clean(self):
        cleaned_data=super().clean()
        email = cleaned_data.get('email')
        password=cleaned_data.get('password')

        if email and password:
            user = authenticate(email=email, password=password)
            if not user:
                raise forms.ValidationError(
                    "Please re-check your email and password"
                )
            self.email=user

    def get_user(self):
        return getattr(self,'user',None)
    

class RegisterForm(forms.ModelForm):
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'First Name'
        })
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Last Name'
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Email'
        })
    )
    phone = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Phone Number'
        })
    )
    dob = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-lg',
            'type': 'date'
        })
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Password'
        })
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Confirm Password'
        })
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'phone', 'dob', 'password1', 'password2']

   
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already registered')
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if CustomProfile.objects.filter(phone=phone).exists():
            raise forms.ValidationError('This phone number is already registered')
        return phone
    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')

        if password1 and password2:
            if password1 != password2:
                raise forms.ValidationError('Passwords do not match')
        return password2

    def save(self, commit=True):
        data = self.cleaned_data
        # Don't save the form yet
        user = super().save(commit=False)
        
        # Set password properly
        user.set_password(data['password1'])
        
        if commit:
            user.save()
            # Create profile after user is saved
            CustomProfile.objects.create(
                user=user,
                phone=data['phone'],
                dob=data['dob']
            )
        
        return user
    
class CustomProfileForm(forms.ModelForm):
    """
    A form for the CustomProfile model with fields for profile information.
    Email is read-only as it is used for authentication.
    """
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'First Name'
        })
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Last Name'
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control form-control-lg',
            'readonly': True
        })
    )
    phone = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Phone Number'
        })
    )
    dob = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-lg',
            'type': 'date'
        })
    )

    class Meta:
        model = CustomProfile
        fields = ['first_name', 'last_name', 'email', 'phone', 'dob', 'profile_image']
        widgets = {
            'profile_image': forms.ClearableFileInput(attrs={
                'class': 'form-control form-control-lg',
                'accept': 'image/*'
            })
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if CustomProfile.objects.filter(phone=phone).exclude(user=self.instance.user).exists():
            raise forms.ValidationError('This phone number is already registered')
        return phone


    def save(self, commit=True):
        data = self.cleaned_data
        profile = super().save(commit=False)

        # Update the user instance
        user = profile.user
        user.first_name = data['first_name']
        user.last_name = data['last_name']
        user.phone = data['phone']
        user.dob = data['dob']

        if data.get('profile_image'):
            profile.profile_image = data['profile_image']

        if commit:
            user.save()
            profile.save()

        return profile


class PasswordChangeForm(forms.Form):
    old_password = forms.CharField(
        label='Current Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Current Password'
        })
    )
    new_password1 = forms.CharField(
        label='New Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'New Password'
        })
    )
    new_password2 = forms.CharField(
        label='Confirm New Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Confirm New Password'
        })
    )

    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_old_password(self):
        old_password = self.cleaned_data.get('old_password')
        if not self.user.check_password(old_password):
            raise forms.ValidationError('Current password is incorrect')
        return old_password

    def clean(self):
        cleaned_data = super().clean()
        new_password1 = cleaned_data.get('new_password1')
        new_password2 = cleaned_data.get('new_password2')

        if new_password1 and new_password2:
            if new_password1 != new_password2:
                raise forms.ValidationError('New passwords do not match')
        return cleaned_data
    
class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ['full_name', 'phone', 'address_line1', 'address_line2', 
                 'city', 'state', 'postal_code', 'country', 'is_default']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address_line1': forms.TextInput(attrs={'class': 'form-control'}),
            'address_line2': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }