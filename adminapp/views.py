from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from userapp.models import User, Note

from django.core.mail import send_mail
from django.conf import settings

@staff_member_required
def admin_dashboard(request):
    total_users = User.objects.count()
    total_notes = Note.objects.count()
    pending_notes_count = Note.objects.filter(status='pending').count()
    blocked_users_count = User.objects.filter(is_active=False).count()
    
    recent_users = User.objects.all().order_by('-date_joined')[:5]
    recent_notes = Note.objects.all().order_by('-created_at')[:5]
    
    context = {
        'total_users': total_users,
        'total_notes': total_notes,
        'pending_notes_count': pending_notes_count,
        'blocked_users_count': blocked_users_count,
        'recent_users': recent_users,
        'recent_notes': recent_notes,
    }
    return render(request, 'adminapp/dashboard.html', context)

@staff_member_required
def manage_users(request):
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'adminapp/manage_users.html', {'users': users})

@staff_member_required
def manage_notes(request):
    pending_notes = Note.objects.filter(status='pending').order_by('-created_at')
    approved_notes = Note.objects.filter(status='approved').order_by('-created_at')
    rejected_notes = Note.objects.filter(status='rejected').order_by('-created_at')
    
    context = {
        'pending_notes': pending_notes,
        'approved_notes': approved_notes,
        'rejected_notes': rejected_notes,
    }
    return render(request, 'adminapp/manage_notes.html', context)

@staff_member_required
def approve_note(request, pk):
    note = get_object_or_404(Note, pk=pk)
    note.status = 'approved'
    note.save()
    
    # Send approval email
    try:
        subject = f"Your Note '{note.title}' has been approved!"
        message = f"Hello {note.user.username},\n\nGood news! Your note titled '{note.title}' has been reviewed and approved by our administration.\n\nYou can now view it on your dashboard.\n\nBest regards,\nNotesApp Team"
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [note.user.email])
        messages.success(request, f"Note '{note.title}' approved and user notified.")
    except Exception as e:
        messages.warning(request, f"Note approved, but failed to send email: {str(e)}")
        
    return redirect('manage_notes')

@staff_member_required
def reject_note(request, pk):
    note = get_object_or_404(Note, pk=pk)
    note.status = 'rejected'
    note.save()
    messages.info(request, f"Note '{note.title}' has been rejected.")
    return redirect('manage_notes')

@staff_member_required
def toggle_user_status(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user.is_superuser:
        messages.error(request, "Cannot modify superuser status.")
    else:
        user.is_active = not user.is_active
        user.save()
        status = "unblocked" if user.is_active else "blocked"
        messages.success(request, f"User {user.username} has been {status}.")
    return redirect('manage_users')

@staff_member_required
def delete_user(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user.is_superuser:
        messages.error(request, "Cannot delete superuser.")
    else:
        user.delete()
        messages.success(request, f"User {user.username} has been deleted.")
    return redirect('manage_users')

@staff_member_required
def edit_user(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.save()
        messages.success(request, "User updated successfully.")
        return redirect('manage_users')
    return render(request, 'adminapp/edit_user.html', {'target_user': user})
