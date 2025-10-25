from django.contrib import admin
from .models import FAQ, Category, Tag, FAQFeedback, AISuggestionCache

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name', 'description']

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'category', 'created_by', 'is_published', 'view_count', 'created_at']
    list_filter = ['is_published', 'category', 'created_at']
    search_fields = ['question', 'answer']
    filter_horizontal = ['tags']
    readonly_fields = ['created_at', 'updated_at', 'view_count']

@admin.register(FAQFeedback)
class FAQFeedbackAdmin(admin.ModelAdmin):
    list_display = ['faq', 'user', 'feedback_type', 'created_at']
    list_filter = ['feedback_type', 'created_at']
    search_fields = ['faq__question', 'user__email', 'comment']

@admin.register(AISuggestionCache)
class AISuggestionCacheAdmin(admin.ModelAdmin):
    list_display = ['question', 'created_at', 'expires_at']
    search_fields = ['question', 'suggested_answer']
    readonly_fields = ['created_at', 'expires_at']