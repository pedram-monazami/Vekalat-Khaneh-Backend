import os
import shutil
from django.conf import settings
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import models
from django.db.models import Count
from django.views.decorators.http import require_POST
from dashboard.models import CaseCategory, LawCase, CaseFile
from dashboard.forms import CaseCategoryForm, LawCaseForm
from accounts.models import CustomUser
from accounts.forms import AssistantForm, CompanyForm, CompanyProfileForm, AdminProfileForm
from core.forms import SiteSettingForm, FAQForm
from core.models import FAQ, ContactMessage, SiteSetting
import plotly.graph_objects as go
from plotly.offline import plot
import requests
import json


def is_admin(user): return user.is_authenticated and user.role == 'admin'
def is_admin_or_assistant(user): return user.is_authenticated and user.role in ['admin', 'assistant']
def is_company(user): return user.is_authenticated and user.role == 'company'
@login_required
@user_passes_test(is_admin_or_assistant)
def dashboard_home(request):
    # Prefetch cases AND their related files for faster loading
    categories = CaseCategory.objects.filter(is_deleted=False).prefetch_related('cases', 'cases__files')

    category_form = CaseCategoryForm()
    case_form = LawCaseForm()
    case_form.fields['category'].queryset = CaseCategory.objects.filter(is_deleted=False)

    context = {
        'categories': categories,
        'category_form': category_form,
        'case_form': case_form,
    }
    return render(request, 'dashboard/case_list.html', context)


# --- Category CRUD ---
@login_required
@user_passes_test(is_admin_or_assistant)
def add_category(request):
    if request.method == 'POST':
        form = CaseCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'دسته‌بندی با موفقیت اضافه شد.')
    return redirect('dashboard_home')

@login_required
@user_passes_test(is_admin_or_assistant)
def edit_category(request, cat_id):
    category = get_object_or_404(CaseCategory, id=cat_id)
    if request.method == 'POST':
        form = CaseCategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'نام دسته‌بندی ویرایش شد.')
    return redirect('dashboard_home')

@login_required
@user_passes_test(is_admin_or_assistant)
def delete_category(request, cat_id):
    category = get_object_or_404(CaseCategory, id=cat_id)
    category.is_deleted = True
    category.save()
    messages.success(request, 'دسته‌بندی به زباله‌دان منتقل شد.')
    return redirect('dashboard_home')


# --- Case CRUD (With Multiple Files) ---
@login_required
@user_passes_test(is_admin_or_assistant)
def add_case(request):
    if request.method == 'POST':
        form = LawCaseForm(request.POST, request.FILES)
        if form.is_valid():
            case_obj = form.save()
            # Handle multiple file uploads
            files = request.FILES.getlist('files')
            for f in files:
                CaseFile.objects.create(case=case_obj, file=f)
            messages.success(request, 'پرونده جدید با موفقیت اضافه شد.')
    return redirect('dashboard_home')

@login_required
@user_passes_test(is_admin_or_assistant)
def edit_case(request, case_id):
    case_obj = get_object_or_404(LawCase, id=case_id)
    if request.method == 'POST':
        form = LawCaseForm(request.POST, request.FILES, instance=case_obj)
        if form.is_valid():
            form.save()
            # Handle new additional files
            files = request.FILES.getlist('files')
            for f in files:
                CaseFile.objects.create(case=case_obj, file=f)
            messages.success(request, 'پرونده با موفقیت ویرایش شد.')
    return redirect('dashboard_home')

@login_required
@user_passes_test(is_admin_or_assistant)
def delete_case_file(request, file_id):
    file_obj = get_object_or_404(CaseFile, id=file_id)
    file_obj.file.delete() # Delete actual file from storage
    file_obj.delete()      # Delete db record
    messages.success(request, 'فایل با موفقیت حذف شد.')
    return redirect(request.META.get('HTTP_REFERER', 'dashboard_home'))

