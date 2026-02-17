# Frontend - React

The frontend is a React 18 single-page application focused on accessibility and warmth.

## Structure

```
frontend/
├── public/
│   └── index.html           # HTML template with meta tags and fonts
├── src/
│   ├── App.js               # Root component with React Router setup
│   ├── index.js             # Entry point, renders App into DOM
│   ├── components/
│   │   ├── layout/          # Persistent layout components
│   │   │   ├── Header.jsx   # Navigation bar with auth-aware links
│   │   │   ├── Header.css
│   │   │   ├── Footer.jsx   # Footer with links and accessibility toggle
│   │   │   └── Footer.css
│   │   ├── common/          # Shared UI components (buttons, cards, modals)
│   │   ├── letters/         # Letter-specific components (card, editor)
│   │   ├── voice/           # Voice recording/playback components
│   │   ├── accessibility/   # Accessibility widgets (font size, contrast)
│   │   └── admin/           # Admin-only components
│   ├── context/
│   │   ├── AuthContext.jsx   # Authentication state (login, logout, user info)
│   │   └── AccessibilityContext.jsx  # Font size, contrast, motion preferences
│   ├── pages/
│   │   ├── Home.jsx          # Landing page with hero and feature showcase
│   │   ├── Login.jsx         # Login form with role selection
│   │   ├── Register.jsx      # Registration with role-specific fields
│   │   ├── Dashboard.jsx     # User dashboard (stats, recent letters)
│   │   ├── Inbox.jsx         # Letter inbox with filtering
│   │   ├── ComposeLetter.jsx # Letter writing with drawing upload support
│   │   ├── ViewLetter.jsx    # Read a letter with text-to-speech
│   │   ├── Campaigns.jsx     # Browse themed campaigns
│   │   ├── About.jsx         # About the project
│   │   ├── Donate.jsx        # Donation page
│   │   ├── Profile.jsx       # User profile management
│   │   └── admin/
│   │       ├── AdminDashboard.jsx  # Admin overview with stats
│   │       └── Moderation.jsx      # Content moderation queue
│   ├── services/
│   │   └── api.js            # Axios instance with base URL and auth interceptor
│   ├── hooks/                # Custom React hooks (planned)
│   ├── styles/
│   │   ├── globals.css       # CSS variables, reset, accessibility styles
│   │   └── themes/           # Theme variations (planned)
│   └── utils/                # Utility functions (planned)
└── package.json
```

## Running Locally

```bash
# Install dependencies
npm install

# Start dev server (default port 3000)
npm start

# Build for production
npm run build
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `REACT_APP_API_URL` | `http://localhost:8000/api` | Backend API base URL |
| `PORT` | `3000` | Dev server port |

## Key Design Decisions

- **Accessibility-first**: CSS variables for font sizes, colors; `AccessibilityContext` for user preferences
- **No UI framework**: Custom CSS for full control over accessibility and theming
- **Axios interceptor**: Automatically attaches JWT token to API requests
- **React Router v6**: Client-side routing with protected routes
- **Responsive design**: Mobile-first, works on tablets for elderly users
