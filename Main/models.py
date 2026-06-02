from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.utils import timezone

# ========== USER MODEL ==========
class CustomUser(AbstractUser):
    fullname = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )
    
    email = models.EmailField(
        max_length=200,
        null=True,
        blank=True
    )
    
    phone_no = models.CharField(
        max_length=10,
        null=True,
        blank=True
    )
    
    profile_pic = models.ImageField(
        upload_to='profile_pic/',
        null=True,
        blank=True
    )
    matric_number = models.CharField(
        max_length=50,
        unique=True,
        null=True,
        blank=True,
        help_text="Your university matriculation number (e.g., FUK/SCI/2022/001)"
    )
    
    department = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Your department (e.g., Computer Science, Economics)"
    )
    # ========== END NEW FIELDS ==========
    def __str__(self):
        return self.username


# ========== FEED POST MODELS ==========
class FeedPost(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='feed_posts'  
    )
    
    caption = models.TextField(blank=True, null=True)
    
    image = models.ImageField(
        upload_to='feedposts/',
        blank=True,
        null=True
    )
    
    created_at = models.DateTimeField(default=timezone.now)
    
    likes = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='liked_feedposts'  
    )
    
    def __str__(self):
        return f"{self.author.username}'s Post at {self.created_at.strftime('%Y-%m-%d %H:%M')}"


# This should already be in your models.py - if not, add it
class FeedPostComment(models.Model):
    post = models.ForeignKey(
        'FeedPost',
        on_delete=models.CASCADE,
        related_name='feedpost_comments'  
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='feedpost_comments_made'
    )
    content = models.TextField()
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies'
    )
    likes = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='liked_feedpost_comments',
        blank=True
    )
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.author.username}'s Comment on FeedPost {self.post.id}"

    def is_reply(self):
        return self.parent is not None

# ========== COURSE MODELS ==========
class CourseCategory(models.Model):
    """Groups courses by topic (e.g., Web Development, Data Science)"""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Course Categories"
    
    def __str__(self):
        return self.name


class CourseModule(models.Model):
    """A module/chapter within a course (e.g., 'Module 1: Getting Started')"""
    course = models.ForeignKey('Course', on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return f"{self.course.title} - {self.title}"


class Course(models.Model):
    """Main course model - represents a complete learning program"""
    
    DIFFICULTY_LEVELS = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert'),
    ]
    
    # Basic Information
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    category = models.ForeignKey(CourseCategory, on_delete=models.CASCADE, related_name='courses')
    instructor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='courses_created')
    
    # Media
    thumbnail = models.ImageField(upload_to='course_thumbnails/', blank=True, null=True)
    promo_video_url = models.URLField(blank=True, null=True)
    
    # Course Details
    difficulty_level = models.CharField(max_length=20, choices=DIFFICULTY_LEVELS, default='beginner')
    duration_hours = models.PositiveIntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_free = models.BooleanField(default=True)
    is_published = models.BooleanField(default=False)
    
    # Enrollment - Many-to-many for quick access
    enrolled_students = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='courses_enrolled'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    def enrolled_count(self):
        return self.enrolled_students.count()
    
    def total_modules(self):
        return self.modules.count()
    
    def total_lessons(self):
        total = 0
        for module in self.modules.all():
            total += module.lessons.count()
        return total


class CourseLesson(models.Model):
    """An individual lesson within a module"""
    module = models.ForeignKey(CourseModule, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    content = models.TextField()
    video_url = models.URLField(blank=True, null=True)
    duration_minutes = models.PositiveIntegerField(default=0)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return self.title


class Enrollment(models.Model):
    """Track student enrollment in courses with timestamps"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='enrollments'
    )
    course = models.ForeignKey(
        Course, 
        on_delete=models.CASCADE, 
        related_name='enrollments'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'course']
    
    def __str__(self):
        return f"{self.user.username} → {self.course.title}"


class UserProgress(models.Model):
    """Tracks which lessons a user has completed"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='course_progress'
    )
    lesson = models.ForeignKey(CourseLesson, on_delete=models.CASCADE, related_name='user_progress')
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(blank=True, null=True)
    last_watched = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'lesson']
    
    def __str__(self):
        return f"{self.user.username} - {self.lesson.title} - {'Done' if self.is_completed else 'Pending'}"


# ========== TUTOR MODELS ==========
class Tutor(models.Model):
    """Tutor model - connects tutors to courses for WhatsApp consultation"""
    name = models.CharField(max_length=200)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='tutors')
    whatsapp_number = models.CharField(max_length=20, help_text="Enter WhatsApp number with country code (e.g., 1234567890)")
    bio = models.TextField(max_length=500, help_text="Short bio about the tutor's expertise")
    profile_image = models.ImageField(upload_to='tutor_profiles/', blank=True, null=True)
    available = models.BooleanField(default=True)
    expertise_years = models.PositiveIntegerField(default=0, help_text="Years of experience")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.course.title}"
    
    def get_whatsapp_link(self):
        """Generate WhatsApp link with proper formatting"""
        import re
        clean_number = re.sub(r'\D', '', self.whatsapp_number)
        return f"https://wa.me/{clean_number}"


