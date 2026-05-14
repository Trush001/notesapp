from django import forms
from django.contrib.auth import get_user_model
from .models import Note, Folder

User = get_user_model()

class SignupForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'w-full bg-zinc-950 border border-zinc-900 rounded-2xl px-6 py-4 focus:outline-none focus:ring-1 focus:ring-white text-white'}))
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'w-full bg-zinc-950 border border-zinc-900 rounded-2xl px-6 py-4 focus:outline-none focus:ring-1 focus:ring-white text-white'}),
            'email': forms.EmailInput(attrs={'class': 'w-full bg-zinc-950 border border-zinc-900 rounded-2xl px-6 py-4 focus:outline-none focus:ring-1 focus:ring-white text-white'}),
        }

class OTPVerificationForm(forms.Form):
    otp = forms.CharField(max_length=6, widget=forms.TextInput(attrs={'name': 'otp', 'class': 'w-full text-center text-4xl tracking-[1.5rem] font-bold bg-zinc-950 border border-zinc-900 rounded-2xl px-6 py-6 focus:outline-none focus:ring-1 focus:ring-white text-white'}))

class FolderForm(forms.ModelForm):
    class Meta:
        model = Folder
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full bg-zinc-900 border border-zinc-800 rounded-xl px-4 py-3 text-white focus:border-white outline-none', 'placeholder': 'Folder name'}),
        }

class NoteForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super(NoteForm, self).__init__(*args, **kwargs)
        if user:
            self.fields['folder'].queryset = Folder.objects.filter(user=user)

    class Meta:
        model = Note
        fields = ['title', 'description', 'file', 'folder', 'passcode', 'is_pinned']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'w-full bg-transparent border-0 border-b-2 border-zinc-900 focus:border-white rounded-none px-0 py-4 text-3xl font-bold focus:outline-none text-white placeholder:text-zinc-800'}),
            'description': forms.Textarea(attrs={'class': 'w-full bg-transparent border-0 focus:ring-0 text-lg font-light leading-relaxed outline-none resize-none text-zinc-300 placeholder:text-zinc-800', 'rows': 10}),
            'file': forms.FileInput(attrs={'class': 'absolute inset-0 opacity-0 cursor-pointer w-full h-full'}),
            'folder': forms.Select(attrs={'class': 'w-full bg-black border border-zinc-900 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-white text-white appearance-none'}),
            'passcode': forms.PasswordInput(attrs={'class': 'w-full bg-zinc-950 border border-zinc-900 rounded-xl px-4 py-3 text-sm focus:border-white outline-none text-white'}),
            'is_pinned': forms.CheckboxInput(attrs={'class': 'w-4 h-4 rounded border-zinc-800 bg-black checked:bg-white focus:ring-0'}),
        }
