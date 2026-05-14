from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('users/', views.manage_users, name='manage_users'),
    path('notes/', views.manage_notes, name='manage_notes'),
    path('user/<int:pk>/toggle/', views.toggle_user_status, name='toggle_user'),
    path('user/<int:pk>/delete/', views.delete_user, name='delete_user'),
    path('user/<int:pk>/edit/', views.edit_user, name='edit_user'),
    path('note/<int:pk>/approve/', views.approve_note, name='approve_note'),
    path('note/<int:pk>/reject/', views.reject_note, name='reject_note'),
]
