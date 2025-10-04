from django.db import models
from django.core.exceptions import ValidationError
import re, os
from django.utils import timezone
from datetime import timedelta

from django.contrib.auth.hashers import make_password, check_password  

def clean_email(value):
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    if not re.match(pattern, value):
        raise ValidationError("Enter a valid mail address!") 

def user_profile_path(instance, filename):
    ext = filename.split('.')[-1]
    timestamp = timezone.now().strftime('%d%m%Y_%H%M%S')
    new_filename = f'{instance.username}_{timestamp}.{ext}'
    return os.path.join('profile_pics', new_filename)


class userdata(models.Model):
    id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=100)
    email = models.EmailField(validators=[clean_email], unique=True)
    username=models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=128)
    status = models.CharField(
        max_length=1,
        choices=[('0', 'inactive'), ('1', 'active'), ('5', 'deleted')], 
        default='1'
    )
    profile_pic = models.ImageField(
        upload_to = user_profile_path,
        blank=True,
        null=True,
        default='profile_pics/default.jpg')


    class Meta:

        db_table = 'user_data'
        managed = True

def blog_pic_path(instance, filename):
    ext = filename.split('.')[-1]
    timestamp = timezone.now().strftime('%d%m%Y_%H%M%S')
    new_filename = f'{instance.author.full_name}_{timestamp}.{ext}'
    return os.path.join('blog_images', new_filename)



class blogpost(models.Model):
    content_type_choice = (
        ('world', 'World'),
        ('technology', 'Technology'),
        ('travel', 'Travel'),
        ('food', 'Food'),
        ('lifestyle', 'Lifestyle'),
        ('science', 'Science'),
        ('art', 'Art & Culture'),
        ('economy', 'Economy'),
        ('politics', 'Politics'),
        ('health', 'Health'),
        ('style', 'Style'),
        ('society', 'Society'),
        ('ecosystem', 'Ecosystem'),
        ('other', 'Other'),
    )
    status_choice = (
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('removed', 'Removed'),

    )
    id = models.AutoField(primary_key=True)
    content_type = models.CharField(max_length=20, choices=content_type_choice)
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(userdata, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=status_choice, default='published')
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)  
    updated_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)  
    
    blog_pic = models.ImageField(
        upload_to = blog_pic_path,
        blank=True,
        null=True,
        default='blog_images/default_blog.jpg')


    class Meta:
        db_table = 'blog_data'
        
class blog_reaction(models.Model):
    id = models.AutoField(primary_key=True)
    post = models.ForeignKey('blogpost', on_delete=models.CASCADE, related_name="reactions")
    user = models.ForeignKey('userdata', on_delete=models.CASCADE)
    liked = models.BooleanField(default=False)
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    
    class Meta:
        unique_together = ('post', 'user')
        db_table = 'blog_reaction'
    