# 🌉 BridgeGenerations

**Connecting Hearts Across Generations**

A social impact platform that connects elderly people in old-age homes with children in orphanages through letters, stories, and voice messages.

## 🎯 Mission

Enable emotional connection, storytelling, and mutual support between generations in a safe, ethical, and joyful way.

## ✨ Features

- **Letter Exchange**: Send and receive heartfelt letters, drawings, and stories
- **Voice Notes**: Record voice messages for a personal touch (especially for elderly users)
- **Themed Campaigns**: Participate in festival-based letter exchanges (e.g., "Letters of Love")
- **Organization Matching**: Pair old-age homes with orphanages for ongoing connections
- **Content Moderation**: All content reviewed before delivery for safety
- **Accessibility First**: Large fonts, high contrast, text-to-speech for elderly users
- **Role-Based Access**: Admin, volunteer, elderly participant, child participant

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | React 18, React Router |
| Backend | Python 3.11, FastAPI |
| Database | PostgreSQL |
| Auth | JWT (JSON Web Tokens) |
| Styling | CSS Variables (accessibility-focused) |

## 📁 Project Structure

```
bridge-generations/
├── backend/                 # Python/FastAPI backend
│   ├── app/
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── routers/        # API routes
│   │   ├── middleware/     # Auth middleware
│   │   ├── utils/          # Utilities
│   │   ├── config.py       # Configuration
│   │   ├── database.py     # Database connection
│   │   └── main.py         # FastAPI app
│   └── requirements.txt
│
├── frontend/               # React frontend
│   ├── public/
│   ├── src/
│   │   ├── components/     # Reusable components
│   │   ├── context/        # React Context (Auth, Accessibility)
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── styles/         # CSS styles
│   │   └── App.js
│   └── package.json
│
├── docker-compose.yml      # Docker configuration
├── .env.example            # Environment variables template
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- npm or yarn

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp ../.env.example .env
# Edit .env with your database credentials

# Run migrations (creates tables)
# Tables are auto-created on first run

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Set environment variables
echo "REACT_APP_API_URL=http://localhost:8000/api" > .env

# Start development server
npm start
```

### Using Docker

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🔌 API Documentation

When running locally, access the API docs at:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/login` | User login |
| GET | `/api/auth/me` | Get current user |
| GET | `/api/letters/inbox` | Get received letters |
| POST | `/api/letters/` | Create new letter |
| POST | `/api/letters/{id}/submit` | Submit for moderation |
| GET | `/api/moderation/queue` | Get pending content (admin) |

## ♿ Accessibility Features

- **Font Size Control**: Small, Medium, Large, Extra-Large options
- **High Contrast Mode**: WCAG AAA compliant colors
- **Reduced Motion**: Respects system preferences
- **Text-to-Speech**: Read letters aloud
- **Keyboard Navigation**: Full keyboard support
- **Screen Reader Support**: Semantic HTML, ARIA labels

## 🔒 Safety & Privacy

- **Content Moderation**: All letters reviewed before delivery
- **No Direct Contact**: No personal information shared between users
- **Guardian Consent**: Required for all child participants
- **Audit Logging**: Complete activity trail for accountability
- **Data Encryption**: All data encrypted at rest and in transit
- **GDPR/COPPA Compliant**: Child-safe data handling

## 🎨 Design Principles

1. **Warm & Welcoming**: Soft colors, friendly illustrations
2. **Elder-Friendly**: Large touch targets, clear typography
3. **Child-Safe**: Trauma-informed, moderated content
4. **NGO-First**: Built for non-profit organizations

## 📋 Environment Variables

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/bridge_generations

# JWT
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# App
DEBUG=true
ENVIRONMENT=development
CORS_ORIGINS=http://localhost:3000
```

## 🌐 Deployment

### Live Application

The app is deployed and publicly accessible at:

- **Production URL**: [https://bridge-generations.vercel.app](https://bridge-generations.vercel.app)
- **API Docs**: [https://bridge-generations.vercel.app/api/docs](https://bridge-generations.vercel.app/api/docs)

### Deploy Your Own

#### Vercel (Recommended)

```bash
# Install Vercel CLI
npm i -g vercel

# Login to Vercel
vercel login

# Deploy (from project root)
vercel --prod
```

The project includes a `vercel.json` that configures:
- React frontend served as static files
- FastAPI backend as a serverless Python function
- API routes proxied to `/api/*`

#### Docker

```bash
docker-compose up -d
```

#### Custom Domain

To add a custom `.com` domain after deploying to Vercel:

```bash
vercel domains add yourdomain.com
```

Then update your domain's DNS records as instructed by Vercel.

## 🤝 Contributing

We welcome contributions! Please read our contributing guidelines and code of conduct.

## 📄 License

MIT License - See LICENSE file for details.

## 💖 Support

This is a social impact project. If you'd like to support:
- **Donate**: Help fund NGO partnerships
- **Volunteer**: Help with moderation and tech
- **Partner**: Connect your organization

---

Built with ❤️ for connecting hearts across generations.
