# AgroX Backend - Waitlist & Launch System

Complete backend implementation for AgroX with waitlist management, user registration, and email notifications.

## Features

✅ **Waitlist Management**
- Track user signups with position numbers
- Automatic email confirmations
- Notify existing waitlist members when new users join
- admin panel to view and manage waitlist

✅ **Launch Control**
- Toggle between pre-launch and launch mode
- Block registration until launch
- Send launch announcements to all waitlisted users
- Track user types (Farmers, Buyers, Sellers, Logistics)

✅ **User Authentication**
- Secure password hashing
- JWT token-based authentication
- Email validation
- Password strength requirements

✅ **Email Notifications**
- Welcome emails to waitlist members
- Notifications to existing users about new signups
- Launch announcement emails
- Configurable SMTP settings

## Installation

### Prerequisites
- Python 3.8+
- Flask 2.3.2+
- SQLite (or PostgreSQL for production)

### Quick Setup (Windows)

1. **Open Command Prompt** in the `backend` folder

2. **Run setup script:**
   ```cmd
   setup.bat
   ```

3. **Configure email** (update `.env` file):
   ```
   MAIL_USERNAME=your-email@gmail.com
   MAIL_PASSWORD=your-app-password
   ```

### Quick Setup (Mac/Linux)

1. **Open Terminal** in the `backend` folder

2. **Run setup script:**
   ```bash
   bash setup.sh
   ```

3. **Configure email** (update `.env` file):
   ```bash
   nano .env
   ```

### Manual Setup

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the server
python app.py
```

The server will run on `http://localhost:5000`

## Configuration

### Email Setup (Gmail Example)

