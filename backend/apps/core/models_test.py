from django.test import TestCase
from .models import Task

class TaskModelTest(TestCase):
    def test_task_creation(self):
        task = Task.objects.create(title='Test', description='Desc')
        self.assertEqual(task.title, 'Test')
        self.assertFalse(task.completed)

    def test_task_str(self):
        task = Task.objects.create(title='Test')
        self.assertEqual(str(task), 'Test')
