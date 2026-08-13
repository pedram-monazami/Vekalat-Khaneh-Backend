import uuid
from django.db import models
from django.conf import settings
import os

class CaseCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, verbose_name='نام دسته‌بندی (انواع ارسال)')
    is_deleted = models.BooleanField(default=False, verbose_name='حذف شده (زباله‌دان)')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'دسته‌بندی'
        verbose_name_plural = 'دسته‌بندی‌ها'

    def __str__(self):
        return self.name


class LawCase(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(CaseCategory, on_delete=models.CASCADE, related_name='cases', verbose_name='دسته‌بندی')

    # Link the case directly to the Company user
    company = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                limit_choices_to={'role': 'company'}, related_name='company_cases',
                                verbose_name='شرکت مربوطه')

    # Main Fields shown in row
    name = models.CharField(max_length=255, verbose_name='نام پرونده')
    case_number = models.CharField(max_length=100, verbose_name='شماره پرونده')
    lawyer_name = models.CharField(max_length=150, verbose_name='نام وکیل', blank=True, null=True)

    # Hidden fields shown in 3-dot Modal
    case_trend = models.TextField(blank=True, null=True, verbose_name='روند پرونده')
    actions_taken = models.TextField(blank=True, null=True, verbose_name='اقدامات صورت گرفته توسط وکیل')

    is_deleted = models.BooleanField(default=False, verbose_name='حذف شده (زباله‌دان)')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'پرونده'
        verbose_name_plural = 'پرونده‌ها'

    def __str__(self):
        return f"{self.name} - {self.case_number}"


class CaseFile(models.Model):
    """
    Model to handle multiple file uploads (submitted bills) for a single LawCase.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case = models.ForeignKey(LawCase, on_delete=models.CASCADE, related_name='files', verbose_name='پرونده مربوطه')
    file = models.FileField(upload_to='case_bills/', verbose_name='فایل ضمیمه')
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ آپلود')

    class Meta:
        verbose_name = 'فایل پرونده'
        verbose_name_plural = 'فایل‌های پرونده'
    @property
    def filename(self):
        return os.path.basename(self.file.name)

    def __str__(self):
        return f"فایل ضمیمه برای پرونده {self.case.case_number}"