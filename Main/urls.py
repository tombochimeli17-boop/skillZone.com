from django.urls import path
from django.conf.urls.static import static
from django.conf import settings

from . import views 

urlpatterns = [
    path('UnderConstruction_404', views.UnderConstruction_404, name='UnderConstruction_404'),
    path('', views.public_homepage, name='welcome'),
    path('home/', views.home, name='home'),
    path('signup/', views.user_signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('about/', views.about, name='about'),
    path('feed_post/', views.feed_post, name='feed_post'),
    path('feed_view/', views.feed_view, name='feed_view'),
    path('feed/<int:id>/edit/', views.feed_edit, name='feed_edit'),
    path('feed/<int:id>/delete/', views.delete_post, name='delete_post'),
    path('toggle-like/<int:post_id>/', views.toggle_like, name='toggle_like'),
    path('post/<int:post_id>/likes/', views.post_likes_view, name='post_likes'),
    
   
    #===========================================
    # Add these URL patterns to your urlpatterns list
# Find your urlpatterns and add these inside:
    # ... your existing URLs ...
    
    # ========== COURSE URLs ==========
    path('courses/', views.course_catalog, name='courses'),
    path('courses/<slug:slug>/', views.course_detail, name='course_detail'),
    path('courses/<slug:slug>/enroll/', views.enroll_course, name='enroll_course'),

#===================================
# Add this to your urlpatterns list
    # ... your existing URLs ...
    
    # Course URLs (add this new one)
    path('course/<int:course_id>/continue-learning/', views.continue_learning, name='continue_learning'),
#==========================================================
    # ... existing URLs ...
    
    # Profile & User Management URLs
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('my-learning/', views.my_learning, name='my_learning'),
    path('tutor/courses/', views.my_courses, name='my_courses'),
    path('requests/', views.tutor_requests, name='tutor_requests'),
    path('become-tutor/', views.become_tutor, name='become_tutor'),
    path('settings/', views.settings_view, name='settings'),
    path('request/<int:request_id>/<str:status>/', views.update_request_status, name='update_request_status'),


#==========================================================================
# Add to your urlpatterns list
path('comment/add/<int:post_id>/', views.add_comment, name='add_comment'),
path('comment/reply/<int:comment_id>/', views.add_reply, name='add_reply'),
path('comment/delete/<int:comment_id>/', views.delete_comment, name='delete_comment'),
path('comment/like/<int:comment_id>/', views.toggle_comment_like, name='toggle_comment_like'),
path('comments/<int:post_id>/', views.get_comments, name='get_comments'),



] 
if settings.DEBUG:
    urlpatterns+= static(settings.MEDIA_URL, document_root = settings.MEDIA_ROOT)
