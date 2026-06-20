"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from core.views import (dashboard, ai_dashboard, meetings_list, finance_list,
    export_pdf_report, marketing_list, users_list, login_view, logout_view,
    user_invite, user_edit, user_delete, change_password_view)

# Customize Django Admin
admin.site.site_header = "Marketing Intelligence Admin"
admin.site.site_title = "Admin Portal"
admin.site.index_title = "Welcome to Marketing Intelligence Backoffice"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', dashboard, name='dashboard'),
    path('marketing/', marketing_list, name='marketing'),
    path('ai-chat/', ai_dashboard, name='ai_dashboard'),
    path('meetings/', meetings_list, name='meetings'),
    path('finance/', finance_list, name='finance'),
    path('users/', users_list, name='users'),
    path('users/invite/', user_invite, name='user_invite'),
    path('users/<int:user_id>/edit/', user_edit, name='user_edit'),
    path('users/<int:user_id>/delete/', user_delete, name='user_delete'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('change-password/', change_password_view, name='change_password'),

    # ── Recuperação de Senha ──────────────────────────────
    path('recuperar-senha/', auth_views.PasswordResetView.as_view(
        template_name='registration/password_reset_form.html',
        email_template_name='registration/password_reset_email.html',
        html_email_template_name='registration/password_reset_email_html.html',
        subject_template_name='registration/password_reset_subject.txt',
        success_url='/recuperar-senha/enviado/',
    ), name='password_reset'),

    path('recuperar-senha/enviado/', auth_views.PasswordResetDoneView.as_view(
        template_name='registration/password_reset_done.html',
    ), name='password_reset_done'),

    path('recuperar-senha/confirmar/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='registration/password_reset_confirm.html',
        success_url='/recuperar-senha/concluido/',
    ), name='password_reset_confirm'),

    path('recuperar-senha/concluido/', auth_views.PasswordResetCompleteView.as_view(
        template_name='registration/password_reset_complete.html',
    ), name='password_reset_complete'),
    path('export-pdf/', export_pdf_report, name='export_pdf'),
    path('api/', include('api.urls')),
    path('api/ai/', include('ai_agent.urls')),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