@login_required
@user_passes_test(is_admin_or_assistant)
def delete_case(request, case_id):
    case_obj = get_object_or_404(LawCase, id=case_id)
    case_obj.is_deleted = True
    case_obj.save()
    messages.success(request, 'پرونده به زباله‌دان منتقل شد.')
    return redirect('dashboard_home')

@login_required
@user_passes_test(is_admin_or_assistant)
def delete_case_file(request, file_id):
    file_obj = get_object_or_404(CaseFile, id=file_id)

    if file_obj.case.is_deleted:
        messages.error(request, 'نمی‌توان مدارک یک پرونده حذف شده را تغییر داد.')
        return redirect(request.META.get('HTTP_REFERER', 'dashboard_home'))

    # Delete the actual file from server storage
    if file_obj.file:
        file_obj.file.delete(save=False)

    # Delete the database record
    file_obj.delete()

    messages.success(request, 'مدرک با موفقیت از پرونده حذف شد.')

    # Redirect back to the same page the user was on (the dashboard)
    return redirect(request.META.get('HTTP_REFERER', 'dashboard_home'))


# --- Company Users Management (Admins and Assistants) ---
@login_required
@user_passes_test(is_admin_or_assistant)
def manage_companies(request):
    # 1. Fetch companies with their case counts (for the table)
    companies = CustomUser.objects.filter(role='company').annotate(
        case_count=Count('company_cases', filter=models.Q(company_cases__is_deleted=False))
    ).order_by('-date_joined')

    # 2. Calculate stats for the Plotly Chart
    plan_stats = CustomUser.objects.filter(role='company').values('purchased_plan').annotate(total=Count('id'))

    labels = []
    values = []
    colors = []

    for stat in plan_stats:
        plan = stat['purchased_plan']
        count = stat['total']

        if plan == 'gold':
            labels.append('طرح طلایی')
            colors.append('#BF953F')  # Gold
        elif plan == 'silver':
            labels.append('طرح نقره‌ای')
            colors.append('#8c8c8c')  # Silver
        elif plan == 'bronze':
            labels.append('طرح برنزی')
            colors.append('#cd7f32')  # Bronze
        else:
            labels.append('بدون طرح')
            colors.append('#e0e0e0')  # Gray

        values.append(count)

    # 3. Generate the Plotly Bar Chart
    plot_html = None
    if values and sum(values) > 0:
        fig = go.Figure(data=[go.Bar(
            x=labels,
            y=values,
            marker_color=colors,
            text=values,  # Show the exact number on the bar
            textposition='auto',  # Position text automatically inside/outside
            width=0.4  # Makes the bars a nice thickness
        )])

        fig.update_layout(
            height=280,
            margin=dict(t=20, b=20, l=20, r=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Vazirmatn, Arial", size=14),
            showlegend=False,
            yaxis=dict(
                title='تعداد شرکت‌ها',
                dtick=1,  # Forces y-axis to show only whole numbers (1, 2, 3...)
                gridcolor='#eeeeee'  # Light gray grid lines
            ),
            xaxis=dict(
                tickangle=0  # Keeps the text horizontal
            )
        )

        # Convert the figure to HTML
        plot_html = plot(fig, output_type='div', include_plotlyjs=True, show_link=False)

    form = CompanyForm()

    context = {
        'companies': companies,
        'form': form,
        'plot_html': plot_html,
    }
    return render(request, 'dashboard/manage_companies.html', context)

@login_required
@user_passes_test(is_admin_or_assistant)
def add_company(request):
    if request.method == 'POST':
        form = CompanyForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'company'
            user.set_password(form.cleaned_data['password'] or '123456')
            user.save()
            messages.success(request, 'شرکت موکل جدید اضافه شد.')
        else:
            messages.error(request, 'خطا در ثبت اطلاعات شرکت.')
    return redirect('manage_companies')


@login_required
@user_passes_test(is_admin_or_assistant)
def edit_company(request, user_id):
    comp_user = get_object_or_404(CustomUser, id=user_id, role='company')

    if request.method == 'POST':
        try:
            # Update text fields
            comp_user.first_name = request.POST.get('first_name', comp_user.first_name)
            comp_user.username = request.POST.get('username', comp_user.username)
            comp_user.email = request.POST.get('email', comp_user.email)
            comp_user.company_national_id = request.POST.get('company_national_id', comp_user.company_national_id)
            comp_user.phone_number = request.POST.get('phone_number', comp_user.phone_number)
            comp_user.purchased_plan = request.POST.get('purchased_plan', comp_user.purchased_plan)

            # Update password ONLY if the admin typed something in the box
            new_password = request.POST.get('password')
            if new_password and new_password.strip():
                comp_user.set_password(new_password)

            # Save directly to the database
            comp_user.save()
            messages.success(request, 'اطلاعات شرکت و رمز عبور با موفقیت بروزرسانی شد.')

        except Exception as e:
            # If username already exists, it will catch the database error here!
            messages.error(request, 'خطا در ذخیره‌سازی. ممکن است نام کاربری تکراری باشد.')

    return redirect('manage_companies')
@login_required
@user_passes_test(is_admin_or_assistant)
def delete_company(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id, role='company')
    user.delete()
    messages.success(request, 'شرکت موکل با موفقیت حذف شد.')
    return redirect('manage_companies')


# --- Recycle Bin ---
@login_required
def recycle_bin(request):
    deleted_categories = CaseCategory.objects.filter(is_deleted=True)
    deleted_cases = LawCase.objects.filter(is_deleted=True)
    return render(request, 'dashboard/recycle_bin.html', {
        'deleted_categories': deleted_categories,
        'deleted_cases': deleted_cases
    })


@login_required
def restore_item(request, item_type, item_id):
    model = CaseCategory if item_type == 'category' else LawCase
    obj = get_object_or_404(model, id=item_id)
    obj.is_deleted = False
    obj.save()
    messages.success(request, 'آیتم با موفقیت بازیابی شد.')
    return redirect('recycle_bin')


@login_required
def permanent_delete_item(request, item_type, item_id):
    model = CaseCategory if item_type == 'category' else LawCase
    obj = get_object_or_404(model, id=item_id)
    obj.delete()  # Hard delete from DB
    messages.success(request, 'آیتم برای همیشه حذف شد.')
    return redirect('recycle_bin')


# --- Admin Only Views ---
@user_passes_test(is_admin)
def manage_assistants(request):
    assistants = CustomUser.objects.filter(role='assistant')
    form = AssistantForm()
    return render(request, 'dashboard/manage_users.html', {'assistants': assistants, 'form': form})


@user_passes_test(is_admin)
def add_assistant(request):
    if request.method == 'POST':
        form = AssistantForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'assistant'
            user.set_password(form.cleaned_data['password'] or '123456')  # Default password if empty
            user.save()
            messages.success(request, 'منشی جدید اضافه شد.')
    return redirect('manage_assistants')


@user_passes_test(is_admin)
def edit_assistant(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id, role='assistant')
    if request.method == 'POST':
        form = AssistantForm(request.POST, instance=user)
        if form.is_valid():
            u = form.save(commit=False)
            if form.cleaned_data['password']:  # Only change password if entered
                u.set_password(form.cleaned_data['password'])
            u.save()
            messages.success(request, 'اطلاعات منشی بروزرسانی شد.')
    return redirect('manage_assistants')


@user_passes_test(is_admin)
def delete_assistant(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id, role='assistant')
    user.delete()
    messages.success(request, 'منشی با موفقیت حذف شد.')
    return redirect('manage_assistants')


@login_required
@user_passes_test(is_admin)
def site_settings_view(request):
    # Fetch the first settings object, or create it if it doesn't exist
    settings_obj = SiteSetting.objects.first()
    if not settings_obj:
        settings_obj = SiteSetting.objects.create()

    if request.method == 'POST':
        # MUST include request.FILES to handle image/logo uploads
        form = SiteSettingForm(request.POST, request.FILES, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'تنظیمات سایت با موفقیت بروزرسانی شد.')
            return redirect('site_settings_view')
        else:
            print(form.cleaned_data)
            messages.error(request, 'خطا در ثبت اطلاعات. لطفاً مقادیر را بررسی کنید.')
    else:
        form = SiteSettingForm(instance=settings_obj)

    return render(request, 'dashboard/settings.html', {'form': form})


@user_passes_test(is_admin)
def manage_faqs(request):
    faqs = FAQ.objects.all().order_by('-id')
    form = FAQForm()
    return render(request, 'dashboard/manage_faqs.html', {'faqs': faqs, 'form': form})

@user_passes_test(is_admin)
def add_faq(request):
    if request.method == 'POST':
        form = FAQForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'سوال متداول جدید با موفقیت اضافه شد.')
    return redirect('manage_faqs')

