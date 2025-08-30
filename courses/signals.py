from django.db.models.signals import pre_delete
from django.dispatch import receiver
from .models import Course, Lesson
import os

# Delete all lessons when a course is deleted
@receiver(pre_delete, sender=Course)
def delete_lessons_files(sender, instance, **kwargs):
    lessons = Lesson.objects.filter(course=instance)
    for lesson in lessons:
        if lesson.pdf and os.path.isfile(lesson.pdf.path):
            os.remove(lesson.pdf.path)
        if lesson.video and os.path.isfile(lesson.video.path):
            os.remove(lesson.video.path)
        lesson.delete()

# Delete files when a single lesson is deleted
@receiver(pre_delete, sender=Lesson)
def delete_lesson_files(sender, instance, **kwargs):
    if instance.pdf and os.path.isfile(instance.pdf.path):
        os.remove(instance.pdf.path)
    if instance.video and os.path.isfile(instance.video.path):
        os.remove(instance.video.path)
