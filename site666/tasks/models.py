from django.conf import settings
from django.db import models
from django.urls import reverse


class Task(models.Model):
    STATUS_NEW = 'new'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_DONE = 'done'

    STATUS_CHOICES = [
        (STATUS_NEW, 'Нове'),
        (STATUS_IN_PROGRESS, 'В роботі'),
        (STATUS_DONE, 'Виконано'),
    ]

    PRIORITY_LOW = 'low'
    PRIORITY_MEDIUM = 'medium'
    PRIORITY_HIGH = 'high'

    PRIORITY_CHOICES = [
        (PRIORITY_LOW, 'Низький'),
        (PRIORITY_MEDIUM, 'Середній'),
        (PRIORITY_HIGH, 'Високий'),
    ]

    title = models.CharField('назва', max_length=160)
    description = models.TextField('опис')
    status = models.CharField('статус', max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    priority = models.CharField('пріоритет', max_length=20, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM)
    due_date = models.DateField('термін виконання')
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tasks',
        verbose_name='автор',
    )
    created_at = models.DateTimeField('створено', auto_now_add=True)
    updated_at = models.DateTimeField('оновлено', auto_now=True)

    class Meta:
        ordering = ['due_date', '-created_at']
        verbose_name = 'завдання'
        verbose_name_plural = 'завдання'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('task_detail', kwargs={'pk': self.pk})


class Comment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField('коментар')
    created_at = models.DateTimeField('створено', auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = 'коментар'
        verbose_name_plural = 'коментарі'

    def __str__(self):
        return f'{self.author}: {self.text[:40]}'
