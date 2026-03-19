# AgroX Waitlist System - Quick Start Guide

## 🚀 5-Minute Setup

### Step 1: Install Backend (Windows)
```cmd
cd backend
setup.bat
```

### Step 2: Configure Email
Edit `backend\.env`:
```
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

### Step 3: Start Server
Run in `backend` folder:
```cmd
python app.py
```
✅ Server running on `http://localhost:5000`

### Step 4: Add Scripts to HTML Files
Add this to the `<head>` of your HTML pages:
```html
<script src="js/launch-check.js"></script>
<script src="js/waitlist.js"></script>
```

### Step 5: Protect Pages (Optional)
Add this to pages that should only be accessible after launch:
```javascript
<script>
blockIfNotLaunched();
</script>
```

## 📋 How It Works

### Pre-Launch (Default)
- Users **cannot register** directly
- Users **can join the waitlist**
- Users get **immediate email confirmation**
- Existing waitlist members get **notified about new signups**

### Post-Launch (After Clicking "Launch")
- Users **can now register** directly
- Waitlist is still visible for reference
- Admin can send **launch announcements** to all users

## 🎯 Key Features

### Waitlist Registration
```html
<!-- Button to open modal -->
<button data-waitlist>Join Waitlist</button>

<!-- Manual trigger -->
<button onclick="openWaitlistModal()">Join Our Waitlist</button>
```

### Check Launch Status
```javascript
// Check if app is launched
const status = await checkLaunchStatus();
console.log(status.is_launched); // true or false
```

### Protect Pages
```javascript
// Block entire page if not launched
blockIfNotLaunched();

// Show warning banner
showWaitlistBannerIfNeeded();

// Require auth AND launch
requireAuthAndLaunch();
```

## 📊 Admin Panel

Open the admin panel at:
```
http://localhost:5000 (via server)
or
file:///[full-path-to]/Template/admin-launch-panel.html (direct)
```

**One-Click Launch:**
1. View waitlist stats
2. Click "🚀 LAUNCH APP NOW"
3. Choose whether to send announcement emails
4. Done! Users can now register

## 📧 Email Configuration

### Gmail (Recommended)
1. Go to [Google Account Security](https://myaccount.google.com/apppasswords)
2. Select Mail → Windows Computer
3. Copy 16-character password
4. Paste into `.env` as `MAIL_PASSWORD`

### Others
- **SendGrid:** Use API key as password
- **Mailgun:** Use domain credentials
- **Office 365:** Use app password

## 🔧 API Quick Reference

### Register to Waitlist
```javascript
fetch('http://localhost:5000/api/waitlist/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        email: 'user@example.com',
        first_name: 'John',
        user_type: 'farmer'
    })
})
```

### Check Waitlist Status
```javascript
fetch('http://localhost:5000/api/waitlist/check/user@example.com')
```

### Get Stats
```javascript
fetch('http://localhost:5000/api/waitlist/stats')
```

### Register User (After Launch)
```javascript
fetch('http://localhost:5000/api/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        email: 'user@example.com',
        password: 'SecurePass123!',
        first_name: 'John',
        last_name: 'Doe',
        user_type: 'farmer'
    })
})
```

## ✅ Checklist

- [ ] Run `setup.bat` or `setup.sh`
- [ ] Update `.env` with email credentials
- [ ] Start Flask server with `python app.py`
- [ ] Add `launch-check.js` to HTML files
- [ ] Test waitlist registration
- [ ] Access admin panel
- [ ] Launch when ready

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| "Cannot connect to server" | Is Flask running? Check `python app.py` in terminal |
| Emails not sending | Check `.env` - Gmail needs App Password |
| Registration blocked | Expected! Use Admin Panel to launch |
| Database errors | Delete `agrox.db` and restart Flask |

## 📱 Mobile Friendly

All forms are mobile responsive. Test on mobile before launch!

## 🎓 Learning Path

1. **Understand the flow:** See "How It Works" above
2. **Set up email:** Follow email configuration
3. **Test locally:** Join waitlist, receive email
4. **View admin panel:** See real-time stats
5. **Launch app:** Click one button in admin panel
6. **Users can register:** System now accepts new registrations

## 🔒 Security

Before going to production:
1. Generate strong `SECRET_KEY` and `JWT_SECRET_KEY`
2. Use PostgreSQL instead of SQLite
3. Add authentication to admin endpoints
4. Enable HTTPS
5. Hide `.env` file

## 📞 Support

Read `BACKEND_README.md` for detailed API documentation and advanced configuration.

---

**Need help?** Check the error message in the Flask terminal - it usually tells you what's wrong!
