from django.shortcuts import render, redirect
from . models import userdata, blogpost, blog_reaction
from . forms import userdataform, blogpostform, blogreactionform, userdetailsform
from datetime import datetime, timedelta 
import os
from django.conf import settings
from django.db.models import Q
from django.contrib import messages
from django.core.files.storage import default_storage
from django.core.files.storage import FileSystemStorage
from django.views.decorators.cache import never_cache
import base64
from django.core.files.base import ContentFile

# import cv2, base64



@never_cache
def welcome(request):
    return render (request, 'welcome.html')


@never_cache
def signup(request):

    if request.method == 'POST':
        form = userdataform(request.POST, request.FILES)
        print("Form Submited!")

        if form.is_valid():
            user = form.save(commit=False)

            print("from is valid!")
            if 'profile_pic' in request.FILES:
                user.profile_pic = request.FILES['profile_pic']
            else:
                user.profile_pic = 'profile_pics/default.jpg'

        
            try:
                user.save()
                messages.success(request, "Registration successful! Now you can log in.")

                return redirect('login')
            except Exception as e:
                messages.error(request, "Something went wrong. Please try again.")
                print(f"Database Error:{e}")
        else:
            print("ERROR!")
            messages.error(request, "Please correct the errors.")

    else:
        form=userdataform()

    return render(request, 'signup.html', {'form':form})


@never_cache
def login(request):
    if request.session.get('user_id'):  
        return redirect('main')

    
    storage = messages.get_messages(request)
    storage.used = True  

    if request.method == 'POST':
        username_or_email = request.POST.get('username')
        password = request.POST.get('password')

        print(f"Trying to login: {username_or_email}, Password: {password}")  

        try:
            user = userdata.objects.get(username=username_or_email, status='1')
        except userdata.DoesNotExist:
            try:
                user = userdata.objects.get(email=username_or_email, status='1')
            except userdata.DoesNotExist:
                user = None
                print ('user not found')

        if user and user.password == password:
            print("Access granted!")

            request.session['user_id'] = user.id
            request.session ['username'] = user.username
            request.session ['full_name'] = user.full_name
            print(request,f'hii {user.username}!')

            return redirect('main')
        else:
            messages.error(request, "Access denied! invalid username/email or password!")
            print('Access denied!')
            print('invalid username/email or password!')
      
    response = render(request, 'login.html')
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    return response



@never_cache
def main(request):
    user_id = request.session.get('user_id')
    recent_posts  = blogpost.objects.filter(status="published").order_by('-id')
    topic = request.GET.get('topic', '')  
    
    if topic:
        recent_posts = recent_posts.filter(content_type__iexact=topic)
    for post in recent_posts:
        post.likes_count = post.reactions.filter(liked=True).count()
        post.comments_count = post.reactions.filter(comment__isnull=False).exclude(comment='').count()
        liked_reactions = blog_reaction.objects.filter(post=post, liked=True).select_related('user')[0:]
        post.liked_by = [reaction.user for reaction in liked_reactions]

    if user_id:
        for post in recent_posts:
            post.user_liked = blog_reaction.objects.filter(
                post=post, user_id=user_id, liked=True
            ).exists()
            post.likes_count = blog_reaction.objects.filter(post=post, liked=True).count()
    else:
        for post in recent_posts:
            post.user_liked = False
            post.likes_count = blog_reaction.objects.filter(post=post, liked=True).count()



    context = {
        'recent_posts': recent_posts,     
        'user_session': request.session,
        'topic':topic
    }

    return render(request, 'main.html', context)  

@never_cache
def logout(request):
    request.session.flush()  
    messages.success(request, "You have been logged out.") 
    return redirect('welcome')

@never_cache
def add_blog(request):
    
    form = blogpostform()


    if request.method == 'POST':
        form = blogpostform(request.POST, request.FILES)

        if form.is_valid():            
                try: 
                    user = userdata. objects.get(id=request.session['user_id'])
                    blog_post = form.save(commit=False)
                    blog_post.author = user
                    blog_post.status = 'published'
                    blog_post.save()
                    
                    
                    print('Blog post created successfully!')
                    return redirect ('main')
                
                except Exception as e:
                    print(f'Error creating blog post:{e}')
        else: 
            form = blogpostform()

    return render(request, 'add_blog.html', {'form': form})
    

@never_cache
def blog_detail(request, post_id):
    
    try:
        post = blogpost.objects.get(id=post_id, status='published')
        comments = post.reactions.filter(comment__isnull=False).exclude(comment__exact='')
        liked_reactions = blog_reaction.objects.filter(post=post, liked=True).select_related('user')[:5]
        post.liked_by = [reaction.user for reaction in liked_reactions]
        post.likes_count = blog_reaction.objects.filter(post=post, liked=True).count()
        post.comments_count = post.reactions.filter(comment__isnull=False).exclude(comment='').count()

        post.user_liked = False
        if request.session.get('user_id'):
                post.user_liked = blog_reaction.objects.filter(
                    post=post, 
                    user_id=request.session['user_id'],
                    liked=True
                ).exists()


    except blogpost.DoesNotExist:
        print(request, 'Blog post not found!')
        return redirect('main')
    
    context = {
        'post': post,
        'user_session': request.session,
        'comments': comments
    }
    return render(request, 'blog_detail.html', context)

