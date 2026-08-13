import uuid
from django.db import models

class SiteSetting(models.Model):
    # Counters
    number_of_cases = models.IntegerField(default=0, verbose_name='تعداد پرونده‌ها')
    successful_cases = models.IntegerField(default=0, verbose_name='پرونده‌های موفق')
    legal_consultations = models.IntegerField(default=0, verbose_name='مشاوره‌های حقوقی')
    client_satisfaction = models.IntegerField(default=100, verbose_name='رضایت موکلین (درصد)')

    # Texts
    contact_phone = models.CharField(max_length=20, default='09338989886', verbose_name='شماره تماس')
    email = models.EmailField(default='info@shadmani.com', verbose_name='ایمیل پشتیبانی')
    contact_address = models.TextField(default='استان البرز ، هشتگرد ، مهستان بلوار معراج نبش خیابان سراج ساختمان بهشت طبقه اول واحد دو', verbose_name='آدرس')

    # Socials / Support
    telegram_id = models.CharField(max_length=50, default='your_telegram_id', verbose_name='آیدی تلگرام')
    whatsapp_number = models.CharField(max_length=20, default='09338989886', verbose_name='شماره واتساپ')
    bale_id = models.CharField(max_length=50, default='your_bale_id', verbose_name='آیدی بله', blank=True)

    # About texts
    about_us_text = models.TextField(
        default="مؤسسه حقوقی وکالت‌خانه شادمانی با تکیه بر سال‌ها تجربه...",
        verbose_name='متن معرفی مؤسسه',
        help_text='متنی که در بخش "معرفی مؤسسه" صفحه اصلی نمایش داده می‌شود.'
    )
    about_page_text = models.TextField(
        default="",
        blank=True,
        verbose_name='متن کامل صفحه درباره ما',
        help_text='متن اصلی صفحه درباره ما'
    )

    # Images
    hero_image = models.ImageField(
        upload_to='settings/hero/',
        blank=True,
        null=True,
        verbose_name='تصویر بنر بالای صفحه اصلی'
    )
    landing_about_image = models.ImageField(
        upload_to='settings/about/',
        blank=True,
        null=True,
        verbose_name='تصویر بخش "معرفی مؤسسه" در صفحه اصلی'
    )
    about_page_image = models.ImageField(
        upload_to='settings/about_page/',
        blank=True,
        null=True,
        verbose_name='تصویر بنر صفحه درباره ما'
    )

    # Plan details – Gold
    gold_price = models.CharField(max_length=50, default='۸۵/۰۰۰/۰۰۰', verbose_name='قیمت طرح طلایی (تومان)')
    gold_case_count = models.CharField(max_length=50, default="۳۶", verbose_name='تعداد پرونده‌ها')
    gold_duration = models.CharField(max_length=50, default='۱۲ ماه', verbose_name='مدت قرارداد')
    gold_services = models.TextField(
        default="حضور کارشناس در مجموعه تحت قرارداد، جهت توضیح روند پرونده و سیر پیشرفت آن یک نوبت در ماه\nمشاوره حقوقی در خصوص انعقاد کلیه قرارداد های شرکت\nعضویت در وب سایت وکالت خانه و اختصاص کارتابل شخصی برای شرکت تحت قرارداد جهت نظارت ۲۴ ساعته و آنلاین بر پرونده های مطروحه با امکان مشاهده ریز جزئیات عملکرد وکیل در پرونده ، روند پرونده در دادگاه و PDF لوایح ارسال شده توسط وکیل به دادگاه\nطراحی ، تنظیم و نگارش قرارداد های استخدامی و پرسنلی\nحضور و پیگیری ، دفاع و شرکت در جلسات اداره کار و تامین اجتماعی جهت جلوگیری از تضییع حقوق شرکت\nطراحی ، تنظیم و نگارش کلیه قرارداد ها مربوط به خرید ، فروش و یا معاوضه کالاهای تولیدی ، مواد اولیه ، تجهیزات و دستگاه ها و یا قرارداد های مربوط به انجام خدمات\nحضور کارشناس ارشد در امور قرارداد ها به صلاحدید شرکت جهت مشاوره در لحظه ، چانه زنی های حقوقی و در نهایت انعقاد قرارداد در جلسه انشأ قرارداد دو بار در ماه به درخواست و صلاح دید شرکت\nبرگزاری شورای تخصصی متشکل از وکلا متخصص در زمینه طرح شده توسط شرکت ، و یا قرارداد های خاص و ویژه با حضور مدیر عامل و یا منتخب ایشان. شرکت در یک سال مدت قرارداد خود می‌تواند تا ۶ مرحله به صلاحدید خود و به فراخور اهمیت موضوع درخواست تشکیل شورای تخصصی نماید .",
        verbose_name='خدمات طرح (هر سرویس در یک خط)',
        help_text='هر سرویس را در یک خط جداگانه وارد کنید.'
    )

    # Plan details – Silver
    silver_price = models.CharField(max_length=50, default='۵۵/۰۰۰/۰۰۰', verbose_name='قیمت طرح نقره‌ای (تومان)')
    silver_case_count = models.CharField(max_length=50, default="۱۲", verbose_name='تعداد پرونده‌ها')
    silver_duration = models.CharField(max_length=50, default='۶ ماه', verbose_name='مدت قرارداد')
    silver_services = models.TextField(
        default="حضور کارشناس در مجموعه تحت قرارداد، جهت توضیح روند پرونده و سیر پیشرفت آن یک نوبت در ماه\nمشاوره حقوقی در خصوص انعقاد کلیه قرارداد های شرکت\nعضویت در وب سایت وکالت خانه و اختصاص کارتابل شخصی برای شرکت تحت قرارداد جهت نظارت ۲۴ ساعته و آنلاین بر پرونده های مطروحه با امکان مشاهده ریز جزئیات عملکرد وکیل در پرونده ، روند پرونده در دادگاه و PDF لوایح ارسال شده توسط وکیل به دادگاه\nطراحی ، تنظیم و نگارش قرارداد های استخدامی و پرسنلی\nحضور و پیگیری ، دفاع و شرکت در جلسات اداره کار و تامین اجتماعی جهت جلوگیری از تضییع حقوق شرکت",
        verbose_name='خدمات طرح (هر سرویس در یک خط)',
        help_text='هر سرویس را در یک خط جداگانه وارد کنید.'
    )

    # Plan details – Bronze
    bronze_price = models.CharField(max_length=50, default='۴۵/۰۰۰/۰۰۰', verbose_name='قیمت طرح برنزی (تومان)')
    bronze_case_count = models.CharField(max_length=50, default=3, verbose_name='تعداد پرونده‌ها')
    bronze_duration = models.CharField(max_length=50, default='۳ ماه', verbose_name='مدت قرارداد')
    bronze_services = models.TextField(
        default="حضور کارشناس در مجموعه تحت قرارداد، جهت توضیح روند پرونده و سیر پیشرفت آن یک نوبت در ماه\nمشاوره حقوقی در خصوص انعقاد کلیه قرارداد های شرکت\nعضویت در وب سایت وکالت خانه و اختصاص کارتابل شخصی برای شرکت تحت قرارداد جهت نظارت ۲۴ ساعته و آنلاین بر پرونده های مطروحه با امکان مشاهده ریز جزئیات عملکرد وکیل در پرونده ، روند پرونده در دادگاه و PDF لوایح ارسال شده توسط وکیل به دادگاه",
        verbose_name='خدمات طرح برنزی (هر سرویس در یک خط)',
        help_text='هر سرویس را در یک خط جداگانه وارد کنید.'
    )

    class Meta:
        verbose_name = 'تنظیمات سایت'
        verbose_name_plural = 'تنظیمات سایت'

    def __str__(self):
        return "تنظیمات عمومی سایت"

class FAQ(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question = models.CharField(max_length=255, verbose_name='سوال')
    answer = models.TextField(verbose_name='پاسخ')

    class Meta:
        verbose_name = 'سوال متداول'
        verbose_name_plural = 'سوالات متداول'

    def __str__(self):
        return self.question

class ContactMessage(models.Model):
    STATUS_CHOICES = (
        ('not_answered', 'پاسخ داده نشده'),
        ('answering', 'در حال بررسی'),
        ('answered', 'پاسخ داده شده'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, verbose_name='نام و نام خانوادگی')
    phone = models.CharField(max_length=20, verbose_name='شماره تماس')
    email = models.EmailField(verbose_name='ایمیل (اختیاری)', blank=True, null=True)
    message = models.TextField(verbose_name='متن پیام')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_answered', verbose_name='وضعیت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')

    class Meta:
        verbose_name = 'پیام تماس'
        verbose_name_plural = 'پیام‌های تماس'

    def __str__(self):
        return f"{self.name} - {self.phone}"