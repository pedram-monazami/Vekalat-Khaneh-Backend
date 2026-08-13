from django import forms
from .models import CustomUser

class LoginForm(forms.Form):
    username = forms.CharField(label='نام کاربری', widget=forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}))
    password = forms.CharField(label='رمز عبور', widget=forms.PasswordInput(attrs={'class': 'form-control', 'dir': 'ltr'}))

class AssistantForm(forms.ModelForm):
    password = forms.CharField(
        label='رمز عبور جدید',
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
        help_text='برای تغییر رمز عبور مقدار جدید را وارد کنید. در غیر این صورت خالی بگذارید.'
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'username']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
        }
        labels = {
            'first_name': 'نام',
            'last_name': 'نام خانوادگی',
            'username': 'نام کاربری',
        }

class CompanyForm(forms.ModelForm):
    password = forms.CharField(
        label='رمز عبور',
        required=False, # Handled in view (required for new, optional for edit)
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
        help_text='در زمان ساخت کاربر الزامی است. جهت تغییر رمز عبور کاربر مقدار جدید وارد کنید.'
    )

    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'email', 'phone_number', 'company_national_id', 'purchased_plan']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام شرکت / شخص حقوقی'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'company_national_id': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'purchased_plan': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'first_name': 'نام شرکت',
            'username': 'نام کاربری',
        }

class CompanyProfileForm(forms.ModelForm):
    password = forms.CharField(
        label='رمز عبور جدید',
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
        help_text='در صورت تمایل به تغییر رمز عبور، مقدار جدید را وارد کنید. در غیر این صورت خالی بگذارید.'
    )

    class Meta:
        model = CustomUser
        # ONLY allow these fields to be changed
        fields = ['username']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
        }
        labels = {
            'username': 'نام کاربری',
        }

class AdminProfileForm(forms.ModelForm):
    password = forms.CharField(
        label='رمز عبور جدید',
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
        help_text='در صورت تمایل به تغییر رمز عبور، مقدار جدید را وارد کنید. در غیر این صورت خالی بگذارید.'
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'username']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
        }
        labels = {
            'first_name': 'نام',
            'last_name': 'نام خانوادگی',
            'username': 'نام کاربری',
        }