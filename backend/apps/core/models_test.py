from django.test import TestCase
from .models import Task

class TaskModelTest(TestCase):
    def test_task_creation(self):
        task = Task.objects.create(
            title='Test Task',
            description='Test description'
        )
        self.assertEqual(task.title, 'Test Task')
        self.assertEqual(task.description, 'Test description')
        self.assertFalse(task.completed)
        self.assertIsNotNone(task.created_at)

    def test_task_string_representation(self):
        task = Task.objects.create(title='Test Task')
        self.assertEqual(str(task), 'Test Task')
