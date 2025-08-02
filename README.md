# CivicTrack - Local Community Issue Reporting Platform

A Flask-based web application that empowers citizens to report and track local civic issues within their neighborhood.

## Features

### ✅ Core Requirements Implemented

1. **Location-Based Visibility**
   - Issues visible only within 3-5 km radius
   - GPS-based location detection
   - Manual location input support

2. **Quick Issue Reporting**
   - Title, description, and photo upload (up to 35 images)
   - Anonymous or verified reporting
   - 6 predefined categories

3. **Issue Categories**
   - 🛣️ Roads (potholes, obstructions)
   - 💡 Lighting (broken or flickering lights)
   - 💧 Water Supply (leaks, low pressure)
   - 🧹 Cleanliness (overflowing bins, garbage)
   - 🚨 Public Safety (open manholes, exposed wiring)
   - 🌳 Obstructions (fallen trees, debris)

4. **Status Tracking**
   - Status change logs with timestamps
   - Real-time status updates
   - Progress tracking (Reported → In Progress → Resolved)

5. **Interactive Map**
   - Google Maps integration
   - Filter by status, category, and distance
   - Visual issue markers

6. **Moderation System**
   - Flag inappropriate reports
   - Auto-hide after multiple flags
   - Admin review system

7. **Admin Panel**
   - Issue management dashboard
   - Analytics and statistics
   - Status update capabilities

## Tech Stack

- **Backend**: Python Flask
- **Database**: SQLite (with SQLAlchemy ORM)
- **Frontend**: HTML, CSS, JavaScript
- **Maps**: Google Maps API
- **Authentication**: Flask-Login
- **File Upload**: Local storage with Pillow

## Project Structure

```
CivicTrack/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/            # HTML templates
│   ├── index.html        # Homepage
│   ├── report.html       # Issue reporting form
│   ├── map.html          # Interactive map
│   ├── login.html        # User login
│   ├── register.html     # User registration
│   ├── admin.html        # Admin panel
│   ├── profile.html      # User profile
│   └── issue_detail.html # Issue details
├── static/               # Static files
│   ├── style.css         # Main stylesheet
│   ├── script.js         # JavaScript functionality
│   └── uploads/          # Photo uploads
└── README.md            # This file
```

## Installation & Setup

### Prerequisites
- Python 3.7+
- Google Maps API key

### Quick Start

1. **Clone and Install**
   ```bash
   git clone <repository-url>
   cd CivicTrack
   pip install -r requirements.txt
   ```

2. **Set up Google Maps API**
   - Get API key from [Google Cloud Console](https://console.cloud.google.com/)
   - Replace `YOUR_GOOGLE_MAPS_API_KEY` in `templates/map.html`

3. **Run the Application**
   ```bash
   python app.py
   ```

4. **Access the Application**
   - Open browser: `http://localhost:5000`
   - Admin login: username=`admin`, password=`admin123`

## Database Schema

### Core Tables
- **Users**: User accounts and authentication
- **Issues**: Main issue records with location data
- **IssuePhotos**: Multiple photos per issue
- **IssueFlags**: Moderation flags
- **StatusLogs**: Status change history

### Key Features
- Location-based filtering using Haversine formula
- File upload with validation
- User authentication and authorization
- Admin role management

## API Endpoints

- `GET /` - Homepage
- `GET /report` - Issue reporting form
- `POST /report` - Submit new issue
- `GET /map` - Interactive map view
- `GET /api/issues` - Issues API with filters
- `GET /issue/<id>` - Issue details
- `POST /flag/<id>` - Flag an issue
- `GET /admin` - Admin panel
- `POST /admin/issue/<id>/status` - Update issue status

## Security Features

- Input validation and sanitization
- File upload restrictions
- SQL injection prevention
- XSS protection
- CSRF protection
- Password hashing

## Student-Like Implementation

This project demonstrates:
- **Clean, readable code** with proper comments
- **Modular structure** with separation of concerns
- **Standard Flask patterns** and best practices
- **Simple but functional** implementation
- **Real-world problem solving** approach
- **Practical database design** with relationships
- **Responsive UI** with modern CSS
- **Error handling** and user feedback

## Future Enhancements

- Email notifications
- Mobile app version
- Advanced analytics
- Integration with municipal systems
- Real-time chat support
- Social media sharing

## Contributing

This is a student project for Odoo hackathon. Feel free to suggest improvements!

## License

MIT License - Feel free to use and modify. 