from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from faq.models import Category, Tag, FAQ

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed initial data for the FAQ system'

    def handle(self, *args, **options):
        # Create admin user
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123'
            )
            self.stdout.write(self.style.SUCCESS('Admin user created'))

        # Create categories
        categories = [
            {'name': 'General', 'description': 'General questions about the platform'},
            {'name': 'Billing', 'description': 'Questions related to billing and payments'},
            {'name': 'Account Setup', 'description': 'Questions about setting up and managing accounts'},
            {'name': 'Technical Support', 'description': 'Technical questions and troubleshooting'},
        ]

        for cat_data in categories:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'description': cat_data['description']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Category "{category.name}" created'))

        # Create tags
        tags = [
            'Invoice', 'Refund', 'Payment', 'Login', 'Password', 'Profile',
            'API', 'Integration', 'Bug', 'Feature', 'Security', 'Privacy'
        ]

        for tag_name in tags:
            tag, created = Tag.objects.get_or_create(name=tag_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Tag "{tag.name}" created'))

        # Create sample FAQs
        admin_user = User.objects.get(username='admin')
        general_cat = Category.objects.get(name='General')
        billing_cat = Category.objects.get(name='Billing')
        account_cat = Category.objects.get(name='Account Setup')
        tech_cat = Category.objects.get(name='Technical Support')

        faqs = [
            {
                'question': 'What is DeltaX?',
                'answer': 'DeltaX is a Data-Driven Digital Advertising Platform built for Agencies and Advertisers to optimally buy, track, attribute and report media across search, social media, display RTB, mobile, video, and other media channels.',
                'category': general_cat,
                'tags': ['Platform', 'Overview']
            },
            {
                'question': 'How do I reset my password?',
                'answer': 'To reset your password, click on the "Forgot Password" link on the login page. Enter your email address and follow the instructions sent to your email to create a new password.',
                'category': account_cat,
                'tags': ['Password', 'Login', 'Account']
            },
            {
                'question': 'How can I view my invoices?',
                'answer': 'You can view all your invoices by navigating to the Billing section in your account dashboard. Click on the "Invoices" tab to see a list of all your past and current invoices. You can download each invoice as a PDF.',
                'category': billing_cat,
                'tags': ['Invoice', 'Billing', 'Payment']
            },
            {
                'question': 'How do I integrate DeltaX with my existing systems?',
                'answer': 'DeltaX provides REST APIs and webhooks for integration with your existing systems. You can find detailed API documentation in the Developers section of our website. For specific integration needs, please contact our support team.',
                'category': tech_cat,
                'tags': ['API', 'Integration', 'Technical']
            },
            {
                'question': 'What payment methods do you accept?',
                'answer': 'We accept all major credit cards (Visa, MasterCard, American Express), PayPal, and bank transfers for enterprise customers. All payments are processed securely through our payment partners.',
                'category': billing_cat,
                'tags': ['Payment', 'Billing', 'Methods']
            }
        ]

        for faq_data in faqs:
            tags = faq_data.pop('tags')
            faq, created = FAQ.objects.get_or_create(
                question=faq_data['question'],
                defaults={
                    **faq_data,
                    'created_by': admin_user,
                    'updated_by': admin_user
                }
            )
            
            if created:
                # Add tags
                for tag_name in tags:
                    try:
                        tag = Tag.objects.get(name=tag_name)
                        faq.tags.add(tag)
                    except Tag.DoesNotExist:
                        pass
                
                self.stdout.write(self.style.SUCCESS(f'FAQ "{faq.question[:30]}..." created'))

        self.stdout.write(self.style.SUCCESS('Initial data seeding completed'))