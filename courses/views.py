from django.shortcuts import render
from rest_framework import viewsets
from .models import Course, Lesson, UserProgress
from .serializers import CourseSerializer, LessonSerializer, UserProgressSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone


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
        """
        Returns the percentage of completed lessons in a course for the logged-in user.
        """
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

    @action(detail=False, methods=['post'], url_path='complete/(?P<lesson_id>[^/.]+)')
    def mark_completed(self, request, lesson_id=None):
        """
        Mark a lesson as completed for the logged-in user.
        """
        try:
            lesson = Lesson.objects.get(id=lesson_id)
        except Lesson.DoesNotExist:
            return Response({"error": "Lesson not found"}, status=404)

        progress, created = UserProgress.objects.get_or_create(
            user=request.user, lesson=lesson,
            defaults={"completed": True, "completed_at": timezone.now()}
        )

        if not created:
            progress.completed = True
            progress.completed_at = timezone.now()
            progress.save()

        return Response({
            "message": f"Lesson '{lesson.title}' marked as completed.",
            "lesson_id": lesson.id,
            "completed_at": progress.completed_at
        })

    @action(detail=False, methods=['post'], url_path='uncomplete/(?P<lesson_id>[^/.]+)')
    def unmark_completed(self, request, lesson_id=None):
        """
        Unmark a lesson as completed for the logged-in user.
        """
        try:
            lesson = Lesson.objects.get(id=lesson_id)
        except Lesson.DoesNotExist:
            return Response({"error": "Lesson not found"}, status=404)

        try:
            progress = UserProgress.objects.get(user=request.user, lesson=lesson)
        except UserProgress.DoesNotExist:
            return Response({"error": "Progress record not found for this lesson."}, status=404)

        progress.completed = False
        progress.completed_at = None
        progress.save()

        return Response({
            "message": f"Lesson '{lesson.title}' has been unmarked as completed.",
            "lesson_id": lesson.id
        })

    @action(detail=False, methods=['get'], url_path='course-lessons/(?P<course_id>[^/.]+)')
    def course_lessons_status(self, request, course_id=None):
        """
        Returns all lessons of a course with completion status for the logged-in user.
        Useful for frontend progress bar & checkmarks.
        """
        lessons = Lesson.objects.filter(course_id=course_id).order_by("id")
        user_progress = UserProgress.objects.filter(user=request.user, lesson__course_id=course_id)

        completed_lessons = {p.lesson_id: p.completed for p in user_progress}

        lessons_data = []
        for lesson in lessons:
            lessons_data.append({
                "lesson_id": lesson.id,
                "title": lesson.title,
                "completed": completed_lessons.get(lesson.id, False)
            })

        return Response({
            "course_id": course_id,
            "lessons": lessons_data
        })