@user_passes_test(is_admin)
def edit_faq(request, faq_id):
    faq = get_object_or_404(FAQ, id=faq_id)
    if request.method == 'POST':
        form = FAQForm(request.POST, instance=faq)
        if form.is_valid():
            form.save()
            messages.success(request, 'سوال متداول با موفقیت ویرایش شد.')
    return redirect('manage_faqs')

@user_passes_test(is_admin)
def delete_faq(request, faq_id):
    faq = get_object_or_404(FAQ, id=faq_id)
    faq.delete()
    messages.success(request, 'سوال متداول با موفقیت حذف شد.')
    return redirect('manage_faqs')

# --- Contact Messages Management ---
@login_required
def manage_messages(request):
    # Both Admins and Assistants can see this
    contact_messages = ContactMessage.objects.all().order_by('-created_at')
    return render(request, 'dashboard/messages_list.html', {'contact_messages': contact_messages})

@login_required
def update_message_status(request, msg_id, status):
    msg = get_object_or_404(ContactMessage, id=msg_id)
    # Check if the status is valid
    if status in dict(ContactMessage.STATUS_CHOICES).keys():
        msg.status = status
        msg.save()
        messages.success(request, 'وضعیت پیام با موفقیت بروزرسانی شد.')
    return redirect('manage_messages')

