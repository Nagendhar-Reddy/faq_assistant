# 🧠 FAQ Assistant System

A **Django-based REST API** for managing FAQs with **AI-powered answer suggestions** using the **Groq API**.

---

## 🚀 Features

- ✅ CRUD operations for **FAQs**, **Categories**, and **Tags**
- 🔍 Advanced **search** and **filtering**
- 🤖 AI-powered **answer suggestions** (Groq API)
- 👍👎 **User feedback system**
- ⚡ **Caching** for AI suggestions
- ⏱️ **Rate limiting** for AI endpoints
- 🔐 **Token-based authentication**
- 📘 **Comprehensive API documentation**

---

## 🧩 Technology Stack

| Component | Technology |
|------------|-------------|
| **Backend** | Django, Django REST Framework |
| **Database** | SQLite (configurable to PostgreSQL / MySQL) |
| **AI Integration** | Groq API |
| **Authentication** | Django Token Authentication |
| **Caching** | Django Caching Framework |

---

## 🛠️ Setup Instructions

### 🧾 Prerequisites
- Python **3.8+**
- `pip`
- A valid **Groq API Key**

---

### ⚙️ Installation

#### 1. Clone the repository
```   
git clone https://github.com/Nagendhar-Reddy/faq_assistant.git
cd faq_assistant
2. Create and activate a virtual environment
   
  
python -m venv venv
# On Linux / Mac
source venv/bin/activate
# On Windows
venv\Scripts\activate
3. Install dependencies
   
  
pip install -r requirements.txt
4. Configure environment variables
Create a .env file in the project root and add:

env
 
SECRET_KEY=your-secret-key-here
DEBUG=True
GROQ_API_KEY=your-groq-api-key-here
5. Run migrations

python manage.py makemigrations
python manage.py migrate
6. Create a superuser
   
 --
python manage.py createsuperuser
7. Seed initial data
   
  
python manage.py seed_data
8. Start the development server
   
  
python manage.py runserver
The API will be available at:
👉 http://127.0.0.1:8000/api/

🌐 API Endpoints
🔑 Authentication
Register
POST /api/auth/register/

json
  
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "testpass123",
  "first_name": "Test",
  "last_name": "User"
}
Login
POST /api/auth/login/

json
  
{
  "email": "test@example.com",
  "password": "testpass123"
}
Response:

json
  
{
  "token": "your-token-here",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "first_name": "Test",
    "last_name": "User"
  }
}
Include this header for all authenticated requests:

makefile
  
Authorization: Token your-token-here
📂 Categories
Action	Method	Endpoint
List	GET	/api/categories/
Create	POST	/api/categories/
Retrieve	GET	/api/categories/{id}/
Update	PUT / PATCH	/api/categories/{id}/
Delete	DELETE	/api/categories/{id}/

Example Create Request:

json
  
{
  "name": "New Category",
  "description": "New Description"
}
🏷️ Tags
Action	Method	Endpoint
List	GET	/api/tags/
Create	POST	/api/tags/

Example Create Request:

json
  
{
  "name": "New Tag"
}
❓ FAQs
Action	Method	Endpoint
List	GET	/api/faqs/
Create	POST	/api/faqs/
Retrieve	GET	/api/faqs/{id}/
Search	GET	/api/faqs/search/

Example Create Request:

json
  
{
  "question": "Your question here",
  "answer": "Your answer here",
  "category": 1,
  "tag_ids": [1, 2],
  "is_published": true
}
💬 Feedback
POST /api/faqs/{id}/feedback/

json
  
{
  "feedback_type": "positive",
  "comment": "Optional comment"
}
🤖 AI-Powered Answer Suggestion
POST /api/faqs/suggest_answer/

json
  
{
  "question": "Your question here"
}
Response:

json
  
{
  "question": "Your question here",
  "suggested_answer": "AI-generated answer here"
}
🧱 Database Schema
Model	Description
User	Custom user model extending AbstractUser
Category	Logical grouping of FAQs
Tag	Keywords for classifying FAQs
FAQ	Core question–answer entity
FAQFeedback	User feedback (👍/👎) on FAQs
AISuggestionCache	Caches AI-generated answers

⚖️ Rate Limiting
The AI suggestion endpoint is limited to 5 requests/hour per user to prevent abuse.

🧠 Caching
AI suggestions are cached in:

Django’s in-memory or Redis cache

The database (AISuggestionCache)

Cached results are stored for 7 days to improve speed and reduce API usage.

⚙️ Development Notes
Keep .env and db.sqlite3 ignored in Git (see .gitignore)

Use seed_data command to populate initial categories, tags, and FAQs

For production, update DATABASES in settings.py to use PostgreSQL or MySQL

All APIs require the header:

makefile
  
Authorization: Token <your-token>
📜 License
This project is licensed under the MIT License.

