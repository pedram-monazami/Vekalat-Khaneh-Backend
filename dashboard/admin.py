from django.contrib import admin
from .models import CaseCategory, LawCase, CaseFile


class CaseFileInline(admin.TabularInline):
    model = CaseFile
    extra = 1  # Number of empty slots to display by default
    readonly_fields = ('id', 'uploaded_at')


@admin.register(CaseCategory)
class CaseCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_deleted', 'created_at')
    list_filter = ('is_deleted', 'created_at')
    search_fields = ('name',)
    readonly_fields = ('id', 'created_at')


@admin.register(LawCase)
class LawCaseAdmin(admin.ModelAdmin):
    list_display = ('name', 'case_number', 'company', 'category', 'lawyer_name', 'is_deleted')
    list_filter = ('is_deleted', 'category', 'company', 'created_at')
    # Using double underscores allows searching by the related company's fields (e.g., username or email)
    search_fields = ('name', 'case_number', 'lawyer_name', 'company__username')
    readonly_fields = ('id', 'created_at')
    inlines = [CaseFileInline]

    # Organizing the form into sections for better UX
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('category', 'company', 'name', 'case_number', 'lawyer_name')
        }),
        ('جزئیات پرونده', {
            'fields': ('case_trend', 'actions_taken')
        }),
        ('وضعیت و تاریخچه', {
            'fields': ('is_deleted', 'id', 'created_at')
        }),
    )


@admin.register(CaseFile)
class CaseFileAdmin(admin.ModelAdmin):
    list_display = ('case', 'get_filename', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('case__name', 'case__case_number')
    readonly_fields = ('id', 'uploaded_at')

    # Wrapper method to display the model's @property with a Persian header
    def get_filename(self, obj):
        return obj.filename

    get_filename.short_description = 'نام فایل'