from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, F
from django.utils import timezone
from django.conf import settings
from django.core.cache import cache
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
from groq import Groq
import os
import hashlib

from .models import FAQ, Category, Tag, FAQFeedback, AISuggestionCache
from .serializers import (
    FAQListSerializer, FAQDetailSerializer, FAQCreateUpdateSerializer,
    CategorySerializer, TagSerializer, FAQFeedbackSerializer, AISuggestionSerializer
)

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by('name')
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']

class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all().order_by('name')
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']

class FAQViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'tags', 'is_published']
    search_fields = ['question', 'answer']
    ordering_fields = ['created_at', 'updated_at', 'view_count']
    ordering = ['-created_at']

    def get_queryset(self):
        return FAQ.objects.select_related('category', 'created_by', 'updated_by').prefetch_related('tags', 'feedbacks')

    def get_serializer_class(self):
        if self.action == 'list':
            return FAQListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return FAQCreateUpdateSerializer
        return FAQDetailSerializer

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        FAQ.objects.filter(pk=instance.pk).update(view_count=F('view_count') + 1)
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, updated_by=self.request.user)

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)

    @action(detail=False, methods=['get'])
    def search(self, request):
        query = request.query_params.get('q', '')
        category_id = request.query_params.get('category', None)
        tag_ids = request.query_params.getlist('tags')
        
        faqs = FAQ.objects.filter(is_published=True).order_by('-created_at')  # Add explicit ordering
        
        if query:
            faqs = faqs.filter(
                Q(question__icontains=query) | 
                Q(answer__icontains=query) |
                Q(tags__name__icontains=query)
            ).distinct()
        
        if category_id:
            faqs = faqs.filter(category_id=category_id)
            
        if tag_ids:
            faqs = faqs.filter(tags__id__in=tag_ids).distinct()
        
        page = self.paginate_queryset(faqs)
        if page is not None:
            serializer = FAQListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = FAQListSerializer(faqs, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def feedback(self, request, pk=None):
        faq = self.get_object()
        serializer = FAQFeedbackSerializer(data=request.data)
        
        if serializer.is_valid():
            feedback, created = FAQFeedback.objects.update_or_create(
                faq=faq,
                user=request.user,
                defaults={
                    'feedback_type': serializer.validated_data['feedback_type'],
                    'comment': serializer.validated_data.get('comment', '')
                }
            )
            
            return Response(
                FAQFeedbackSerializer(feedback).data,
                status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



    @action(detail=False, methods=['post'])
    def suggest_answer(self, request):
        question = request.data.get('question', '')
        if not question:
            return Response({'error': 'Question is required'}, status=status.HTTP_400_BAD_REQUEST)

        question_hash = hashlib.md5(question.encode()).hexdigest()
        cache_key = f'ai_suggestion_{question_hash}'

        # Check cache first
        cached_result = cache.get(cache_key)
        if cached_result:
            return Response(cached_result)

        # Check database cache
        db_cache = AISuggestionCache.objects.filter(question=question).first()
        if db_cache and not db_cache.is_expired():
            result = {'question': question, 'suggested_answer': db_cache.suggested_answer}
            cache.set(cache_key, result, timeout=3600)
            return Response(result)

        try:
            # Rate limiting
            rate_limit_key = f'ai_suggestion_rate_limit_{request.user.id}'
            request_count = cache.get(rate_limit_key, 0)
            if request_count >= 5:
                return Response(
                    {'error': 'Rate limit exceeded. Please try again later.'},
                    status=status.HTTP_429_TOO_MANY_REQUESTS
                )

            # Check API key
            api_key = os.environ.get('GROQ_API_KEY')
            if not api_key:
                return Response({'error': 'Groq API key is missing'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            client = Groq(api_key=api_key)

            completion = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that provides concise answers under 200 words."},
                    {"role": "user", "content": f"Please provide a helpful answer to the following question: {question}"}
                ],
                temperature=0.5,
                max_tokens=300,
                top_p=1
            )

            suggested_answer = completion.choices[0].message.content

            # Cache and DB save
            expires_at = timezone.now() + timezone.timedelta(days=7)
            AISuggestionCache.objects.update_or_create(
                question=question,
                defaults={'suggested_answer': suggested_answer, 'expires_at': expires_at}
            )

            cache.set(rate_limit_key, request_count + 1, timeout=3600)
            result = {'question': question, 'suggested_answer': suggested_answer}
            cache.set(cache_key, result, timeout=3600)
            return Response(result)

        except Exception as e:
            return Response({'error': f'Failed to generate suggestion: {str(e)}'},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)
