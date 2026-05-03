from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/<uuid:pk>/', views.patient_detail, name='patient_detail'),
    path('visits/<uuid:pk>/', views.visit_detail, name='visit_detail'),
    # AI API endpoints
    path('api/visits/<uuid:visit_pk>/analyze/', views.api_analyze_visit, name='api_analyze'),
    path('api/visits/<uuid:visit_pk>/copilot/', views.api_copilot_query, name='api_copilot'),
    path('api/visits/<uuid:visit_pk>/education/', views.api_generate_education, name='api_education'),
    path('api/visits/<uuid:visit_pk>/notes/', views.api_update_visit_notes, name='api_notes'),
]
