import random
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect
from .forms import ContactMessageForm
from .models import SiteSetting, FAQ


def get_site_setting():
    # Singleton pattern: fetch the first row or create it if missing
    setting, created = SiteSetting.objects.get_or_create(id=1)
    return setting


def landing_page(request):
    settings = get_site_setting()
    faqs = FAQ.objects.all()
    context = {
        'site_settings': settings,
        'faqs': faqs
    }
    return render(request, 'core/landing.html', context)


def about_page(request):
    context = {'site_settings': get_site_setting()}
    return render(request, 'core/about.html', context)


def plan_detail(request, plan_type):
    settings = get_site_setting()

    # Prepare plan data based on plan_type
    plan_data = {}
    if plan_type == 'gold':
        plan_data = {
            'title': 'طرح طلایی',
            'icon': 'gold-icon',
            'price': settings.gold_price,
            'case_count': settings.gold_case_count,
            'duration': settings.gold_duration,
            'services_list': [s.strip() for s in settings.gold_services.splitlines() if s.strip()],
        }
    elif plan_type == 'silver':
        plan_data = {
            'title': 'طرح نقره‌ای',
            'icon': 'silver-icon',
            'price': settings.silver_price,
            'case_count': settings.silver_case_count,
            'duration': settings.silver_duration,
            'services_list': [s.strip() for s in settings.silver_services.splitlines() if s.strip()],
        }
    elif plan_type == 'bronze':
        plan_data = {
            'title': 'طرح برنزی',
            'icon': 'bronze-icon',
            'price': settings.bronze_price,
            'case_count': settings.bronze_case_count,
            'duration': settings.bronze_duration,
            'services_list': [s.strip() for s in settings.bronze_services.splitlines() if s.strip()],
        }
    else:
        # fallback to gold if invalid type
        plan_data = {
            'title': 'طرح طلایی',
            'icon': 'gold-icon',
            'price': settings.gold_price,
            'case_count': settings.gold_case_count,
            'duration': settings.gold_duration,
            'services_list': [s.strip() for s in settings.gold_services.splitlines() if s.strip()],
        }

    context = {
        'plan': plan_data,
        'site_settings': settings,   # changed for consistency
    }
    return render(request, 'core/plan_detail.html', context)


def contact_page(request):
    settings = get_site_setting()

    if request.method == 'POST':
        # --- 1. Captcha Validation ---
        user_captcha = request.POST.get('captcha')
        correct_captcha = request.session.get('captcha_answer')

        try:
            user_captcha = int(user_captcha)
        except (ValueError, TypeError):
            user_captcha = None

        if user_captcha != correct_captcha:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'captcha_error': 'پاسخ امنیتی اشتباه است.'}, status=400)
            else:
                messages.error(request, 'پاسخ امنیتی اشتباه است.')
                return redirect('contact_page')

        # --- 2. Form Validation ---
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            form.save()

            # Clear the captcha answer from session so it can't be reused
            if 'captcha_answer' in request.session:
                del request.session['captcha_answer']

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'پیام شما با موفقیت ثبت شد. کارشناسان ما به زودی برای راهنمایی و پاسخگویی با شما تماس خواهند گرفت. از شکیبایی شما سپاسگزاریم.'
                })
            return redirect('contact_page')
        else:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': form.errors}, status=400)

    # --- GET Request: Generate Captcha ---
    # a: 1 to 29 (1 or 2 digits under 30) | b: 5 to 9 (1 digit)
    a = random.randint(1, 29)
    b = random.randint(5, 9)
    request.session['captcha_answer'] = a + b  # Save answer securely in server session

    form = ContactMessageForm()
    context = {
        'site_settings': settings,
        'form': form,
        'captcha_a': a,
        'captcha_b': b
    }
    return render(request, 'core/contact.html', context)