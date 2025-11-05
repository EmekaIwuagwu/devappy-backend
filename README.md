# DevApply Backend

AI-powered job application automation platform backend built with FastAPI.

## 🚀 Features

- **Authentication System**: JWT-based authentication with email verification
- **User Profile Management**: Comprehensive user profiles with professional information
- **Resume Management**: Upload and manage multiple resumes with Cloudinary integration
- **AI Configuration**: Configure job search preferences and automation settings
- **Application Tracking**: Track all job applications with status updates
- **Dashboard & Analytics**: Real-time statistics and insights
- **Subscription Management**: Multiple subscription tiers with Paystack payment integration
- **Background Jobs**: Celery-based job automation (coming soon)
- **OAuth Integration**: Google and GitHub authentication (coming soon)

## 🛠️ Technology Stack

- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT tokens + OAuth2
- **Background Jobs**: Celery with Redis
- **File Storage**: Cloudinary
- **Payment Gateway**: Paystack API
- **Email**: SMTP/SendGrid
- **AI/ML**: OpenAI API
- **Web Scraping**: Selenium/Playwright

## 📋 Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (recommended)

## 🔧 Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd devappy-backend
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` and update the following critical variables:

```env
# Application
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key

# Database
DATABASE_URL=postgresql://devapply_user:devapply_password@localhost:5432/devapply

# Cloudinary
CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret

# Paystack
PAYSTACK_SECRET_KEY=your-secret-key
PAYSTACK_PUBLIC_KEY=your-public-key

# OpenAI
OPENAI_API_KEY=your-openai-key

# Email
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### 5. Database Setup

#### Using Docker Compose (Recommended)

```bash
docker-compose up -d postgres redis
```

#### Manual Setup

If not using Docker:

1. Install PostgreSQL and Redis
2. Create database:

```sql
CREATE DATABASE devapply;
CREATE USER devapply_user WITH PASSWORD 'devapply_password';
GRANT ALL PRIVILEGES ON DATABASE devapply TO devapply_user;
```

### 6. Run Database Migrations

```bash
# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

### 7. Run the Application

#### Development Mode

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Using Docker Compose (Full Stack)

```bash
docker-compose up
```

This will start:
- API server on http://localhost:8000
- PostgreSQL on port 5432
- Redis on port 6379
- Celery worker
- Celery beat scheduler
- Flower (Celery monitoring) on http://localhost:5555

## 📚 API Documentation

Once the application is running, visit:

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **OpenAPI JSON**: http://localhost:8000/api/openapi.json

## 🔑 API Endpoints

### Authentication

- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/refresh` - Refresh access token
- `POST /api/v1/auth/forgot-password` - Request password reset
- `POST /api/v1/auth/reset-password` - Reset password
- `GET /api/v1/auth/verify-email/{token}` - Verify email
- `POST /api/v1/auth/logout` - Logout

### User Profile

- `GET /api/v1/users/profile` - Get user profile
- `PUT /api/v1/users/profile` - Update profile
- `POST /api/v1/users/profile/photo` - Upload profile photo
- `DELETE /api/v1/users/profile/photo` - Delete profile photo
- `GET /api/v1/users/account` - Get account settings

### Resumes

- `GET /api/v1/resumes` - List all resumes
- `POST /api/v1/resumes/upload` - Upload resume
- `GET /api/v1/resumes/{id}` - Get resume details
- `PUT /api/v1/resumes/{id}` - Update resume
- `DELETE /api/v1/resumes/{id}` - Delete resume
- `POST /api/v1/resumes/{id}/set-default` - Set as default

### AI Configuration

- `GET /api/v1/ai-config` - Get AI configuration
- `POST /api/v1/ai-config` - Create/update configuration
- `PUT /api/v1/ai-config/{id}` - Update configuration
- `DELETE /api/v1/ai-config/{id}` - Delete configuration
- `GET /api/v1/ai-config/platforms` - Get available platforms

### Applications

- `GET /api/v1/applications` - List applications (with filters)
- `GET /api/v1/applications/stats` - Get statistics
- `GET /api/v1/applications/{id}` - Get application details
- `POST /api/v1/applications` - Create application
- `PUT /api/v1/applications/{id}` - Update application
- `DELETE /api/v1/applications/{id}` - Delete application

### Dashboard

- `GET /api/v1/dashboard/stats` - Get dashboard statistics
- `GET /api/v1/dashboard/recent-applications` - Get recent applications
- `GET /api/v1/dashboard/analytics` - Get detailed analytics

### Subscriptions

- `GET /api/v1/subscriptions/plans` - Get available plans
- `GET /api/v1/subscriptions/current` - Get current subscription
- `POST /api/v1/subscriptions/initialize` - Initialize payment
- `POST /api/v1/subscriptions/verify` - Verify payment
- `POST /api/v1/subscriptions/cancel` - Cancel subscription
- `GET /api/v1/subscriptions/billing-history` - Get billing history
- `POST /api/v1/subscriptions/webhook` - Paystack webhook

## 🧪 Testing

Run tests:

```bash
pytest
```

Run with coverage:

```bash
pytest --cov=app tests/
```

## 📁 Project Structure

