import random
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from .forms import LoginForm
from .models import CustomUser

def login_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'company':
            return redirect('company_dashboard')
        else:
            return redirect('dashboard_home')

    if request.method == 'POST':
        # --- 1. Captcha Validation ---
        user_captcha = request.POST.get('captcha')
        correct_captcha = request.session.get('login_captcha_answer')

        try:
            user_captcha = int(user_captcha)
        except (ValueError, TypeError):
            user_captcha = None

        if user_captcha != correct_captcha:
            messages.error(request, 'پاسخ امنیتی اشتباه است.')
            return redirect('login')

        # --- 2. Form Validation & Authentication ---
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                # Clear the captcha answer from session upon successful login
                if 'login_captcha_answer' in request.session:
                    del request.session['login_captcha_answer']

                login(request, user)
                if user.role == 'company':
                    return redirect('company_dashboard')
                else:
                    return redirect('dashboard_home')
            else:
                messages.error(request, 'نام کاربری یا رمز عبور اشتباه است.')
                return redirect('login')

    # --- GET Request: Generate Captcha ---
    # a: 11 to 29 | b: 1 to 9
    a = random.randint(11, 29)
    b = random.randint(1, 9)

    # Use a specific session key for login to avoid conflicts with the contact form
    request.session['login_captcha_answer'] = a + b

    form = LoginForm()
    context = {
        'form': form,
        'captcha_a': a,
        'captcha_b': b
    }
    return render(request, 'accounts/login.html', context)


def logout_view(request):
    logout(request)
    return redirect('landing_page')