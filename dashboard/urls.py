from django.urls import path
from . import views

urlpatterns = [
    # Dashboard Home
    path('', views.dashboard_home, name='dashboard_home'),

    # Category Actions (Using str to safely accept both Integer and UUID)
    path('category/add/', views.add_category, name='add_category'),
    path('category/edit/<str:cat_id>/', views.edit_category, name='edit_category'),
    path('category/delete/<str:cat_id>/', views.delete_category, name='delete_category'),

    # Case Actions
    path('case/add/', views.add_case, name='add_case'),
    path('case/edit/<str:case_id>/', views.edit_case, name='edit_case'),
    path('case/delete/<str:case_id>/', views.delete_case, name='delete_case'),
    path('case/file/delete/<str:file_id>/', views.delete_case_file, name='delete_case_file'),

    # Recycle Bin
    path('recycle-bin/', views.recycle_bin, name='recycle_bin'),
    path('restore/<str:item_type>/<str:item_id>/', views.restore_item, name='restore_item'),
    path('permanent-delete/<str:item_type>/<str:item_id>/', views.permanent_delete_item, name='permanent_delete_item'),

    # Admin Only: Manage Assistants
    path('assistants/', views.manage_assistants, name='manage_assistants'),
    path('assistants/add/', views.add_assistant, name='add_assistant'),
    path('assistants/edit/<str:user_id>/', views.edit_assistant, name='edit_assistant'),
    path('assistants/delete/<str:user_id>/', views.delete_assistant, name='delete_assistant'),

    # Admin Only: Site Settings
    path('settings/', views.site_settings_view, name='site_settings_view'),

    # Admin Only: Manage FAQs
    path('faqs/', views.manage_faqs, name='manage_faqs'),
    path('faqs/add/', views.add_faq, name='add_faq'),
    path('faqs/edit/<str:faq_id>/', views.edit_faq, name='edit_faq'),
    path('faqs/delete/<str:faq_id>/', views.delete_faq, name='delete_faq'),

    # Contact Messages
    path('messages/', views.manage_messages, name='manage_messages'),
    path('messages/update/<str:msg_id>/<str:status>/', views.update_message_status, name='update_message_status'),
    path('messages/delete/<str:msg_id>/', views.delete_message, name='delete_message'),

    # Company Management (Admins)
    path('companies/', views.manage_companies, name='manage_companies'),
    path('companies/add/', views.add_company, name='add_company'),
    path('companies/edit/<str:user_id>/', views.edit_company, name='edit_company'),
    path('companies/delete/<str:user_id>/', views.delete_company, name='delete_company'),

    # --- Company Dashboard (Clients) ---
    path('company/', views.company_dashboard, name='company_dashboard'),
    path('company/profile/', views.company_profile, name='company_profile'),

    path('profile/', views.admin_profile, name='admin_profile'),

    # Database Backup/Restore
    path('database/', views.backup_restore_view, name='backup_restore_view'),
    path('database/export/', views.export_database, name='export_database'),
    path('database/import/', views.import_database, name='import_database'),

    # AI Chat (Admin Only)
    path('ai-chat/', views.ai_chat_view, name='ai_chat_view'),
    path('ai-chat/api/', views.ai_chat_api, name='ai_chat_api'),
]