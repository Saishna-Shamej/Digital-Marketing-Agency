"""
URL configuration for digimarketproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.urls import path
from . import views

urlpatterns = [
    path('',views.home,name='home'),
    path('login/', views.login, name="login"),
    path('business-register/', views.business_register, name='business_register'),
    path("business-home/", views.business_home, name="business_home"),
    path('logout/', views.logout_view, name='logout'),
    path('settings/', views.settingsPage, name='settings'),
    path("save-settings/", views.save_settings, name="save_settings"),
    path("check-company-id/", views.check_company_id, name="check_company_id"),
    path("check-email/", views.check_email, name="check_email"),
    path("check-phone/", views.check_phone, name="check_phone"),
    path("employee-register/", views.employee_register, name="employee_register"),
    path("department",views.department,name="department"),
    path("designation",views.designation,name="designation"),
    path("update_designation/", views.update_designation, name="update_designation"),
    path("delete_designation/", views.delete_designation, name="delete_designation"),
    path("update_department/", views.update_department, name="update_department"),
    path("delete_department/", views.delete_department, name="delete_department"),
    path('get-departments/<str:company_id>/', views.get_departments, name='get_departments'),
    path('get-designations/<int:department_id>/', views.get_designations, name='get_designations'),
    path('get-notifications/', views.get_notifications, name='get_notifications'),
    path("mark-notification-read/", views.mark_notification_read, name="mark_notification_read"),
    path('login-request/', views.login_request_view, name='login_request'),
    path('login-request-ajax/', views.login_request_ajax, name='login_request_ajax'),
    path('employee/settings/', views.employee_settings, name='employee_settings'),
    path('employee/save-settings/', views.save_employee_settings, name='save_employee_settings'),
    path('dashboard/dm/', views.dm_dashboard, name='dm_dashboard'),
    path('dashboard/dmh/', views.dmh_dashboard, name='dmh_dashboard'),
    path('dashboard/tl/', views.tl_dashboard, name='tl_dashboard'),
    path('dashboard/exe/', views.exe_dashboard, name='exe_dashboard'),
    path('dashboard/hr_tele/', views.hr_tele_dashboard, name='hr_tele_dashboard'),
    path('dashboard/employee/', views.employee_dashboard_redirect, name='employee_dashboard'),
]
