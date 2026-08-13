from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('about/', views.about_page, name='about_page'),
    path('contact/', views.contact_page, name='contact_page'),
    path('plan/<str:plan_type>/', views.plan_detail, name='plan_detail'), # plan_type can be 'gold', 'silver', 'bronze'
]