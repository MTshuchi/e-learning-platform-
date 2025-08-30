from rest_framework import serializers
from .models import Course, Lesson, UserProgress


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = '__all__'


class CourseSerializer(serializers.ModelSerializer):
    # show related lessons inside each course
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'created_at', 'lessons']


class UserProgressSerializer(serializers.ModelSerializer):
    # show lesson title instead of only ID
    lesson_title = serializers.ReadOnlyField(source='lesson.title')

    class Meta:
        model = UserProgress
        fields = ['id', 'user', 'lesson', 'lesson_title', 'completed', 'completed_at']
