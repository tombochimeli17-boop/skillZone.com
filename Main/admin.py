from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    CustomUser, 
    FeedPost, 
    FeedPostComment,
    CourseCategory,
    Course,
    CourseModule,
    CourseLesson,
    Enrollment,  # ← Changed from UserCourseEnrollment
    UserProgress,
    Tutor,
    TutorProfile,
    TutorRequest,
    
    NewsletterSubscriber,  # ← ADD THIS
    SupportTicket,         # ← ADD THIS
    CommunityGroup         # ← ADD THIS

)

# ========== USER ADMIN ==========
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'fullname', 'phone_no', 'is_staff')
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('fullname', 'email', 'phone_no', 'profile_pic')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'email', 'fullname', 'phone_no'),
        }),
    )
    
    search_fields = ('username', 'email', 'fullname', 'phone_no')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups')

admin.site.register(CustomUser, CustomUserAdmin)


# ========== FEED POST ADMIN ==========
class FeedPostAdmin(admin.ModelAdmin):
    list_display = ('author', 'caption_preview', 'created_at', 'like_count')
    list_filter = ('created_at', 'author')
    search_fields = ('caption', 'author__username')
    date_hierarchy = 'created_at'
    
    def caption_preview(self, obj):
        return obj.caption[:50] + '...' if obj.caption else ''
    caption_preview.short_description = 'Caption Preview'
    
    def like_count(self, obj):
        return obj.likes.count()
    like_count.short_description = 'Likes'

admin.site.register(FeedPost, FeedPostAdmin)


# ========== FEED POST COMMENT ADMIN ==========
@admin.register(FeedPostComment)
class FeedPostCommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'post', 'content_preview', 'created_at')
    list_filter = ('created_at', 'author')
    search_fields = ('content', 'author__username')
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if obj.content else ''
    content_preview.short_description = 'Comment'


# ========== COURSE ADMIN ==========
@admin.register(CourseCategory)
class CourseCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


class CourseLessonInline(admin.TabularInline):
    model = CourseLesson
    extra = 1
    fields = ('title', 'order', 'duration_minutes', 'video_url', 'content')


class CourseModuleInline(admin.TabularInline):
    model = CourseModule
    extra = 1
    fields = ('title', 'order', 'description')
    inlines = [CourseLessonInline]


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'category', 'difficulty_level', 'is_published', 'is_free')
    list_filter = ('is_published', 'is_free', 'difficulty_level', 'category')
    search_fields = ('title', 'description', 'instructor__username')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [CourseModuleInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'description', 'category', 'instructor')
        }),
        ('Media', {
            'fields': ('thumbnail', 'promo_video_url')
        }),
        ('Course Details', {
            'fields': ('difficulty_level', 'duration_hours', 'price', 'is_free', 'is_published')
        }),
        ('Enrollment Stats', {
            'fields': ('enrolled_students',),
            'classes': ('collapse',)
        })
    )


@admin.register(CourseModule)
class CourseModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')
    list_filter = ('course',)
    search_fields = ('title',)


@admin.register(CourseLesson)
class CourseLessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'module', 'order', 'duration_minutes')
    list_filter = ('module__course',)
    search_fields = ('title',)


# ========== ENROLLMENT ADMIN ==========
@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'created_at')
    list_filter = ('created_at', 'course')
    search_fields = ('user__username', 'course__title')


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'lesson', 'is_completed', 'completed_at')
    list_filter = ('is_completed',)
    search_fields = ('user__username', 'lesson__title')


# ========== TUTOR ADMIN ==========
@admin.register(Tutor)
class TutorAdmin(admin.ModelAdmin):
    list_display = ('name', 'course', 'whatsapp_number', 'available', 'expertise_years')
    list_filter = ('available', 'course')
    search_fields = ('name', 'bio', 'course__title')
    list_editable = ('available',)

@admin.register(TutorRequest)
class TutorRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'tutor', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('student__username', 'tutor__user__username')

#======================================================================
@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at', 'is_active')
    list_filter = ('is_active', 'subscribed_at')
    search_fields = ('email',)
    actions = ['send_test_email']
    
    def send_test_email(self, request, queryset):
        from .utils import send_welcome_email
        for subscriber in queryset:
            send_welcome_email(subscriber.email)
        self.message_user(request, f"Test email sent to {queryset.count()} subscribers")
    send_test_email.short_description = "Send test welcome email"


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ('ticket_type', 'name', 'email', 'subject', 'status', 'created_at')
    list_filter = ('status', 'ticket_type', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    list_editable = ('status',)
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Ticket Information', {
            'fields': ('ticket_type', 'subject', 'message', 'status')
        }),
        ('User Information', {
            'fields': ('name', 'email', 'user')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(TutorProfile)
class TutorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'skill', 'approved', 'available', 'created_at')
    list_filter = ('approved', 'available', 'skill')
    search_fields = ('user__username', 'user__email', 'bio')
    list_editable = ('approved', 'available')
    actions = ['approve_selected']
    
    def approve_selected(self, request, queryset):
        from .utils import send_admin_notification
        count = queryset.update(approved=True)
        
        # Send approval email to tutor
        for tutor in queryset:
            try:
                send_mail(
                    subject='Your Tutor Application is Approved!',
                    message=f'Congratulations {tutor.user.username}! Your application to teach {tutor.skill.title} has been approved.',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[tutor.user.email],
                    fail_silently=True,
                )
            except:
                pass
        
        self.message_user(request, f"{count} tutor applications approved")
    approve_selected.short_description = "Approve selected tutors"

#=====================================
from .models import CommunityGroup, GroupMessage, GroupResource, UserGroupReadStatus

@admin.register(CommunityGroup)
class CommunityGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'member_count', 'created_by', 'created_at', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ('members',)

@admin.register(GroupMessage)
class GroupMessageAdmin(admin.ModelAdmin):
    list_display = ('group', 'sender', 'content_preview', 'created_at')
    list_filter = ('created_at', 'group')
    search_fields = ('content', 'sender__username')
    
    def content_preview(self, obj):
        return obj.content[:50]

@admin.register(GroupResource)
class GroupResourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'group', 'resource_type', 'uploaded_by', 'created_at')
    list_filter = ('resource_type', 'group')
    search_fields = ('title', 'description')