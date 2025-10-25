from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from unittest.mock import patch, MagicMock
from .models import FAQ, Category, Tag, FAQFeedback, AISuggestionCache

User = get_user_model()

class FAQModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Test Category',
            description='Test Description'
        )
        self.tag = Tag.objects.create(name='Test Tag')
        self.faq = FAQ.objects.create(
            question='Test Question',
            answer='Test Answer',
            category=self.category,
            created_by=self.user,
            updated_by=self.user
        )
        self.faq.tags.add(self.tag)

    def test_faq_creation(self):
        self.assertEqual(self.faq.question, 'Test Question')
        self.assertEqual(self.faq.answer, 'Test Answer')
        self.assertEqual(self.faq.category, self.category)
        self.assertEqual(self.faq.created_by, self.user)
        self.assertEqual(self.faq.updated_by, self.user)
        self.assertTrue(self.faq.is_published)
        self.assertEqual(self.faq.view_count, 0)
        self.assertIn(self.tag, self.faq.tags.all())

    def test_faq_str(self):
        self.assertEqual(str(self.faq), 'Test Question')

    def test_category_str(self):
        self.assertEqual(str(self.category), 'Test Category')

    def test_tag_str(self):
        self.assertEqual(str(self.tag), 'Test Tag')

    def test_feedback_creation(self):
        feedback = FAQFeedback.objects.create(
            faq=self.faq,
            user=self.user,
            feedback_type=FAQFeedback.POSITIVE,
            comment='Very helpful'
        )
        self.assertEqual(feedback.faq, self.faq)
        self.assertEqual(feedback.user, self.user)
        self.assertEqual(feedback.feedback_type, FAQFeedback.POSITIVE)
        self.assertEqual(feedback.comment, 'Very helpful')

    def test_ai_cache_creation(self):
        from django.utils import timezone
        import datetime
        
        expires_at = timezone.now() + datetime.timedelta(days=7)
        cache = AISuggestionCache.objects.create(
            question='Test Question',
            suggested_answer='Test Answer',
            expires_at=expires_at
        )
        self.assertEqual(cache.question, 'Test Question')
        self.assertEqual(cache.suggested_answer, 'Test Answer')
        self.assertFalse(cache.is_expired())


class FAQAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Test Category',
            description='Test Description'
        )
        self.tag = Tag.objects.create(name='Test Tag')
        self.client.force_authenticate(user=self.user)
        FAQFeedback.objects.all().delete()

    def test_create_category(self):
        url = reverse('category-list')
        data = {
            'name': 'New Category',
            'description': 'New Description'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Category.objects.count(), 2)
        self.assertEqual(Category.objects.get(id=2).name, 'New Category')

    def test_get_categories(self):
        url = reverse('category-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_create_tag(self):
        url = reverse('tag-list')
        data = {'name': 'New Tag'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Tag.objects.count(), 2)
        self.assertEqual(Tag.objects.get(id=2).name, 'New Tag')

    def test_get_tags(self):
        url = reverse('tag-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_create_faq(self):
        url = reverse('faq-list')
        data = {
            'question': 'New Question',
            'answer': 'New Answer',
            'category': self.category.id,
            'tag_ids': [self.tag.id],
            'is_published': True
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(FAQ.objects.count(), 1)
        self.assertEqual(FAQ.objects.get(id=1).question, 'New Question')
        self.assertIn(self.tag, FAQ.objects.get(id=1).tags.all())

    def test_get_faqs(self):
        FAQ.objects.create(
            question='Test Question',
            answer='Test Answer',
            category=self.category,
            created_by=self.user,
            updated_by=self.user
        )
        url = reverse('faq-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_get_faq_detail(self):
        faq = FAQ.objects.create(
            question='Test Question',
            answer='Test Answer',
            category=self.category,
            created_by=self.user,
            updated_by=self.user
        )
        url = reverse('faq-detail', kwargs={'pk': faq.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['question'], 'Test Question')
        
        # Check view count increment
        updated_faq = FAQ.objects.get(id=faq.id)
        self.assertEqual(updated_faq.view_count, 1)

    def test_update_faq(self):
        faq = FAQ.objects.create(
            question='Test Question',
            answer='Test Answer',
            category=self.category,
            created_by=self.user,
            updated_by=self.user
        )
        url = reverse('faq-detail', kwargs={'pk': faq.id})
        data = {
            'question': 'Updated Question',
            'answer': 'Updated Answer',
            'category': self.category.id,
            'is_published': False
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        updated_faq = FAQ.objects.get(id=faq.id)
        self.assertEqual(updated_faq.question, 'Updated Question')
        self.assertEqual(updated_faq.answer, 'Updated Answer')
        self.assertFalse(updated_faq.is_published)

    def test_delete_faq(self):
        faq = FAQ.objects.create(
            question='Test Question',
            answer='Test Answer',
            category=self.category,
            created_by=self.user,
            updated_by=self.user
        )
        url = reverse('faq-detail', kwargs={'pk': faq.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(FAQ.objects.count(), 0)

    def test_search_faqs(self):
        FAQ.objects.create(
            question='Python Question',
            answer='Python Answer',
            category=self.category,
            created_by=self.user,
            updated_by=self.user
        )
        FAQ.objects.create(
            question='Django Question',
            answer='Django Answer',
            category=self.category,
            created_by=self.user,
            updated_by=self.user
        )
        url = reverse('faq-search')
        response = self.client.get(url, {'q': 'Python'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['question'], 'Python Question')

    def test_feedback(self):
        faq = FAQ.objects.create(
            question='Test Question',
            answer='Test Answer',
            category=self.category,
            created_by=self.user,
            updated_by=self.user
        )
        url = reverse('faq-feedback', kwargs={'pk': faq.id})
        data = {
            'feedback_type': FAQFeedback.POSITIVE,
            'comment': 'Very helpful'
        }
        response = self.client.post(url, data, format='json')
        print(response.data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(FAQFeedback.objects.count(), 1)
        feedback = FAQFeedback.objects.get(id=1)
        self.assertEqual(feedback.feedback_type, FAQFeedback.POSITIVE)
        self.assertEqual(feedback.comment, 'Very helpful')


    @patch('faq.views.Groq')
    def test_suggest_answer(self, mock_groq):
        # Clear caches to avoid interference
        from django.core.cache import cache
        cache.clear()
        AISuggestionCache.objects.all().delete()
        
        # Mock the Groq API response
        mock_client = MagicMock()
        mock_groq.return_value = mock_client
        
        # Create a mock completion with non-streaming response
        mock_completion = MagicMock()
        mock_completion.choices = [MagicMock()]
        mock_completion.choices[0].message.content = "This is a suggested answer."
        
        mock_client.chat.completions.create.return_value = mock_completion
        
        url = reverse('faq-suggest-answer')
        data = {'question': 'How to use Django?'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['question'], 'How to use Django?')
        self.assertEqual(response.data['suggested_answer'], 'This is a suggested answer.')
        
        # Verify the cache was created
        self.assertEqual(AISuggestionCache.objects.count(), 1)
        cache = AISuggestionCache.objects.get(id=1)
        self.assertEqual(cache.question, 'How to use Django?')
        self.assertEqual(cache.suggested_answer, 'This is a suggested answer.')

    def test_suggest_answer_cached(self):
        from django.utils import timezone
        import datetime
        from django.core.cache import cache
    
    # Clear the Django cache to ensure we're testing the database cache
        cache.clear()
        
        expires_at = timezone.now() + datetime.timedelta(days=7)
        AISuggestionCache.objects.create(
            question='How to use Django?',
            suggested_answer='This is a cached answer.',
            expires_at=expires_at
        )
        
        url = reverse('faq-suggest-answer')
        data = {'question': 'How to use Django?'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['question'], 'How to use Django?')
        self.assertEqual(response.data['suggested_answer'], 'This is a cached answer.')

    def test_suggest_answer_rate_limit(self):
        from django.core.cache import cache
        rate_limit_key = f'ai_suggestion_rate_limit_{self.user.id}'
        cache.clear() 
        cache.set(rate_limit_key, 5, timeout=3600)
        
        url = reverse('faq-suggest-answer')
        data = {'question': 'How to use Django?'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
        self.assertIn('Rate limit exceeded', response.data['error'])