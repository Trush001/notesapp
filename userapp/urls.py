from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('signup/', views.signup_view, name='signup'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('login/', auth_views.LoginView.as_view(template_name='userapp/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('study/', views.study_view, name='study_mode'),
    path('sticky-wall/', views.sticky_wall_view, name='sticky_wall'),
    path('whiteboard/', views.whiteboard_view, name='whiteboard'),
    path('journal/', views.journal_view, name='journal'),
    path('password-reset/', views.password_reset_request_view, name='password_reset_request'),
    path('password-reset/verify/', views.password_reset_verify_view, name='password_reset_verify'),
    path('password-reset/confirm/', views.password_reset_confirm_view, name='password_reset_confirm'),
    path('folders/create/', views.folder_create_view, name='create_folder'),
    path('folders/<int:pk>/delete/', views.folder_delete_view, name='delete_folder'),
    path('note/<int:pk>/favorite/', views.toggle_favorite_view, name='favorite_note'),
    path('note/<int:pk>/archive/', views.toggle_archive_view, name='archive_note'),
    path('note/<int:pk>/trash/', views.trash_note_view, name='trash_note'),
    path('note/<int:pk>/restore/', views.restore_note_view, name='restore_note'),
    path('trash/empty/', views.empty_trash_view, name='empty_trash'),
    path('note/create/', views.create_note_view, name='create_note'),
    path('note/<int:pk>/edit/', views.edit_note_view, name='edit_note'),
    path('note/<int:pk>/delete/', views.delete_note_view, name='delete_note'),
    path('note/<int:pk>/duplicate/', views.duplicate_note_view, name='duplicate_note'),
    path('note/<int:pk>/view/', views.unlock_note_view, name='view_note'),
]
