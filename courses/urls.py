from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CourseViewSet, LessonViewSet  # ✅ import LessonViewSet
from .views import UserProgressViewSet 

router = DefaultRouter()
router.register(r'courses', CourseViewSet)
router.register(r'lessons', LessonViewSet)  # ✅ register before including

urlpatterns = [
    path('', include(router.urls)),
]
router.register(r'progress', UserProgressViewSet)
 