1. **Enable 2-Factor Authentication** on your Google Account
2. **Generate App Password:**
   - Go to [Google Account Security](https://myaccount.google.com/apppasswords)
   - Select "Mail" and "Windows Computer"
   - Copy the 16-character password
3. **Update `.env` file:**
   ```
   MAIL_USERNAME=your-email@gmail.com
   MAIL_PASSWORD=your-16-char-app-password
   ```

### Other Email Providers

**SendGrid:**
```
MAIL_SERVER=smtp.sendgrid.net
MAIL_PORT=587
MAIL_USERNAME=apikey
MAIL_PASSWORD=your-sendgrid-api-key
```

**Mailgun:**
```
MAIL_SERVER=smtp.mailgun.org
MAIL_PORT=587
MAIL_USERNAME=postmaster@your-domain.com
MAIL_PASSWORD=your-mailgun-password
```

## API Endpoints

### Waitlist Management

#### Register to Waitlist
```http
POST /api/waitlist/register
Content-Type: application/json

{
    "email": "farmer@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "phone": "+1234567890",
    "user_type": "farmer",
    "location": "Kenya",
    "business_name": "John's Farm",
    "farm_size": "50 acres",
    "newsletter": true
}
```

**Response (201):**
```json
{
    "message": "Successfully added to waitlist",
    "position": 42,
    "status": "pending",
    "email": "farmer@example.com"
}
```

#### Check Waitlist Status
```http
GET /api/waitlist/check/farmer@example.com
```

**Response (200):**
```json
{
    "in_waitlist": true,
    "position": 42,
    "status": "pending",
    "total_ahead": 41,
    "total_in_waitlist": 523,
    "created_at": "2026-03-12T10:30:00"
}
```

#### Get Waitlist Statistics
```http
GET /api/waitlist/stats
```

**Response (200):**
```json
{
    "total_waitlist": 523,
    "pending": 450,
    "approved": 50,
    "registered": 23,
    "user_type_breakdown": {
        "farmer": 245,
        "buyer": 180,
        "seller": 75,
        "logistics": 23
    }
}
```

### User Registration & Authentication

#### Register User (After Launch)
```http
POST /api/auth/register
Content-Type: application/json

{
    "email": "farmer@example.com",
    "password": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe",
    "user_type": "farmer",
    "phone": "+1234567890",
    "location": "Kenya",
    "newsletter": true
}
```

**Response (201):**
```json
{
    "message": "Registration successful",
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
        "id": 1,
        "email": "farmer@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "user_type": "farmer"
    },
    "waitlist_position": 42
}
```

#### User Login
```http
POST /api/auth/login
Content-Type: application/json

{
    "email": "farmer@example.com",
    "password": "SecurePass123!"
}
```

**Response (200):**
```json
{
    "message": "Login successful",
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
        "id": 1,
        "email": "farmer@example.com",
        "first_name": "John",
        "last_name": "Doe"
    }
}
```

#### Get Current User
```http
GET /api/auth/me
Authorization: Bearer <token>
```

### Admin Endpoints

#### Get Launch Settings
```http
GET /api/admin/launch-settings
```

**Response:**
```json
{
    "is_launched": false,
    "allow_registration": true,
    "launch_date": null
}
```

#### Update Launch Settings
```http
PUT /api/admin/launch-settings
Content-Type: application/json

{
    "is_launched": true,
    "allow_registration": true,
    "send_announcement": true,
    "launch_date": "2026-03-15T00:00:00"
}
```

#### Get All Waitlist (Admin)
```http
GET /api/admin/waitlist?page=1&per_page=50
```

#### Approve Waitlist User
```http
PUT /api/admin/waitlist/<id>/approve
```

#### Send Launch Announcement
```http
POST /api/admin/send-launch-announcement
```

## Frontend Integration

### 1. Include Launch Check Script
Add to your HTML pages:
```html
<script src="/js/launch-check.js"></script>
```

### 2. Protect Pages (Until Launch)
On pages that should only be accessible after launch:
```javascript
// Block access entirely
blockIfNotLaunched();

// Or require auth + launch
requireAuthAndLaunch();

// Or show banner warning
showWaitlistBannerIfNeeded();
```

### 3. Waitlist Registration
```javascript
// Opens waitlist modal
openWaitlistModal();

// Check user's waitlist status
checkWaitlist('email@example.com');

// Submit to waitlist (called automatically by form)
submitWaitlist(event);
```

### 4. Update Register Form
The register.js is already updated to:
- Check if app is launched before showing registration
- Redirect to waitlist if not launched
- Properly integrate with the backend API

### 5. Example HTML Integration
```html
<!-- Button to open waitlist modal -->
<button data-waitlist class="btn btn-primary">Join Waitlist</button>

<!-- Or direct link -->
<a href="#" onclick="openWaitlistModal(); return false;">Join Our Waitlist</a>

<!-- Show admin panel -->
<a href="admin-launch-panel.html" target="_blank">Admin Launch Control</a>
```

## Admin Panel

Access the **Admin Launch Control Panel** at:
```
file:///path/to/Template/admin-launch-panel.html
```

Or through any server:
```
http://localhost:8000/Template/admin-launch-panel.html
```

**Features:**
- View real-time waitlist statistics
- Current launch status
- Launch the app with one click
- Send launch announcements to all users
- View all waitlist entries
- Reset to pre-launch mode if needed

## Database Schema

### Waitlist Table
```sql
CREATE TABLE waitlist (
    id INTEGER PRIMARY KEY,
    email VARCHAR(120) UNIQUE NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(20),
    user_type VARCHAR(50) NOT NULL,
    position INTEGER NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    newsletter BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    user_type VARCHAR(50) NOT NULL,
    phone VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Launch Settings Table
```sql
CREATE TABLE launch_settings (
    id INTEGER PRIMARY KEY,
    is_launched BOOLEAN DEFAULT FALSE,
    allow_registration BOOLEAN DEFAULT TRUE,
    launch_date TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Security Notes

⚠️ **Before Production:**

1. **Change Secret Keys:**
   ```
   SECRET_KEY=generate-a-strong-random-key
   JWT_SECRET_KEY=generate-another-strong-random-key
   ```

2. **Use PostgreSQL** instead of SQLite

3. **Add Authentication** to admin endpoints

4. **Enable HTTPS** in production

5. **Use Environment Variables** for sensitive data

6. **Add Rate Limiting** to prevent abuse

7. **Validate all user input** (already done)

## Troubleshooting

### "Cannot connect to server"
- Ensure Flask is running: `python app.py`
- Check if running on correct port (5000)
- Check CORS settings

### Emails not sending
- Verify email credentials in `.env`
- Check Mail logs in console
- Use Gmail App Password (not your regular password)
- Allow "Less Secure App Access" if using Gmail

### Database locked
- Ensure only one Flask instance is running
- Delete `agrox.db` and restart if corrupted

### Registration blocked (pre-launch)
- This is intentional! Users must join waitlist first
- Use Admin Panel to launch the app

## API Response Codes

| Code | Meaning |
|------|---------|
| 201 | Created (successful registration) |
| 200 | OK (success) |
| 400 | Bad Request (invalid data) |
| 401 | Unauthorized (login failed) |
| 403 | Forbidden (not allowed/not launched) |
| 404 | Not Found |
| 409 | Conflict (email already exists) |
| 500 | Server Error |

## Support

For issues or questions:
1. Check the console/terminal for error messages
2. Review `.env` configuration
3. Ensure all dependencies are installed
4. Verify email settings are correct

## Notes

- **Waitlist positions** are assigned sequentially
- **Email notifications** send automatically on signup
- **Launch button** sends emails to all newsletter subscribers
- **Password requirements**: Min 8 chars, 1 uppercase, 1 number
- **JWT tokens** expire after 24 hours

---

**Version:** 1.0.0  
**Last Updated:** March 2026
