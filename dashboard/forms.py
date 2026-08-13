from django import forms
from .models import CaseCategory, LawCase

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={'class': 'form-control', 'multiple': True}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result

class CaseCategoryForm(forms.ModelForm):
    class Meta:
        model = CaseCategory
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام دسته‌بندی...'}),
        }

class LawCaseForm(forms.ModelForm):
    files = MultipleFileField(label='آپلود فایل‌ها', required=False)

    class Meta:
        model = LawCase
        fields = ['category', 'company', 'name', 'case_number', 'lawyer_name', 'case_trend', 'actions_taken']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'company': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'case_number': forms.TextInput(attrs={'class': 'form-control', 'dir': 'ltr'}),
            'lawyer_name': forms.TextInput(attrs={'class': 'form-control'}),
            'case_trend': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'actions_taken': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }