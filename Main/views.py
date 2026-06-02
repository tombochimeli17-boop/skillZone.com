# At the top of views.py, update the utils import
from .utils import (
    send_ticket_notification, 
    send_confirmation_email,
    send_tutor_application_notification,
    send_report_notification,
    send_newsletter_subscription_notification,
    send_welcome_email,
    send_bulk_newsletter
)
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
from .models import CommunityGroup, GroupMessage, GroupResource, UserGroupReadStatus
from django.utils import timezone
from django.db.models import Q

from .utils import send_tutor_application_notification
# Add this to your existing imports at the top of views.py
from django.contrib.admin.views.decorators import staff_member_required
#=========================================================
from .utils import send_admin_notification, send_welcome_email, send_newsletter_subscription_notification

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
        username_or_matric = request.POST.get('username_or_email')
        password = request.POST.get('password')
        
        # Try to find user by username OR matric_number
        user = None
        
        # First try username
        try:
            user = User.objects.get(username=username_or_matric)
        except User.DoesNotExist:
            pass
        
        # If not found by username, try matric_number
        if not user:
            try:
                user = User.objects.get(matric_number=username_or_matric)
            except User.DoesNotExist:
                pass
        
        # Authenticate with the found username
        if user:
            authenticated_user = authenticate(request, username=user.username, password=password)
            if authenticated_user is not None:
                login(request, authenticated_user)
                return redirect('home')
            else:
                error = 'Invalid password'
        else:
            error = 'Invalid username or matriculation number'
        
        return render(request, 'Main/userAuth/user_login.html', {'error': error})
    
    return render(request, 'Main/userAuth/user_login.html')

def user_signup(request):
    user_error = None
    email_error = None
    matric_error = None
    
    if request.method == 'POST':
        fullname = request.POST.get('fullname')
        username = request.POST.get('username')
        email = request.POST.get('email')
        matric_number = request.POST.get('matric_number')
        department = request.POST.get('department')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        # Check if passwords match
        if password != confirm_password:
            user_error = 'Passwords do not match'
            return render(request, 'Main/userAuth/user_register.html', {
                'user_error': user_error,
                'email_error': email_error,
                'matric_error': matric_error,
                'fullname': fullname,
                'username': username,
                'email': email,
                'matric_number': matric_number,
                'department': department
            })
        
        # Check if username exists
        if User.objects.filter(username=username).exists():
            user_error = 'Username already exists. Try another one.'
        
        # Check if email exists
        elif email and User.objects.filter(email=email).exists():
            email_error = 'Email already registered. Try logging in.'
        
        # Check if matric number exists
        elif matric_number and User.objects.filter(matric_number=matric_number).exists():
            matric_error = 'Matriculation number already registered. Please contact support if this is an error.'
        
        else:
            try:
                # Create user
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                )
                user.fullname = fullname
                user.matric_number = matric_number
                user.department = department
                user.save()
                
                messages.success(request, 'Account created successfully! Please login.')
                return redirect('login')
                
            except IntegrityError as e:
                if 'email' in str(e):
                    email_error = 'Email already registered. Try logging in.'
                elif 'matric_number' in str(e):
                    matric_error = 'Matriculation number already registered.'
                else:
                    user_error = 'Error creating account. Please try again.'
    
    return render(request, 'Main/userAuth/user_register.html', {
        'user_error': user_error,
        'email_error': email_error,
        'matric_error': matric_error
    })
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
    from .utils import send_tutor_application_notification
    
    # Check if user already has a tutor profile
    if hasattr(request.user, 'tutor_profile'):
        tutor_profile = request.user.tutor_profile
        if tutor_profile.approved:
            messages.info(request, 'You are already an approved tutor!')
            return redirect('my_courses')
        else:
            messages.warning(request, 'You already have a pending tutor application. Please wait for admin approval.')
            return redirect('profile')
    
    if request.method == 'POST':
        form = TutorRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            # Check again in case of duplicate submission
            if hasattr(request.user, 'tutor_profile'):
                messages.error(request, 'You already have a tutor profile.')
                return redirect('profile')
            
            tutor_profile = form.save(commit=False)
            tutor_profile.user = request.user
            tutor_profile.approved = False  # Requires admin approval
            tutor_profile.save()
            
            # Send notification to admin
            try:
                send_tutor_application_notification(tutor_profile)
                messages.success(request, 'Your tutor application has been submitted! The admin will review it and notify you via email.')
            except Exception as e:
                print(f"Email error: {e}")
                messages.success(request, 'Your tutor application has been submitted! The admin will review it shortly.')
            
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
#===================================================
from .models import NewsletterSubscriber, SupportTicket, CommunityGroup
from .utils import send_ticket_notification, send_confirmation_email
from django.core.mail import send_mail
from django.db import IntegrityError

# ========== FOOTER & SUPPORT VIEWS ==========

from .utils import send_report_notification

def help_center(request):
    """Help Center page with FAQ and contact form that emails admin"""
    if request.method == 'POST':
        ticket_type = request.POST.get('ticket_type', 'help')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        name = request.POST.get('name', request.user.fullname if request.user.is_authenticated else '')
        email = request.POST.get('email', request.user.email if request.user.is_authenticated else '')
        
        if subject and message and email:
            ticket = SupportTicket.objects.create(
                user=request.user if request.user.is_authenticated else None,
                name=name,
                email=email,
                ticket_type=ticket_type,
                subject=subject,
                message=message
            )
            
            # Send email notification to admin
            send_report_notification(ticket)
            
            messages.success(request, 'Your request has been submitted! The admin will respond shortly.')
            return redirect('help_center')
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    faqs = [...]  # Your FAQ data
    context = {'faqs': faqs, 'user': request.user}
    return render(request, 'Main/pages/help_center.html', context)


def report_issue(request):
    """Report Issue page that emails admin"""
    if request.method == 'POST':
        issue_type = request.POST.get('issue_type')
        subject = request.POST.get('subject')
        description = request.POST.get('description')
        name = request.POST.get('name', request.user.fullname if request.user.is_authenticated else '')
        email = request.POST.get('email', request.user.email if request.user.is_authenticated else '')
        
        if issue_type and subject and description and email:
            ticket = SupportTicket.objects.create(
                user=request.user if request.user.is_authenticated else None,
                name=name,
                email=email,
                ticket_type=issue_type,
                subject=subject,
                message=description
            )
            
            # Send email notification to admin
            send_report_notification(ticket)
            
            messages.success(request, 'Issue reported successfully! The admin will investigate and respond shortly.')
            return redirect('report_issue')
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    context = {'user': request.user}
    return render(request, 'Main/pages/report_issue.html', context)


def subscribe_newsletter(request):
    """Handle newsletter subscription with admin notification"""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        
        if email:
            try:
                subscriber, created = NewsletterSubscriber.objects.get_or_create(
                    email=email,
                    defaults={'is_active': True}
                )
                
                if created:
                    # Send welcome email to subscriber
                    send_welcome_email(email)
                    
                    # Send notification to admin
                    send_newsletter_subscription_notification(email)
                    
                    return JsonResponse({'success': True, 'message': 'Subscribed successfully! Check your email.'})
                else:
                    if not subscriber.is_active:
                        subscriber.is_active = True
                        subscriber.save()
                        send_welcome_email(email)
                        return JsonResponse({'success': True, 'message': 'Subscription reactivated! Check your email.'})
                    return JsonResponse({'success': False, 'message': 'Email already subscribed!'})
            except IntegrityError:
                return JsonResponse({'success': False, 'message': 'Email already subscribed!'})
        else:
            return JsonResponse({'success': False, 'message': 'Please enter a valid email address.'})
    
    return JsonResponse({'success': False, 'message': 'Invalid request.'})


def skill_categories(request):
    """Display all skill/course categories"""
    from .models import CourseCategory, Course
    
    categories = CourseCategory.objects.all()
    
    # Get course count for each category
    for category in categories:
        category.course_count = Course.objects.filter(category=category, is_published=True).count()
    
    context = {
        'categories': categories,
    }
    return render(request, 'Main/pages/skill_categories.html', context)


def join_groups(request):
    """Display community groups"""
    groups = CommunityGroup.objects.filter(is_active=True)
    
    # Get user's joined groups if authenticated
    user_joined_groups = []
    if request.user.is_authenticated:
        user_joined_groups = request.user.joined_groups.values_list('id', flat=True)
    
    if request.method == 'POST' and request.user.is_authenticated:
        group_id = request.POST.get('group_id')
        action = request.POST.get('action')
        
        group = get_object_or_404(CommunityGroup, id=group_id)
        
        if action == 'join':
            group.members.add(request.user)
            messages.success(request, f'You joined {group.name}!')
        elif action == 'leave':
            group.members.remove(request.user)
            messages.success(request, f'You left {group.name}.')
        
        return redirect('join_groups')
    
    context = {
        'groups': groups,
        'user_joined_groups': user_joined_groups,
    }
    return render(request, 'Main/pages/join_groups.html', context)


def create_group(request):
    """Create a new community group"""
    if not request.user.is_authenticated:
        messages.error(request, 'Please login to create a group.')
        return redirect('login')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        category = request.POST.get('category')
        
        if name and description:
            # Create slug from name
            import re
            slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
            
            # Ensure unique slug
            original_slug = slug
            counter = 1
            while CommunityGroup.objects.filter(slug=slug).exists():
                slug = f"{original_slug}-{counter}"
                counter += 1
            
            group = CommunityGroup.objects.create(
                name=name,
                slug=slug,
                description=description,
                category=category,
                created_by=request.user
            )
            group.members.add(request.user)  # Add creator as member
            
            messages.success(request, f'Group "{name}" created successfully!')
            return redirect('join_groups')
        else:
            messages.error(request, 'Please fill in all fields.')
    
    context = {
        'categories': CommunityGroup._meta.get_field('category').choices,
    }
    return render(request, 'Main/pages/create_group.html', context)


def community_guidelines(request):
    """Display community guidelines"""
    guidelines = {
        'be_respectful': {
            'title': 'Be Respectful',
            'description': 'Treat all members with respect. Harassment, hate speech, and bullying will not be tolerated.'
        },
        'no_spam': {
            'title': 'No Spam or Self-Promotion',
            'description': 'Do not spam or excessively promote your own products or services without permission.'
        },
        'stay_on_topic': {
            'title': 'Stay On Topic',
            'description': 'Keep discussions relevant to the group or channel topic.'
        },
        'protect_privacy': {
            'title': 'Protect Privacy',
            'description': "Do not share others' personal information without consent."
        },
        'no_illegal_content': {
            'title': 'No Illegal Content',
            'description': 'Do not share or promote illegal activities or content.'
        },
        'help_others': {
            'title': 'Help Others',
            'description': 'Share knowledge and help fellow learners grow.'
        },
    }
    return render(request, 'Main/pages/community_guidelines.html', {'guidelines': guidelines})


def privacy_policy(request):
    """Privacy Policy page"""
    return render(request, 'Main/pages/privacy_policy.html')


def terms_of_service(request):
    """Terms of Service page"""
    return render(request, 'Main/pages/terms_of_service.html')


def cookie_policy(request):
    """Cookie Policy page"""
    return render(request, 'Main/pages/cookie_policy.html')


def accessibility(request):
    """Accessibility page"""
    return render(request, 'Main/pages/accessibility.html')


# Admin newsletter broadcast view


@staff_member_required
def broadcast_newsletter(request):
    """Admin view to send newsletter to all subscribers"""
    from .utils import send_bulk_newsletter
    
    if request.method == 'POST':
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        if subject and message:
            subscribers = NewsletterSubscriber.objects.filter(is_active=True)
            
            if subscribers.exists():
                success, fail = send_bulk_newsletter(subject, message, subscribers)
                messages.success(request, f'Newsletter sent to {success} subscribers. Failed: {fail}')
            else:
                messages.warning(request, 'No active subscribers found.')
            
            return redirect('broadcast_newsletter')
        else:
            messages.error(request, 'Please fill in both subject and message.')
    
    subscriber_count = NewsletterSubscriber.objects.filter(is_active=True).count()
    context = {
        'subscriber_count': subscriber_count,
    }
    return render(request, 'Main/admin/broadcast_newsletter.html', context)

    #=====================================================================
    # Add to views.py temporarily for testing
def test_email(request):
    from django.core.mail import send_mail
    try:
        send_mail(
            'Test Email',
            'This is a test email from SkillZone',
            settings.DEFAULT_FROM_EMAIL,
            [settings.ADMIN_EMAIL],
            fail_silently=False,
        )
        return HttpResponse("Email sent successfully!")
    except Exception as e:
        return HttpResponse(f"Email error: {e}")

#======================================================
# ========== COMMUNITY CHAT VIEWS ==========

def community_chat(request):
    """Community Group Chat page"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    groups = CommunityGroup.objects.filter(is_active=True)
    
    context = {
        'groups': groups,
    }
    return render(request, 'Main/pages/group_chat.html', context)

@login_required
def get_group_messages(request, group_id):
    """AJAX: Get messages for a specific group"""
    group = get_object_or_404(CommunityGroup, id=group_id, is_active=True)
    
    if not group.members.filter(id=request.user.id).exists():
        return JsonResponse({'error': 'You are not a member of this group'}, status=403)
    
    read_status, created = UserGroupReadStatus.objects.get_or_create(
        user=request.user,
        group=group,
        defaults={'last_read_at': timezone.now()}
    )
    if not created:
        read_status.last_read_at = timezone.now()
        read_status.save()
    
    messages = GroupMessage.objects.filter(group=group).select_related('sender')
    
    messages_data = []
    for msg in messages:
        messages_data.append({
            'id': msg.id,
            'sender': msg.sender.username,
            'sender_fullname': msg.sender.fullname or msg.sender.username,
            'sender_avatar': msg.sender.profile_pic.url if msg.sender.profile_pic else None,
            'content': msg.content,
            'created_at': msg.created_at.strftime("%I:%M %p"),
            'created_date': msg.created_at.strftime("%b %d, %Y"),
            'is_mine': msg.sender == request.user,
        })
    
    return JsonResponse({
        'success': True,
        'group_id': group.id,
        'group_name': group.name,
        'group_avatar': getattr(group, 'avatar', '💬'),
        'member_count': group.members.count(),
        'messages': messages_data,
    })


@login_required
@require_POST
def send_group_message(request, group_id):
    """Send a message to a group"""
    group = get_object_or_404(CommunityGroup, id=group_id, is_active=True)
    
    if not group.members.filter(id=request.user.id).exists():
        return JsonResponse({'error': 'You are not a member of this group'}, status=403)
    
    content = request.POST.get('content', '').strip()
    
    if content:
        message = GroupMessage.objects.create(
            group=group,
            sender=request.user,
            content=content
        )
        
        return JsonResponse({
            'success': True,
            'message': {
                'id': message.id,
                'sender': message.sender.username,
                'sender_fullname': message.sender.fullname or message.sender.username,
                'content': message.content,
                'created_at': message.created_at.strftime("%I:%M %p"),
                'is_mine': True,
            }
        })
    
    return JsonResponse({'error': 'Message cannot be empty'}, status=400)


@login_required
@require_POST
def join_group(request):
    """Display community groups and handle join/leave actions"""
    groups = CommunityGroup.objects.filter(is_active=True)
    
    if request.method == 'POST' and request.user.is_authenticated:
        group_id = request.POST.get('group_id')
        action = request.POST.get('action')
        
        group = get_object_or_404(CommunityGroup, id=group_id)
        
        if action == 'join':
            group.members.add(request.user)
            messages.success(request, f'You joined {group.name}!')
        elif action == 'leave':
            group.members.remove(request.user)
            messages.success(request, f'You left {group.name}.')
        
        return redirect('join_groups')
    
    context = {
        'groups': groups,
    }
    return render(request, 'Main/pages/join_groups.html', context)


@login_required
@require_POST
def leave_group(request, group_id):
    """Leave a community group"""
    try:
        group = get_object_or_404(CommunityGroup, id=group_id, is_active=True)
        group.members.remove(request.user)
        
        return JsonResponse({
            'success': True,
            'message': f'You left {group.name}',
            'member_count': group.members.count()
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def get_group_resources(request, group_id):
    """AJAX: Get resources for a specific group"""
    group = get_object_or_404(CommunityGroup, id=group_id, is_active=True)
    
    if not group.members.filter(id=request.user.id).exists():
        return JsonResponse({'error': 'You are not a member'}, status=403)
    
    resources = GroupResource.objects.filter(group=group).order_by('-created_at')
    
    resources_data = {
        'pdfs': [],
        'documents': [],
        'links': [],
        'images': [],
    }
    
    for res in resources:
        item = {
            'id': res.id,
            'title': res.title,
            'description': res.description,
            'icon': res.get_icon(),
            'type': res.resource_type,
        }
        
        if res.resource_type == 'link':
            item['url'] = res.link_url
            resources_data['links'].append(item)
        elif res.resource_type == 'pdf':
            item['file_url'] = res.file.url if res.file else None
            item['file_size'] = res.file_size
            resources_data['pdfs'].append(item)
        elif res.resource_type == 'document':
            item['file_url'] = res.file.url if res.file else None
            item['file_size'] = res.file_size
            resources_data['documents'].append(item)
        elif res.resource_type == 'image':
            item['file_url'] = res.file.url if res.file else None
            resources_data['images'].append(item)
    
    return JsonResponse({
        'success': True,
        'resources': resources_data
    })


@login_required
@require_POST
def upload_group_resource(request, group_id):
    """Upload a resource to a group"""
    group = get_object_or_404(CommunityGroup, id=group_id, is_active=True)
    
    if not group.members.filter(id=request.user.id).exists():
        return JsonResponse({'error': 'You are not a member'}, status=403)
    
    resource_type = request.POST.get('resource_type')
    title = request.POST.get('title')
    description = request.POST.get('description', '')
    
    if not title:
        return JsonResponse({'error': 'Title is required'}, status=400)
    
    resource = GroupResource(
        group=group,
        title=title,
        description=description,
        resource_type=resource_type,
        uploaded_by=request.user
    )
    
    if resource_type == 'link':
        link_url = request.POST.get('link_url')
        if not link_url:
            return JsonResponse({'error': 'URL is required'}, status=400)
        resource.link_url = link_url
    else:
        file = request.FILES.get('file')
        if not file:
            return JsonResponse({'error': 'File is required'}, status=400)
        resource.file = file
        if file.size < 1024 * 1024:
            resource.file_size = f"{file.size / 1024:.1f} KB"
        else:
            resource.file_size = f"{file.size / (1024*1024):.1f} MB"
    
    resource.save()
    
    return JsonResponse({
        'success': True,
        'message': f'Resource "{title}" uploaded successfully',
        'resource': {
            'id': resource.id,
            'title': resource.title,
            'icon': resource.get_icon(),
        }
    })


@login_required
def search_groups(request):
    """Search for groups by name"""
    query = request.GET.get('q', '').strip()
    
    if query:
        groups = CommunityGroup.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query),
            is_active=True
        )
    else:
        groups = CommunityGroup.objects.filter(is_active=True)
    
    # Get user's joined groups
    user_joined_ids = request.user.joined_groups.values_list('id', flat=True)
    
    groups_data = []
    for group in groups:
        # Get last message
        last_msg = GroupMessage.objects.filter(group=group).order_by('-created_at').first()
        
        groups_data.append({
            'id': group.id,
            'name': group.name,
            'avatar': getattr(group, 'avatar', '💬'),
            'member_count': group.members.count(),
            'is_joined': group.id in user_joined_ids,
            'last_message': last_msg.content[:50] if last_msg else "No messages yet",
            'unread_count': 0,  # You can implement this later
        })
    
    return JsonResponse({
        'success': True,
        'groups': groups_data
    })


@login_required
@require_POST
def create_community_group(request):
    """Create a new community group"""
    import re
    
    name = request.POST.get('name')
    description = request.POST.get('description', '')
    avatar = request.POST.get('avatar', '💬')
    
    if not name:
        return JsonResponse({'error': 'Group name is required'}, status=400)
    
    # Create slug from name
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    
    # Ensure unique slug
    original_slug = slug
    counter = 1
    while CommunityGroup.objects.filter(slug=slug).exists():
        slug = f"{original_slug}-{counter}"
        counter += 1
    
    try:
        group = CommunityGroup.objects.create(
            name=name,
            slug=slug,
            description=description,
            avatar=avatar,
            created_by=request.user,
            is_active=True
            # Remove category if your model doesn't have it
        )
        
        # Add creator as member
        group.members.add(request.user)
        
        return JsonResponse({
            'success': True,
            'message': f'Group "{name}" created successfully!',
            'group': {
                'id': group.id,
                'name': group.name,
                'avatar': group.avatar,
                'member_count': 1,
            }
        })
    except Exception as e:
        return JsonResponse({'error': f'Error creating group: {str(e)}'}, status=500)
        