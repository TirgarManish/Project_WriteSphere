from django import forms
from django.contrib.auth.models import User
from .models import Profile, Post, Comment

class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'required': True, 'minlength': '8', 'placeholder': 'Minimum 8 characters'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'required': True, 'minlength': '8', 'placeholder': 'Confirm your password'}))

    class Meta:
        model = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'required': True, 'minlength': '3', 'maxlength': '150', 'pattern': '^[a-zA-Z0-9_.-]+$'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'required': True, 'type': 'email'}),
        }

    def clean_confirm_password(self):
        password = self.cleaned_data.get('password')
        confirm_password = self.cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match!")
        return confirm_password

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'required': True, 'minlength': '3', 'maxlength': '150', 'pattern': '^[a-zA-Z0-9_.-]+$'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'required': True, 'type': 'email'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['image', 'bio', 'facebook', 'twitter', 'instagram']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'maxlength': '500'}),
            'facebook': forms.URLInput(attrs={'class': 'form-control', 'type': 'url'}),
            'twitter': forms.URLInput(attrs={'class': 'form-control', 'type': 'url'}),
            'instagram': forms.URLInput(attrs={'class': 'form-control', 'type': 'url'}),
        }

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'category', 'tags', 'cover_image', 'content', 'status']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter post title', 'required': True, 'minlength': '5', 'maxlength': '200'}),
            'category': forms.Select(attrs={'class': 'form-select', 'required': True}),
            'tags': forms.SelectMultiple(attrs={'class': 'form-select'}),
            'cover_image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 10, 'placeholder': 'Write your story...', 'required': True, 'minlength': '50'}),
            'status': forms.Select(attrs={'class': 'form-select', 'required': True}),
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Write a comment...', 'required': True, 'minlength': '2', 'maxlength': '500'}),
        }
