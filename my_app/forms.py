from django import forms
from . models import userdata, blogpost, blog_reaction
from django.core.exceptions import ValidationError


class userdataform(forms.ModelForm):
    class Meta:
        model = userdata
        fields = ['full_name', 'email', 'username', 'password']

def clean_email(self):
        email = self.cleaned_data.get('email')
        if userdata.objects.filter(email=email).exists():
            raise ValidationError("Email already registered.")
        return email

def clean_username(self):
        username = self.cleaned_data.get('username')
        if userdata.objects.filter(username=username).exists():
            raise ValidationError("Username already taken.")
        return username


class blogpostform(forms.ModelForm):
    class Meta:
        model = blogpost
        fields = ['title', 'content_type', 'content', 'blog_pic']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your blog title'
            }),
            'content_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write your blog content here...',
                'rows': 20
            }),
            'blog_pic': forms.FileInput(attrs={'class': 'form-control'}),


        }

class blogreactionform(forms.ModelForm):
    class Meta:
        model = blog_reaction
        fields = ['comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Write a comment...'
            })
        }

class userdetailsform(forms.ModelForm):
    class Meta:
        model = userdata
        fields = ['full_name', 'email', 'username', 'profile_pic']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'profile_pic': forms.FileInput(attrs={'class': 'form-control'}),
        }

