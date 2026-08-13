from django import forms
from .models import SiteSetting, FAQ, ContactMessage


class SiteSettingForm(forms.ModelForm):
    class Meta:
        model = SiteSetting
        fields = '__all__'   # Include all fields (no more exclude)
        widgets = {
            # Existing fields
            'number_of_cases': forms.NumberInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'successful_cases': forms.NumberInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'legal_consultations': forms.NumberInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'client_satisfaction': forms.NumberInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'contact_phone': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'contact_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'telegram_id': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'whatsapp_number': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'bale_id': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),

            # New text fields
            'about_us_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'about_page_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),

            # New image fields
            'hero_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'landing_about_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'about_page_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),

            # Plan price, count, duration
            'gold_price': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'gold_case_count': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'gold_duration': forms.TextInput(attrs={'class': 'form-control'}),
            'gold_services': forms.Textarea(attrs={'class': 'form-control', 'rows': 8, 'placeholder': 'هر سرویس در یک خط'}),

            'silver_price': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'silver_case_count': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'silver_duration': forms.TextInput(attrs={'class': 'form-control'}),
            'silver_services': forms.Textarea(attrs={'class': 'form-control', 'rows': 8, 'placeholder': 'هر سرویس در یک خط'}),

            'bronze_price': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'bronze_case_count': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'bronze_duration': forms.TextInput(attrs={'class': 'form-control'}),
            'bronze_services': forms.Textarea(attrs={'class': 'form-control', 'rows': 8, 'placeholder': 'هر سرویس در یک خط'}),
        }

# FAQForm and ContactMessageForm remain unchanged
class FAQForm(forms.ModelForm):
    class Meta:
        model = FAQ
        fields = ['question', 'answer']
        widgets = {
            'question': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'سوال را وارد کنید'}),
            'answer': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'پاسخ را وارد کنید...'}),
        }
        labels = {
            'question': 'سوال',
            'answer': 'پاسخ',
        }

class ContactMessageForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'phone', 'email', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
        }