@user_passes_test(is_admin)
def delete_message(request, msg_id):
    # Only Admin can delete
    msg = get_object_or_404(ContactMessage, id=msg_id)
    msg.delete()
    messages.success(request, 'پیام با موفقیت حذف شد.')
    return redirect('manage_messages')

@login_required
@user_passes_test(is_company)
def company_dashboard(request):
    # Fetch ONLY cases assigned to this specific company
    # We use prefetch_related('files') to efficiently load the multiple uploaded bills
    cases = LawCase.objects.filter(company=request.user, is_deleted=False).prefetch_related('files').order_by(
        '-created_at')

    context = {
        'cases': cases,
        'user': request.user,  # To access purchased_plan and other profile info
    }
    return render(request, 'dashboard/company_cases.html', context)

@login_required
@user_passes_test(is_company)
def company_profile(request):
    if request.method == 'POST':
        form = CompanyProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            user = form.save(commit=False)
            if form.cleaned_data['password']:
                # If they typed a new password, hash and save it
                user.set_password(form.cleaned_data['password'])
            user.save()
            messages.success(request, 'اطلاعات پروفایل شما با موفقیت بروزرسانی شد.')
            return redirect('company_profile')
    else:
        form = CompanyProfileForm(instance=request.user)

    return render(request, 'dashboard/company_profile.html', {'form': form})

