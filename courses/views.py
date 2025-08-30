from rest_framework import viewsets
from .models import Course, Lesson, UserProgress
from .serializers import CourseSerializer, LessonSerializer, UserProgressSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer

class UserProgressViewSet(viewsets.ModelViewSet):
    serializer_class = UserProgressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserProgress.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'], url_path='course/(?P<course_id>[^/.]+)')
    def course_progress(self, request, course_id=None):
        lessons = Lesson.objects.filter(course_id=course_id)
        total_lessons = lessons.count()
        if total_lessons == 0:
            return Response({"progress": 0, "detail": "No lessons in this course."})

        completed_lessons = UserProgress.objects.filter(
            user=request.user, lesson__course_id=course_id, completed=True
        ).count()

        progress_percentage = (completed_lessons / total_lessons) * 100
        return Response({
            "course_id": course_id,
            "total_lessons": total_lessons,
            "completed_lessons": completed_lessons,
            "progress": round(progress_percentage, 2)
        })
