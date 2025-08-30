from rest_framework import serializers
from .models import Course, Lesson, UserProgress

class LessonNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'pdf', 'video']

class CourseSerializer(serializers.ModelSerializer):
    lessons = LessonNestedSerializer(many=True, read_only=True)
    class Meta:
        model = Course
        fields = '__all__'

class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = '__all__'

class UserProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProgress
        fields = '__all__'