@login_required
@user_passes_test(is_admin_or_assistant)
def admin_profile(request):
    if request.method == 'POST':
        form = AdminProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            user = form.save(commit=False)
            if form.cleaned_data['password']:
                # If they typed a new password, hash and save it
                user.set_password(form.cleaned_data['password'])
            user.save()
            messages.success(request, 'اطلاعات پروفایل شما با موفقیت بروزرسانی شد.')
            return redirect('admin_profile')
    else:
        form = AdminProfileForm(instance=request.user)

    return render(request, 'dashboard/admin_profile.html', {'form': form})


# --- Database Backup and Restore ---

@login_required
@user_passes_test(is_admin)
def export_database(request):
    """Downloads the current SQLite database file."""
    db_path = settings.DATABASES['default']['NAME']

    if os.path.exists(db_path):
        # FileResponse streams the file without loading it all into memory
        response = FileResponse(open(db_path, 'rb'), content_type='application/x-sqlite3')
        response['Content-Disposition'] = 'attachment; filename="db.sqlite3"'
        return response

    raise Http404("فایل دیتابیس یافت نشد.")


@login_required
@user_passes_test(is_admin)
def backup_restore_view(request):
    return render(request, 'dashboard/backup_restore.html')


@login_required
@user_passes_test(is_admin)
def import_database(request):
    """Uploads and replaces the current SQLite database file."""
    if request.method == 'POST':
        if 'db_file' not in request.FILES:
            messages.error(request, 'لطفاً یک فایل انتخاب کنید.')
            return redirect('backup_restore_view')

        uploaded_file = request.FILES['db_file']

        # Basic security check to ensure it's an sqlite3 file
        if not uploaded_file.name.endswith('.sqlite3'):
            messages.error(request, 'فقط فایل‌های با پسوند .sqlite3 مجاز هستند.')
            return redirect('backup_restore_view')

        db_path = settings.DATABASES['default']['NAME']
        backup_path = str(db_path) + '.bak'

        try:
            # 1. Create a safe backup of the current database before replacing it
            if os.path.exists(db_path):
                shutil.copy2(db_path, backup_path)

            # 2. Overwrite the current database with the uploaded file
            with open(db_path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)

            messages.success(request,
                             'دیتابیس با موفقیت جایگزین شد. پیشنهاد می‌شود یک بار سرور را مجددا راه‌اندازی کنید.')

        except Exception as e:
            # 3. If something goes wrong, restore the backup
            if os.path.exists(backup_path):
                shutil.copy2(backup_path, db_path)
            messages.error(request, f'خطا در بازیابی دیتابیس: {e}')

    return redirect('backup_restore_view')

# --- AI Chat (Admin Only) ---

@login_required
@user_passes_test(is_admin)
def ai_chat_view(request):
    return render(request, 'dashboard/ai_chat.html')


@login_required
@user_passes_test(is_admin)
@require_POST
def ai_chat_api(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'داده ارسالی نامعتبر است.'}, status=400)

    provider = data.get('provider')
    model = data.get('model')
    api_key = data.get('api_key')
    messages = data.get('messages', [])

    if not provider or not model or not api_key:
        return JsonResponse({'error': 'ارائه‌دهنده، مدل و کلید API الزامی است.'}, status=400)
    if not messages:
        return JsonResponse({'error': 'پیامی برای ارسال وجود ندارد.'}, status=400)
    if provider not in ('openai', 'anthropic'):
        return JsonResponse({'error': 'ارائه‌دهنده نامعتبر است.'}, status=400)

    try:
        if provider == 'openai':
            reply = call_openai(api_key, model, messages)
        else:
            reply = call_anthropic(api_key, model, messages)

        if not reply or not reply.strip():
            return JsonResponse(
                {'error': 'پاسخی از سرویس دریافت نشد. ممکن است پیام شما توسط فیلتر محتوا مسدود شده باشد.'},
                status=502
            )

        return JsonResponse({'reply': reply})

    except requests.exceptions.Timeout:
        return JsonResponse(
            {'error': 'زمان پاسخ‌گویی سرویس به پایان رسید. لطفاً دوباره تلاش کنید.'},
            status=504
        )

    except requests.exceptions.ConnectionError:
        return JsonResponse(
            {'error': 'اتصال به سرور هوش مصنوعی برقرار نشد. اتصال اینترنت سرور را بررسی کنید.'},
            status=502
        )

    except requests.exceptions.HTTPError as e:
        status_code = e.response.status_code if e.response is not None else 500
        err_msg = extract_provider_error(e.response, provider)
        friendly_msg, friendly_status = map_provider_error(status_code, err_msg)
        return JsonResponse({'error': friendly_msg}, status=friendly_status)

    except (KeyError, IndexError, ValueError):
        return JsonResponse(
            {'error': 'ساختار پاسخ دریافتی از سرویس نامعتبر بود. لطفاً مدل انتخابی را بررسی کنید.'},
            status=502
        )

    except requests.exceptions.RequestException as e:
        return JsonResponse({'error': f'خطا در ارتباط با سرویس: {str(e)}'}, status=500)

    except Exception:
        # Final safety net: never let an unexpected error crash into a 500 HTML page
        return JsonResponse(
            {'error': 'خطای غیرمنتظره‌ای رخ داد. لطفاً دوباره تلاش کنید.'},
            status=500
        )


