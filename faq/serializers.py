from rest_framework import serializers
from .models import FAQ, Category, Tag, FAQFeedback, AISuggestionCache
from authentication.serializers import UserSerializer

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'created_at']
        read_only_fields = ['created_at']

class FAQFeedbackSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = FAQFeedback
        fields = ['id', 'faq', 'user', 'feedback_type', 'comment', 'created_at']
        read_only_fields = ['id', 'user', 'faq','created_at']

class FAQListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    created_by = UserSerializer(read_only=True)
    
    class Meta:
        model = FAQ
        fields = ['id', 'question', 'category', 'tags', 'created_by', 'created_at', 'updated_at', 'is_published', 'view_count']

class FAQDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    created_by = UserSerializer(read_only=True)
    updated_by = UserSerializer(read_only=True)
    feedbacks = FAQFeedbackSerializer(many=True, read_only=True)
    
    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer', 'category', 'tags', 'created_by', 'updated_by', 
                  'created_at', 'updated_at', 'is_published', 'view_count', 'feedbacks']

class FAQCreateUpdateSerializer(serializers.ModelSerializer):
    tag_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)
    
    class Meta:
        model = FAQ
        fields = ['question', 'answer', 'category', 'tag_ids', 'is_published']
    
    def create(self, validated_data):
        tag_ids = validated_data.pop('tag_ids', [])
        faq = FAQ.objects.create(**validated_data)
        if tag_ids:
            faq.tags.set(tag_ids)
        return faq
    
    def update(self, instance, validated_data):
        tag_ids = validated_data.pop('tag_ids', None)
        instance = super().update(instance, validated_data)
        if tag_ids is not None:
            instance.tags.set(tag_ids)
        return instance

class AISuggestionSerializer(serializers.Serializer):
    question = serializers.CharField(max_length=1000)
    suggested_answer = serializers.CharField(read_only=True)