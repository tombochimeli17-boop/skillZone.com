from django.shortcuts import render, HttpResponse, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate,login,logout
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import Http404
from . models import FeedPost,  FeedPostComment

#=========================================================

from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import FeedPost, FeedPostComment
#===========================================================
from django.db.models import Q, Avg, Count  # Add these for course filtering
from .models import (
    FeedPost, 
    FeedPostComment, 
    Course, 
    CourseCategory, 
    CourseModule, 
    CourseLesson, 
    Tutor, 
    Enrollment, 
    UserProgress
)

User = get_user_model()
#=====================================================
# Add this to your existing imports
from django.db.models import Q, Avg, Count
from .models import Course, CourseCategory, CourseModule, CourseLesson, UserProgress, Enrollment
from django.contrib import messages
from django.db import IntegrityError
from django.utils import timezone
from .models import FeedPost, FeedPostComment, Course, Tutor, Enrollment  # Add Course, Tutor, UserCourseEnrollment
# Create your views here.

def public_homepage(request):
    return render(request, 'Main/pages/public_homepage.html')

@login_required
def home(request):
    return render(request, 'Main/pages/home.html')


def user_login(request):
    error = None
    if request.method == 'POST':
        username_or_email = request.POST.get('username_or_email')
        password = request.POST.get('password')
        
        # Check if the input is an email
        if '@' in username_or_email:
            try:
                user = User.objects.get(email=username_or_email)
                username = user.username
            except User.DoesNotExist:
                username = username_or_email  # This will fail auth, which is fine
        else:
            username = username_or_email
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            error = 'Invalid username/email or password'
            return render(request, 'Main/userAuth/user_login.html', {'error': error})
    
    return render(request, 'Main/userAuth/user_login.html', )

def user_signup(request):
    user_error = None
    email_error = None
    if request.method == 'POST':
        fullname = request.POST.get('fullname')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        print(fullname,username,password,email)
        
        if User.objects.filter(username=username).exists():
            user_error = 'Username already exists. Try another one.'
        elif User.objects.filter(email=email).exists():
            email_error = 'Email already registered. Try logging in.'
        else:
            user =  User.objects.create_user(
                 username=username,
                 email=email,
                 password=password,
             )
            user.fullname = fullname
            user.save()
            return redirect('login')

    return render(request, 'Main/userAuth/user_register.html', {'user_error':user_error, 'email_error':email_error} )


@login_required
def user_logout(request):
    logout(request)
    return redirect('welcome')


def about(request):
    return render(request, 'Main/pages/about1.html')



# --------------------FEED POST--------------------
# --------------------FEED POST--------------------
@login_required
def feed_post(request):
    if request.method == 'POST':
        caption = request.POST.get('caption')
        image = request.FILES.get('image')

        if caption or image:
            FeedPost.objects.create(
                caption = caption,
                image = image,
                author=request.user,
            )
            return redirect('feed_view')

    return render(request, 'Main/feed/feed_form.html')


def feed_view(request):
    posts = FeedPost.objects.all().order_by('-created_at')
    return render(request, 'Main/feed/feed_view.html', {'posts':posts})



@login_required
def delete_post(request, id):
    try:
        post = FeedPost.objects.get(id=id)
        
        # Check if the current user is the author of the post
        if post.author != request.user:
            raise PermissionDenied("You can only delete your own posts")
            
        post.delete()
        messages.success(request, 'Post deleted successfully!')
        return redirect('feed_view')
        
    except FeedPost.DoesNotExist:
        raise Http404("Post does not exist")

@login_required
def feed_edit(request, id):
    try:
        post = FeedPost.objects.get(id=id)
        
        # Check if the current user is the author of the post
        if post.author != request.user:
            raise PermissionDenied("You can only edit your own posts")
            
        if request.method == 'POST':
            caption = request.POST.get('caption')
            image = request.FILES.get('image')
            
            # Update fields
            post.caption = caption
            if image:
                post.image = image
            post.save()
            
            messages.success(request, 'Post updated successfully!')
            return redirect('feed_view')
            
        # GET request - show edit form
        return render(request, 'Main/feed/feed_edit.html', {'post': post})
        
    except FeedPost.DoesNotExist:
        raise Http404("Post does not exist")
    


@require_POST
@login_required
def toggle_like(request, post_id):
    post = FeedPost.objects.get(id=post_id)
    user = request.user

    if user in post.likes.all():
        post.likes.remove(user)
        status = 'unliked'
    else:
        post.likes.add(user)
        status = 'liked'

    return JsonResponse({
        'status': status,
        'like_count': post.likes.count()
    })

def post_likes_view(request, post_id):
    post = get_object_or_404(FeedPost, id=post_id)
    liked_users = post.likes.all()
    return render(request, 'Main/feed/likes_feed.html', {'post': post, 'liked_users': liked_users})


def UnderConstruction_404(request):
    return render(request, 'Main/pages/UnderConstruction_404.html')

#==========================================================
# ========== COURSE VIEWS ==========
# Add this entire block at the end of your views.py file

def course_catalog(request):
    """Display all available courses with filtering options"""
    
    courses = Course.objects.filter(
        is_published=True
    ).select_related('category', 'instructor')

    categories = CourseCategory.objects.all()

    # FILTERING
    category_slug = request.GET.get('category')
    if category_slug:
        courses = courses.filter(category__slug=category_slug)

    difficulty = request.GET.get('difficulty')
    if difficulty:
        courses = courses.filter(difficulty_level=difficulty)

    search_query = request.GET.get('q')
    if search_query:
        courses = courses.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # SORTING
    sort_by = request.GET.get('sort', '-created_at')

    if sort_by == 'popular':
        courses = courses.annotate(
            enroll_count=Count('enrolled_students')
        ).order_by('-enroll_count')

    elif sort_by == 'newest':
        courses = courses.order_by('-created_at')

    elif sort_by == 'oldest':
        courses = courses.order_by('created_at')

    else:
        courses = courses.order_by('-created_at')

    # FIXED HERE
    enrolled_course_ids = []
    if request.user.is_authenticated:
        enrolled_course_ids = Enrollment.objects.filter(
            user=request.user
        ).values_list('course_id', flat=True)

    context = {
        'courses': courses,
        'categories': categories,
        'enrolled_course_ids': enrolled_course_ids,
        'current_category': category_slug,
        'current_difficulty': difficulty,
        'search_query': search_query,
        'current_sort': sort_by,
    }

    return render(request, 'Main/courses/course_catalog.html', context)

def course_detail(request, slug):
    """Display detailed information about a single course"""
    course = get_object_or_404(Course, slug=slug, is_published=True)
    
    # Check if current user is enrolled
    is_enrolled = False
    if request.user.is_authenticated:
        is_enrolled = course.enrolled_students.filter(id=request.user.id).exists()
    
    # Get all modules and lessons
    modules = course.modules.all().prefetch_related('lessons')
    
    context = {
        'course': course,
        'modules': modules,
        'is_enrolled': is_enrolled,
    }
    return render(request, 'Main/courses/course_detail.html', context)


@login_required
def enroll_course(request, slug):
    """Enroll the current user in a course"""
    course = get_object_or_404(Course, slug=slug, is_published=True)
    
    if request.method == 'POST':
        # Check if already enrolled
        if course.enrolled_students.filter(id=request.user.id).exists():
            messages.info(request, f'You are already enrolled in {course.title}')
        else:
            # Add to enrolled students
            course.enrolled_students.add(request.user)
            # Create enrollment record
            Enrollment.objects.create(user=request.user, course=course)
            messages.success(request, f'Successfully enrolled in {course.title}!')
        
        return redirect('course_detail', slug=course.slug)
    
    return redirect('course_detail', slug=course.slug)


#courses = Course.objects.filter(is_published=True).select_related('category', 'instructor')
    categories = CourseCategory.objects.all()
#========================================================
# Add this import at the top of views.py (if not already present)
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Course, Tutor, Enrollment

# Add this view function to your views.py

@login_required
def continue_learning(request, course_id):
    """
    Display list of tutors for a course that the student is enrolled in.
    Allows students to connect with tutors via WhatsApp.
    """
    # Get the course
    course = get_object_or_404(Course, id=course_id)
    
    # Check if user is enrolled in this course
    is_enrolled = Enrollment.objects.filter(user=request.user, course=course).exists()
    
    if not is_enrolled:
        messages.error(request, f'You need to enroll in {course.title} first to access tutors.')
        return redirect('course_detail', slug=course.slug)
    
    # Get all available tutors for this course
    tutors = Tutor.objects.filter(course=course, available=True)
    
    # Update last accessed time for enrollment
    enrollment = Enrollment.objects.get(user=request.user, course=course)
    enrollment.last_accessed = timezone.now()
    enrollment.save()
    
    context = {
        'course': course,
        'tutors': tutors,
        'has_tutors': tutors.exists(),
    }
    return render(request, 'Main/courses/continue_learning.html', context)
#================================================================
# Add these imports at the top
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from .models import TutorProfile, TutorRequest, Enrollment
from .forms import TutorRegistrationForm, UserProfileUpdateForm  # We'll create forms

# ========== PROFILE VIEWS ==========

@login_required
def profile_view(request):
    """Display user profile information"""
    user = request.user
    is_tutor = hasattr(user, 'tutor_profile') and user.tutor_profile.approved
    
    context = {
        'user': user,
        'is_tutor': is_tutor,
        'tutor_profile': user.tutor_profile if is_tutor else None,
    }
    return render(request, 'Main/pages/profile.html', context)


@login_required
def edit_profile(request):
    """Edit user profile"""
    if request.method == 'POST':
        form = UserProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileUpdateForm(instance=request.user)
    
    context = {'form': form}
    return render(request, 'Main/pages/edit_profile.html', context)


@login_required
def my_learning(request):
    """Show all courses the user is enrolled in"""
    enrollments = Enrollment.objects.filter(user=request.user).select_related('course')
    
    context = {
        'enrollments': enrollments,
        'has_courses': enrollments.exists(),
    }
    return render(request, 'Main/pages/my_learning.html', context)


@login_required
def my_courses(request):
    """Show courses the user teaches (if they are a tutor)"""
    # Check if user is a tutor
    if not hasattr(request.user, 'tutor_profile'):
        messages.warning(request, 'You are not registered as a tutor yet.')
        return redirect('become_tutor')
    
    tutor_profile = request.user.tutor_profile
    
    if not tutor_profile.approved:
        messages.warning(request, 'Your tutor application is pending approval.')
        return redirect('profile')
    
    # Get all students enrolled in this tutor's course
    course = tutor_profile.skill
    enrollments = Enrollment.objects.filter(course=course).select_related('user')
    
    context = {
        'course': course,
        'enrollments': enrollments,
        'student_count': enrollments.count(),
        'tutor_profile': tutor_profile,
    }
    return render(request, 'Main/pages/my_courses.html', context)


@login_required
def tutor_requests(request):
    """Show requests from students to this tutor"""
    # Check if user is a tutor
    if not hasattr(request.user, 'tutor_profile'):
        # Don't redirect! Just show the template with a message
        context = {
            'is_tutor': False,
            'has_requests': False,
            'requests': [],
            'error_message': 'You are not registered as a tutor. Become a tutor to receive requests.'
        }
        return render(request, 'Main/pages/tutor_requests.html', context)
    
    tutor_profile = request.user.tutor_profile
    
    if not tutor_profile.approved:
        context = {
            'is_tutor': True,
            'is_approved': False,
            'has_requests': False,
            'requests': [],
            'error_message': 'Your tutor application is pending approval. You will receive requests once approved.'
        }
        return render(request, 'Main/pages/tutor_requests.html', context)
    
    # Get all requests for this tutor
    requests_received = TutorRequest.objects.filter(tutor=tutor_profile).select_related('student')
    
    context = {
        'is_tutor': True,
        'is_approved': True,
        'requests': requests_received,
        'has_requests': requests_received.exists(),
        'tutor_profile': tutor_profile,
    }
    return render(request, 'Main/pages/tutor_requests.html', context)