```
devappy-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration settings
│   ├── database.py             # Database connection
│   │
│   ├── api/
│   │   ├── deps.py             # Dependencies
│   │   └── v1/
│   │       ├── router.py       # Main router
│   │       └── endpoints/      # API endpoints
│   │
│   ├── models/                 # SQLAlchemy models
│   ├── schemas/                # Pydantic schemas
│   ├── services/               # Business logic
│   ├── tasks/                  # Celery tasks
│   ├── scrapers/               # Job platform scrapers
│   ├── core/                   # Core utilities
│   └── utils/                  # Helper functions
│
├── alembic/                    # Database migrations
├── tests/                      # Test files
├── docker-compose.yml          # Docker composition
├── Dockerfile                  # Docker image
├── requirements.txt            # Python dependencies
├── alembic.ini                # Alembic configuration
└── README.md                  # This file
```

## 🔒 Security

- Passwords are hashed using bcrypt
- JWT tokens with short expiration times
- HTTPS only in production
- CORS configuration
- Rate limiting on sensitive endpoints
- Input validation and sanitization
- SQL injection prevention

## 📊 Database Schema

Main tables:

- **users**: User accounts and profiles
- **resumes**: User resumes
- **ai_configurations**: Job search preferences
- **applications**: Job applications
- **subscriptions**: User subscriptions
- **billing_history**: Payment records
- **payment_methods**: Saved payment methods
- **job_search_logs**: Search operation logs

## 🚦 Subscription Plans

### Free Plan ($0/month)
- 10 applications/month
- Basic job matching
- Email support

### Pro Plan ($29/month)
- 50 applications/month
- AI-powered matching
- Priority support
- Resume optimization

### Max Plan ($99/month)
- 100+ applications/month
- Premium AI features
- Dedicated support
- Custom integrations
- Personal job coach

## 🌐 Supported Job Platforms

- LinkedIn (Popular)
- Indeed (Popular)
- Glassdoor (Popular)
- Monster
- Naukri Gulf
- Dice
- CareerBuilder
- AngelList
- SimplyHired
- Remote.co
- We Work Remotely
- Stack Overflow Jobs
- GitHub Jobs
- FlexJobs
- ZipRecruiter

## 🔄 Background Jobs (Celery)

Background tasks include:

- Daily job search and application submission
- Email notifications
- Subscription renewals
- Application limit resets
- Resume processing
- Cover letter generation (AI)

## 📝 Environment Variables

See `.env.example` for all available configuration options.

Critical variables:

- `SECRET_KEY`: Application secret key
- `JWT_SECRET_KEY`: JWT signing key
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `CLOUDINARY_*`: Cloudinary credentials
- `PAYSTACK_*`: Paystack credentials
- `OPENAI_API_KEY`: OpenAI API key
- `SMTP_*`: Email configuration

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Check PostgreSQL is running
docker-compose ps postgres

# View PostgreSQL logs
docker-compose logs postgres
```

### Redis Connection Issues

```bash
# Check Redis is running
docker-compose ps redis

# Test Redis connection
redis-cli ping
```

### Migration Issues

```bash
# Reset migrations
alembic downgrade base
alembic upgrade head

# Or create fresh database
docker-compose down -v
docker-compose up -d postgres
alembic upgrade head
```

## 📈 Monitoring

- **Application Logs**: stdout/stderr
- **Celery Monitoring**: Flower at http://localhost:5555
- **Database**: PostgreSQL logs
- **Errors**: Sentry integration (optional)

## 🚀 Deployment

### Production Checklist

- [ ] Set `APP_ENV=production`
- [ ] Set `APP_DEBUG=False`
- [ ] Use strong `SECRET_KEY` and `JWT_SECRET_KEY`
- [ ] Configure production database
- [ ] Set up SSL/TLS certificates
- [ ] Configure production Redis
- [ ] Set up email service
- [ ] Configure Sentry for error tracking
- [ ] Set up automated backups
- [ ] Configure rate limiting
- [ ] Enable CORS for production domains

### Deployment Options

1. **Docker Compose** (recommended for simple deployments)
2. **Kubernetes** (for scalability)
3. **Cloud Platforms**: AWS, GCP, Azure, Digital Ocean

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests
5. Submit a pull request

## 📄 License

This project is proprietary and confidential.

## 📧 Support

For support, email support@devapply.com or create an issue in the repository.

## 🎯 Roadmap

- [x] Core authentication system
- [x] User profile management
- [x] Resume management
- [x] AI configuration
- [x] Application tracking
- [x] Dashboard and analytics
- [x] Subscription management
- [x] Paystack integration
- [ ] OAuth integration (Google, GitHub)
- [ ] Email service implementation
- [ ] Celery background jobs
- [ ] Job platform scrapers
- [ ] AI cover letter generation
- [ ] Resume optimization
- [ ] Mobile app API support
- [ ] Webhooks for integrations
- [ ] Advanced analytics
- [ ] Multi-language support

## 🏗️ Built With

- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [SQLAlchemy](https://www.sqlalchemy.org/) - ORM
- [Alembic](https://alembic.sqlalchemy.org/) - Database migrations
- [Celery](https://docs.celeryproject.org/) - Task queue
- [Redis](https://redis.io/) - Cache and message broker
- [PostgreSQL](https://www.postgresql.org/) - Database
- [Cloudinary](https://cloudinary.com/) - File storage
- [Paystack](https://paystack.com/) - Payment processing
- [OpenAI](https://openai.com/) - AI capabilities

---

**Made with ❤️ by DevApply Team**
