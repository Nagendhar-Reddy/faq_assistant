from django.db import models
from django.utils import timezone
from authentication.models import User

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class FAQ(models.Model):
    question = models.TextField()
    answer = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='faqs')
    tags = models.ManyToManyField(Tag, related_name='faqs', blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_faqs')
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='updated_faqs')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_published = models.BooleanField(default=True)
    view_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.question[:50] + "..." if len(self.question) > 50 else self.question

class FAQFeedback(models.Model):
    POSITIVE = 'positive'
    NEGATIVE = 'negative'
    FEEDBACK_CHOICES = [
        (POSITIVE, '👍'),
        (NEGATIVE, '👎'),
    ]
    
    faq = models.ForeignKey(FAQ, on_delete=models.CASCADE, related_name='feedbacks')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    feedback_type = models.CharField(max_length=10, choices=FEEDBACK_CHOICES)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('faq', 'user')

    def __str__(self):
        return f"{self.user.email} - {self.faq.question[:30]} - {self.get_feedback_type_display()}"

class AISuggestionCache(models.Model):
    question = models.TextField(unique=True)
    suggested_answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_expired(self):
        return timezone.now() > self.expires_at

    def __str__(self):
        return f"AI Suggestion for: {self.question[:30]}..."