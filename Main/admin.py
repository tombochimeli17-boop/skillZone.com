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
    TutorRequest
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


@admin.register(TutorProfile)
class TutorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'skill', 'approved', 'available')
    list_filter = ('approved', 'available')
    search_fields = ('user__username', 'skill__title')
    list_editable = ('approved', 'available')


@admin.register(TutorRequest)
class TutorRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'tutor', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('student__username', 'tutor__user__username')