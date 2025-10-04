from django.urls import path
from . import views 

urlpatterns = [
    path('', views.welcome, name='welcome'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login, name='login'),
    path('main/', views.main, name='main'),
    path('add_blog/', views.add_blog, name='add_blog'),
    path('blog/<int:post_id>/', views.blog_detail, name='blog_detail'),
    path('edit_blog/<int:post_id>/', views.edit_blog, name='edit_blog'),
    path('blog/<int:post_id>/like/', views.toggle_like, name='toggle_like'),
    path('blog/<int:post_id>/add_comment/', views.add_comment, name='add_comment'),
    path('search/', views.search, name='search'),
    path("details/<int:user_id>/", views.user_details, name="details"),
    path("edit/<int:user_id>/", views.edit, name="edit"),
    path('blog/<int:post_id>/delete/', views.delete, name='delete'),
    path('logout/', views.logout, name='logout'),

]