def extract_provider_error(response, provider):
    """Pulls the human-readable error message out of the provider's JSON body."""
    if response is None:
        return None
    try:
        body = response.json()
        return body.get('error', {}).get('message') or str(body)
    except (ValueError, AttributeError):
        return response.text[:300] if response.text else None


def map_provider_error(status_code, raw_msg):
    """Translates provider HTTP status codes into clear Persian messages."""
    if status_code == 401:
        return 'کلید API نامعتبر است یا منقضی شده. کلید خود را بررسی کنید.', 401
    if status_code == 403:
        return 'دسترسی رد شد. این کلید API مجوز استفاده از این مدل را ندارد.', 403
    if status_code == 404:
        return 'مدل انتخابی یافت نشد. مدل دیگری را انتخاب کنید.', 404
    if status_code == 429:
        return 'محدودیت درخواست یا اعتبار حساب شما به پایان رسیده (Rate Limit / Quota).', 429
    if status_code == 400:
        if raw_msg and ('context' in raw_msg.lower() or 'token' in raw_msg.lower() or 'maximum' in raw_msg.lower()):
            return 'طول گفتگو از حد مجاز مدل بیشتر شده است. یک چت جدید شروع کنید.', 400
        return raw_msg or 'درخواست نامعتبر بود.', 400
    if status_code in (500, 502, 503, 529):
        return 'سرویس هوش مصنوعی موقتاً در دسترس نیست. کمی بعد دوباره تلاش کنید.', 503
    return raw_msg or 'خطای ناشناخته از سمت سرویس دریافت شد.', 500


def call_openai(api_key, model, messages):
    url = 'https://api.openai.com/v1/chat/completions'
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }
    payload = {'model': model, 'messages': messages}

    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    result = response.json()

    choices = result.get('choices')
    if not choices:
        raise KeyError('No choices returned from OpenAI response.')

    return choices[0]['message']['content']


def call_anthropic(api_key, model, messages):
    url = 'https://api.anthropic.com/v1/messages'
    headers = {
        'x-api-key': api_key,
        'anthropic-version': '2023-06-01',
        'Content-Type': 'application/json',
    }

    system_prompt = None
    chat_messages = []
    for msg in messages:
        if msg.get('role') == 'system':
            system_prompt = msg.get('content')
        else:
            chat_messages.append({'role': msg['role'], 'content': msg['content']})

    payload = {
        'model': model,
        'max_tokens': 4096,
        'messages': chat_messages,
    }
    if system_prompt:
        payload['system'] = system_prompt

    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    result = response.json()

    content_blocks = result.get('content')
    if not content_blocks:
        raise KeyError('No content returned from Anthropic response.')

    return content_blocks[0]['text']