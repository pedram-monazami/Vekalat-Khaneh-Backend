import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'مدیر (Admin)'),
        ('assistant', 'منشی (Assistant)'),
        ('company', 'شرکت (Company)'),
    )

    PLAN_CHOICES = (
        ('gold', 'طرح طلایی'),
        ('silver', 'طرح نقره‌ای'),
        ('bronze', 'طرح برنزی'),
    )

    # Use UUID for Primary Key
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='assistant', verbose_name='نقش کاربر')

    # Specific fields for Company users
    company_national_id = models.CharField(max_length=20, blank=True, null=True, verbose_name='شناسه ملی شرکت')
    phone_number = models.CharField(max_length=20, blank=True, null=True, verbose_name='شماره تماس')
    purchased_plan = models.CharField(max_length=20, choices=PLAN_CHOICES, blank=True, null=True, verbose_name='طرح خریداری شده')

    class Meta:
        verbose_name = 'کاربر'
        verbose_name_plural = 'کاربران'

    def __str__(self):
        if self.role == 'company':
            return f"{self.get_full_name() or self.username} (شرکت)"
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"