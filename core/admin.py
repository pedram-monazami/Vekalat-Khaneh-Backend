from django.contrib import admin
from .models import SiteSetting, FAQ, ContactMessage

admin.site.register(SiteSetting)
admin.site.register(FAQ)
admin.site.register(ContactMessage)