@never_cache
def edit_blog(request, post_id):
    post = blogpost.objects.get(id=post_id)


    if post.author.id != request.session.get('user_id'):
        return redirect('blog_detail', post_id=post_id)

    if request.method == 'POST':
        old_file = post.blog_pic
        form = blogpostform(request.POST, request.FILES, instance=post)
        if form.is_valid():
                try:
                    if 'blog_pic' in request.FILES and old_file:
                        old_path = os.path.join(settings.MEDIA_ROOT, old_file.name)
                        if os.path.exists(old_path):
                            os.remove(old_path)

                    post = form.save()

                    print (f'Post updated!{post.id}')
                    return redirect ('blog_detail', post_id=post.id)
                except Exception as e:
                    print (f'Error!{post.id}')
        else: 
            print ('form error!', form.errors)
    else:
        form = blogpostform(instance=post)

    
    return render(request, 'edit_blog.html', {'form': form, 'post':post, 'user_session': request.session})

def toggle_like(request, post_id):
    post = blogpost.objects.get(id=post_id)
    user_id = request.session['user_id']

    reaction, created = blog_reaction.objects.get_or_create(
        post = post,
        user_id = user_id,
    )

    reaction.liked = not reaction.liked 
    reaction.save()


    next_url = request.POST.get('next', '/')
    return redirect(next_url)

@never_cache
def add_comment(request, post_id):
    post = blogpost.objects.get(id=post_id)
    user_id = request.session['user_id']

    if request.method == 'POST':
        form = blogreactionform(request.POST)
        if form.is_valid():
            reaction, create = blog_reaction.objects.get_or_create(
            post = post,
            user_id = user_id,
        )
            reaction.comment = form.cleaned_data['comment']
            reaction.save()
    return redirect('blog_detail', post_id=post.id)   

def search(request):

    query = request.GET.get('q', '').strip()
    recent_posts  = blogpost.objects.filter(status="published").order_by('-id')
    user_id = request.session.get('user_id')
        
    if query:
        recent_posts  = recent_posts.filter(
            Q(title__icontains=query) |  
            Q(content_type__icontains=query) |  
            Q(author__full_name__icontains=query) | 
            Q(author__username__icontains=query)
        ).distinct()

    for post in recent_posts:
        post.likes_count = post.reactions.filter(liked=True).count()
        post.comments_count = post.reactions.filter(comment__isnull=False).exclude(comment='').count()
        liked_reactions = blog_reaction.objects.filter(post=post, liked=True).select_related('user')[0:]
        post.liked_by = [reaction.user for reaction in liked_reactions]

    if user_id:
        for post in recent_posts:
            post.user_liked = blog_reaction.objects.filter(
                post=post, user_id=user_id, liked=True
            ).exists()
            post.likes_count = blog_reaction.objects.filter(post=post, liked=True).count()
    else:
        for post in recent_posts:
            post.user_liked = False
            post.likes_count = blog_reaction.objects.filter(post=post, liked=True).count()

    return render(request, 'main.html', {'recent_posts' : recent_posts})

@never_cache
def delete (request, post_id):
    post = blogpost.objects.get(id=post_id)

    if request.session.get('user_id') == post.author.id:
        post.status = 'removed'
        post.save()
    else:
        print("ERROR DELETE!")

    return redirect('main', )

@never_cache
def user_details(request, user_id):
    user = userdata.objects.get(id=user_id)
    print(f"Showing info of id:{user.id}")
    
    if request.method == 'POST':
        form = userdetailsform(request.POST, request.FILES, instance=user)
        old_file = user.profile_pic
        
        if form.is_valid():
            if 'profile_pic' in request.FILES:
                if old_file and old_file.name != 'profile_pics/default.jpg':
                    try:
                        if default_storage.exists(old_file.name):
                            default_storage.delete(old_file.name)
                    except Exception as e:
                        print(f"Error deleting old file: {e}")
            
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('user_details', user_id=user.id)
        else:
            messages.error(request, "Please correct the errors below.")
            print("Form errors:", form.errors)
    else:
        form = userdetailsform(instance=user)

    context = {
        'user': user,
        'form': form
    }
    return render(request, 'details.html', context)
temp_profilepic = 'temp_profilepic'


@never_cache
def edit(request, user_id):
        user = userdata.objects.get(id=user_id)
        old_file = user.profile_pic

        print (f"Editing user id: {user.id} ")


        if request.method == 'POST' and 'remove_pic' in request.POST:
            if user.profile_pic and user.profile_pic.name != 'profile_pics/default.jpg':
                old_path = os.path.join(settings.MEDIA_ROOT, user.profile_pic.name)
                if os.path.exists(old_path):
                        os.remove(old_path)
            user.profile_pic = 'profile_pics/default.jpg'
            user.save()
            return redirect('edit', user_id=user.id)


        if request.method == 'POST':
            form = userdetailsform(request.POST, request.FILES, instance=user)


            if form.is_valid():
                
                try:
                    if 'profile_pic' in request.FILES:
                        if old_file and old_file.name != 'profile_pics/default.jpg':  
                            old_path = os.path.join(settings.MEDIA_ROOT, old_file.name)
                            if os.path.exists(old_path):
                                os.remove(old_path)

                    user= form.save()
                    user.save()
                    print(f"Data saved successfully! ID: {user.id}")
                    return redirect('details', user_id=user.id)
                
                except Exception as e:
                    print(f"Database Error:{e}")

            else:
                print("Form error:", form.errors)

        else:
            form=userdetailsform(instance=user)
            print("Initializing form with user data")
    
        return render(request, 'edit.html', { 'form': form, 'user': user})         
            