@login_required
def become_tutor(request):
    """Form for users to apply to become a tutor"""
    # Check if already a tutor
    if hasattr(request.user, 'tutor_profile'):
        tutor_profile = request.user.tutor_profile
        if tutor_profile.approved:
            context = {
                'is_already_tutor': True,
                'is_approved': True,
                'tutor_profile': tutor_profile,
            }
        else:
            context = {
                'is_already_tutor': True,
                'is_approved': False,
                'tutor_profile': tutor_profile,
            }
        return render(request, 'Main/pages/become_tutor.html', context)
    
    if request.method == 'POST':
        form = TutorRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            tutor_profile = form.save(commit=False)
            tutor_profile.user = request.user
            tutor_profile.approved = False  # Requires admin approval
            tutor_profile.save()
            messages.success(request, 'Your tutor application has been submitted for approval!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = TutorRegistrationForm()
    
    context = {
        'is_already_tutor': False,
        'form': form,
    }
    return render(request, 'Main/pages/become_tutor.html', context)

@login_required
def settings_view(request):
    """User settings page"""
    if request.method == 'POST':
        # Update user info
        user = request.user
        user.username = request.POST.get('username', user.username)
        user.email = request.POST.get('email', user.email)
        user.fullname = request.POST.get('fullname', user.fullname)
        
        # Handle profile image
        if 'profile_image' in request.FILES:
            user.profile_pic = request.FILES['profile_image']
        
        user.save()
        
        # Handle password change
        new_password = request.POST.get('new_password')
        if new_password:
            user.set_password(new_password)
            user.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password updated successfully!')
        
        messages.success(request, 'Settings updated successfully!')
        return redirect('settings')
    
    context = {'user': request.user}
    return render(request, 'Main/pages/settings.html', context)


@login_required
def update_request_status(request, request_id, status):
    """Update tutor request status (accept/reject)"""
    tutor_request = get_object_or_404(TutorRequest, id=request_id, tutor__user=request.user)
    
    if status in ['accepted', 'rejected']:
        tutor_request.status = status
        tutor_request.save()
        messages.success(request, f'Request {status}!')
    
    return redirect('tutor_requests')

#================================================================



# ========== COMMENT SYSTEM VIEWS ==========

@login_required
def add_comment(request, post_id):
    """Add a comment to a feed post"""
    if request.method == 'POST':
        post = get_object_or_404(FeedPost, id=post_id)
        content = request.POST.get('content', '').strip()
        
        if content:
            comment = FeedPostComment.objects.create(
                post=post,
                author=request.user,
                content=content
            )
            messages.success(request, 'Comment added successfully!')
        else:
            messages.error(request, 'Comment cannot be empty!')
        
        return redirect('feed_view')
    
    return redirect('feed_view')


@login_required
def add_reply(request, comment_id):
    """Add a reply to a comment"""
    if request.method == 'POST':
        parent_comment = get_object_or_404(FeedPostComment, id=comment_id)
        content = request.POST.get('content', '').strip()
        
        if content:
            reply = FeedPostComment.objects.create(
                post=parent_comment.post,
                author=request.user,
                content=content,
                parent=parent_comment
            )
            messages.success(request, 'Reply added successfully!')
        else:
            messages.error(request, 'Reply cannot be empty!')
        
        return redirect('feed_view')
    
    return redirect('feed_view')


@login_required
@require_POST
def delete_comment(request, comment_id):
    """Delete a comment (only author can delete)"""
    comment = get_object_or_404(FeedPostComment, id=comment_id)
    
    if comment.author == request.user:
        comment.delete()
        return JsonResponse({'success': True, 'message': 'Comment deleted successfully!'})
    else:
        return JsonResponse({'success': False, 'message': 'You can only delete your own comments!'}, status=403)


@login_required
@require_POST
def toggle_comment_like(request, comment_id):
    """Like/unlike a comment"""
    comment = get_object_or_404(FeedPostComment, id=comment_id)
    user = request.user
    
    if user in comment.likes.all():
        comment.likes.remove(user)
        liked = False
    else:
        comment.likes.add(user)
        liked = True
    
    return JsonResponse({
        'success': True,
        'liked': liked,
        'like_count': comment.likes.count()
    })


@login_required
def get_comments(request, post_id):
    """Get all comments for a post (AJAX)"""
    post = get_object_or_404(FeedPost, id=post_id)
    comments = post.feedpost_comments.filter(parent__isnull=True).order_by('-created_at')
    
    def build_comment_tree(comment):
        replies = comment.replies.all().order_by('created_at')
        return {
            'id': comment.id,
            'author': comment.author.username,
            'author_fullname': comment.author.fullname or comment.author.username,
            'author_avatar': comment.author.profile_pic.url if comment.author.profile_pic else None,
            'content': comment.content,
            'created_at': comment.created_at.strftime("%b %d, %Y at %I:%M %p"),
            'like_count': comment.likes.count(),
            'is_liked': request.user in comment.likes.all(),
            'is_author': comment.author == request.user,
            'replies': [build_comment_tree(reply) for reply in replies]
        }
    
    comments_data = [build_comment_tree(comment) for comment in comments]
    
    return JsonResponse({
        'success': True,
        'comments': comments_data,
        'total_comments': post.feedpost_comments.count()
    })