class TutorProfile(models.Model):
    """Extended tutor profile for users who want to teach"""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='tutor_profile'
    )
    skill = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='tutors_teaching')
    whatsapp_number = models.CharField(max_length=20)
    bio = models.TextField(max_length=500)
    profile_image = models.ImageField(upload_to='tutor_profiles/', blank=True, null=True)
    approved = models.BooleanField(default=False)
    available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.skill.title}"
    
    def get_whatsapp_link(self):
        import re
        clean_number = re.sub(r'\D', '', self.whatsapp_number)
        return f"https://wa.me/{clean_number}"


class TutorRequest(models.Model):
    """Student requests to learn from a specific tutor"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='tutor_requests_made'
    )
    tutor = models.ForeignKey(
        TutorProfile, 
        on_delete=models.CASCADE, 
        related_name='requests_received'
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.username} → {self.tutor.user.username} ({self.status})"
    
    #===============================================================
    # Add after your existing models

class NewsletterSubscriber(models.Model):
    """Store newsletter subscribers"""
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.email


class SupportTicket(models.Model):
    """Store support tickets from Help Center and Report Issue"""
    TICKET_TYPES = [
        ('help', 'Help Center'),
        ('report', 'Report Issue'),
        ('technical', 'Technical Issue'),
        ('account', 'Account Related'),
        ('general', 'General Inquiry'),
        ('bug', 'Bug Report'),
        ('feature', 'Feature Request'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='support_tickets',
        null=True,
        blank=True
    )
    name = models.CharField(max_length=200)
    email = models.EmailField()
    ticket_type = models.CharField(max_length=20, choices=TICKET_TYPES)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.ticket_type} - {self.subject[:50]}"


#============================================================
# ========== CHAT & COMMUNITY MODELS ==========

class CommunityGroup(models.Model):
    """Skill sharing groups"""
    CATEGORY_CHOICES = [
        ('web_dev', 'Web Development'),
        ('data_science', 'Data Science'),
        ('mobile_dev', 'Mobile Development'),
        ('design', 'Design'),
        ('marketing', 'Digital Marketing'),
        ('business', 'Business'),
        ('soft_skills', 'Soft Skills'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, null=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='other')  # ← ADD THIS BACK
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL, 
        blank=True, 
        related_name='joined_groups'
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='created_groups'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    avatar = models.CharField(max_length=10, default="💬")
    cover_image = models.ImageField(upload_to='group_covers/', blank=True, null=True)
    
    def __str__(self):
        return self.name
    
    def member_count(self):
        return self.members.count()
    
    def last_message(self):
        from .models import GroupMessage
        last_msg = GroupMessage.objects.filter(group=self).order_by('-created_at').first()
        return last_msg.content[:50] if last_msg else "No messages yet"
    
    def last_message_time(self):
        from .models import GroupMessage
        last_msg = GroupMessage.objects.filter(group=self).order_by('-created_at').first()
        return last_msg.created_at if last_msg else self.created_at
    
    def unread_count(self, user):
        from .models import UserGroupReadStatus, GroupMessage
        if not user.is_authenticated:
            return 0
        last_read = UserGroupReadStatus.objects.filter(user=user, group=self).first()
        if last_read:
            return GroupMessage.objects.filter(
                group=self, 
                created_at__gt=last_read.last_read_at
            ).count()
        return GroupMessage.objects.filter(group=self).count()
    # ========== CHAT AND RESOURCE MODELS ==========
# Add these models after your existing CommunityGroup model

class GroupMessage(models.Model):
    """Messages sent in community groups"""
    group = models.ForeignKey('CommunityGroup', on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_group_messages')
    content = models.TextField()
    file_attachment = models.FileField(upload_to='group_files/', blank=True, null=True)
    file_name = models.CharField(max_length=255, blank=True, null=True)
    file_size = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_edited = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.sender.username}: {self.content[:50]}"


class UserGroupReadStatus(models.Model):
    """Track which messages a user has read in each group"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='group_read_status')
    group = models.ForeignKey('CommunityGroup', on_delete=models.CASCADE, related_name='read_status')
    last_read_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'group']
    
    def __str__(self):
        return f"{self.user.username} - {self.group.name}"


class GroupResource(models.Model):
    """Resources (PDFs, documents, links) shared in groups"""
    RESOURCE_TYPES = [
        ('pdf', 'PDF Document'),
        ('document', 'Document'),
        ('link', 'External Link'),
        ('image', 'Image'),
    ]
    
    group = models.ForeignKey('CommunityGroup', on_delete=models.CASCADE, related_name='resources')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPES)
    file = models.FileField(upload_to='group_resources/', blank=True, null=True)
    file_size = models.CharField(max_length=50, blank=True, null=True)
    link_url = models.URLField(blank=True, null=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='uploaded_resources')
    created_at = models.DateTimeField(auto_now_add=True)
    download_count = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return self.title
    
    def get_icon(self):
        icons = {
            'pdf': '📄',
            'document': '📝',
            'link': '🔗',
            'image': '🖼️'
        }
        return icons.get(self.resource_type, '📎')