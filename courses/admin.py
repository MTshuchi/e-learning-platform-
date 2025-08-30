from django.contrib import admin
from .models import Course, Lesson

# Inline for lessons inside a course
class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1  # show 1 empty form by default

# Course admin with lessons inline
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')
    search_fields = ('title',)
    list_filter = ('created_at',)
    inlines = [LessonInline]

# Lesson admin separately
@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'created_at')
    search_fields = ('title',)
    list_filter = ('course', 'created_at')
