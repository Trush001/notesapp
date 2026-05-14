from django.shortcuts import render, redirect, get_object_or_404
from django.db import models
from django.template.loader import render_to_string
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.utils import timezone
from django.conf import settings
from .forms import SignupForm, OTPVerificationForm, NoteForm
from .models import User, Note, Category
import random

def home_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'userapp/home.html')

def about_view(request):
    return render(request, 'userapp/about.html')

def contact_view(request):
    if request.method == 'POST':
        # In a real app, you'd process the contact form here
        messages.success(request, "Your message has been sent successfully!")
        return redirect('contact')
    return render(request, 'userapp/contact.html')

def password_reset_request_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            otp = user.generate_otp()
            # Send OTP via email
            html_content = render_to_string('userapp/email/otp_email.html', {'otp': otp, 'purpose': 'Password Reset'})
            send_mail(
                'Password Reset OTP',
                f'Your OTP code for password reset is {otp}',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                html_message=html_content,
                fail_silently=False,
            )
            request.session['reset_user_id'] = user.id
            messages.info(request, "A reset OTP has been sent to your email.")
            return redirect('password_reset_verify')
        except User.DoesNotExist:
            messages.error(request, "No account found with that email address.")
    return render(request, 'userapp/password_reset_request.html')

def password_reset_verify_view(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('password_reset_request')
    
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        entered_otp = request.POST.get('otp')
        if user.otp_code == entered_otp and user.otp_expiry > timezone.now():
            request.session['reset_verified'] = True
            messages.success(request, "OTP verified! Please set your new password.")
            return redirect('password_reset_confirm')
        else:
            messages.error(request, "Invalid or expired OTP.")
    return render(request, 'userapp/password_reset_verify.html')

def password_reset_confirm_view(request):
    if not request.session.get('reset_verified'):
        return redirect('password_reset_request')
    
    user_id = request.session.get('reset_user_id')
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        new_password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password == confirm_password:
            user.set_password(new_password)
            user.otp_code = None # Clear OTP
            user.save()
            # Clean up session
            del request.session['reset_user_id']
            del request.session['reset_verified']
            messages.success(request, "Password reset successful! You can now log in.")
            return redirect('login')
        else:
            messages.error(request, "Passwords do not match.")
            
    return render(request, 'userapp/password_reset_confirm.html')

def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.is_active = False # Deactivate until OTP verified
            user.save()
            otp = user.generate_otp()
            # Send OTP via email (console)
            # Send HTML OTP via email
            html_content = render_to_string('userapp/email/otp_email.html', {'otp': otp})
            send_mail(
                'Verify your account',
                f'Your OTP code is {otp}', # Fallback text
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                html_message=html_content,
                fail_silently=False,
            )
            request.session['otp_user_id'] = user.id
            messages.info(request, "Please enter the OTP sent to your email.")
            return redirect('verify_otp')
    else:
        form = SignupForm()
    return render(request, 'userapp/signup.html', {'form': form})

def verify_otp_view(request):
    user_id = request.session.get('otp_user_id')
    if not user_id:
        return redirect('signup')
    
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        form = OTPVerificationForm(request.POST)
        if form.is_valid():
            entered_otp = form.cleaned_data['otp']
            if user.otp_code == entered_otp and user.otp_expiry > timezone.now():
                user.is_active = True
                user.is_verified = True
                user.otp_code = None
                user.save()
                login(request, user)
                messages.success(request, "Account verified! Welcome to your dashboard.")
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid or expired OTP.")
    else:
        form = OTPVerificationForm()
    return render(request, 'userapp/verify_otp.html', {'form': form})

from .forms import SignupForm, OTPVerificationForm, NoteForm, FolderForm
from .models import User, Note, Category, Folder

@login_required
def dashboard_view(request):
    view_type = request.GET.get('view', 'active')
    folder_id = request.GET.get('folder')
    
    folders = request.user.folders.all().annotate(note_count=models.Count('notes', filter=models.Q(notes__is_deleted=False)))
    recent_notes = Note.objects.filter(user=request.user, is_deleted=False).order_by('-last_opened')[:5]
    
    notes = Note.objects.filter(user=request.user)
    current_folder = None
    
    if view_type == 'favorites':
        notes = notes.filter(is_favorite=True, is_deleted=False)
        title = "Favorites"
    elif view_type == 'archive':
        notes = notes.filter(is_archived=True, is_deleted=False)
        title = "Archive"
    elif view_type == 'trash':
        notes = notes.filter(is_deleted=True)
        title = "Trash"
    else:
        notes = notes.filter(is_archived=False, is_deleted=False)
        title = "My Notes"
        if folder_id:
            current_folder = get_object_or_404(Folder, id=folder_id, user=request.user)
            notes = notes.filter(folder=current_folder)
            title = current_folder.name
        
    return render(request, 'userapp/dashboard.html', {
        'notes': notes,
        'folders': folders,
        'recent_notes': recent_notes,
        'current_folder': current_folder,
        'view_type': view_type,
        'dashboard_title': title
    })

@login_required
def toggle_favorite_view(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    note.is_favorite = not note.is_favorite
    note.save()
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

@login_required
def toggle_archive_view(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    note.is_archived = not note.is_archived
    note.save()
    msg = "Note archived." if note.is_archived else "Note unarchived."
    messages.success(request, msg)
    return redirect('dashboard')

@login_required
def trash_note_view(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    note.is_deleted = True
    note.deleted_at = timezone.now()
    note.save()
    messages.success(request, "Note moved to trash.")
    return redirect('dashboard')

@login_required
def restore_note_view(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    note.is_deleted = False
    note.deleted_at = None
    note.save()
    messages.success(request, "Note restored.")
    return redirect('dashboard')

@login_required
def empty_trash_view(request):
    Note.objects.filter(user=request.user, is_deleted=True).delete()
    messages.success(request, "Trash emptied.")
    return redirect('dashboard')

@login_required
def folder_create_view(request):
    if request.method == 'POST':
        form = FolderForm(request.POST)
        if form.is_valid():
            folder = form.save(commit=False)
            folder.user = request.user
            folder.save()
            messages.success(request, f"Folder '{folder.name}' created.")
        else:
            messages.error(request, "Error creating folder. It might already exist.")
    return redirect('dashboard')

@login_required
def folder_delete_view(request, pk):
    folder = get_object_or_404(Folder, pk=pk, user=request.user)
    folder.delete()
    messages.success(request, "Folder deleted.")
    return redirect('dashboard')

@login_required
def create_note_view(request):
    if request.method == 'POST':
        form = NoteForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            note = form.save(commit=False)
            note.user = request.user
            note.save()
            messages.success(request, "Note submitted and is now pending administrator approval.")
            return redirect('dashboard')
    else:
        form = NoteForm(user=request.user)
    return render(request, 'userapp/note_form.html', {'form': form, 'title': 'Create Note'})

@login_required
def edit_note_view(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    if request.method == 'POST':
        form = NoteForm(request.POST, request.FILES, instance=note, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Note updated successfully!")
            return redirect('dashboard')
    else:
        form = NoteForm(instance=note, user=request.user)
    return render(request, 'userapp/note_form.html', {'form': form, 'title': 'Edit Note'})

@login_required
def delete_note_view(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    note.delete()
    messages.success(request, "Note deleted.")
    return redirect('dashboard')

@login_required
def duplicate_note_view(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    note.pk = None # Create new instance
    note.title = f"Copy of {note.title}"
    note.status = 'pending' # Reset status for the copy
    note.save()
    messages.success(request, "Note duplicated and pending approval.")
    return redirect('dashboard')

@login_required
def sticky_wall_view(request):
    notes = Note.objects.filter(user=request.user, is_sticky=True, is_deleted=False)
    return render(request, 'userapp/sticky_wall.html', {'notes': notes})

@login_required
def whiteboard_view(request):
    if request.method == 'POST':
        # Logic to save canvas as a note will go here if needed,
        # but for now we'll just render the canvas.
        pass
    return render(request, 'userapp/whiteboard.html')

@login_required
def journal_view(request):
    entries = Note.objects.filter(user=request.user, note_type='journal', is_deleted=False).order_by('-created_at')
    return render(request, 'userapp/journal.html', {'entries': entries})

@login_required
def study_view(request):
    notes = Note.objects.filter(user=request.user, is_deleted=False)
    return render(request, 'userapp/study_mode.html', {'notes': notes})

@login_required
def unlock_note_view(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    
    # Update last opened timestamp
    note.last_opened = timezone.now()
    note.save(update_fields=['last_opened'])

    if not note.passcode:
        return render(request, 'userapp/note_detail.html', {'note': note})
    
    if request.method == 'POST':
        entered_passcode = request.POST.get('passcode')
        if entered_passcode == note.passcode:
            return render(request, 'userapp/note_detail.html', {'note': note})
        else:
            messages.error(request, "Incorrect passcode.")
            
    return render(request, 'userapp/unlock_note.html', {'note': note})
