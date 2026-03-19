"""
Database models for AgroX application
"""
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class Waitlist(db.Model):
    """Waitlist model for tracking user registrations"""
    __tablename__ = 'waitlist'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    first_name = db.Column(db.String(100), nullable=True)
    last_name = db.Column(db.String(100), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    user_type = db.Column(db.String(50), nullable=False)  # farmer, buyer, seller, logistics
    location = db.Column(db.String(255), nullable=True)
    business_name = db.Column(db.String(255), nullable=True)
    farm_size = db.Column(db.String(100), nullable=True)
    newsletter = db.Column(db.Boolean, default=True)
    position = db.Column(db.Integer, nullable=False)  # Position in waitlist
    status = db.Column(db.String(50), default='pending')  # pending, approved, registered
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'position': self.position,
            'status': self.status,
            'user_type': self.user_type,
            'newsletter': self.newsletter,
            'location': self.location,
            'business_name': self.business_name,
            'created_at': self.created_at.isoformat()
        }


class User(db.Model):
    """User model for registered users"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    user_type = db.Column(db.String(50), nullable=False)  # farmer, buyer, seller, logistics
    location = db.Column(db.String(255), nullable=True)
    business_name = db.Column(db.String(255), nullable=True)
    farm_size = db.Column(db.String(100), nullable=True)
    newsletter = db.Column(db.Boolean, default=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'user_type': self.user_type,
            'phone': self.phone,
            'location': self.location,
            'business_name': self.business_name,
            'newsletter': self.newsletter,
            'created_at': self.created_at.isoformat()
        }


class LaunchSettings(db.Model):
    """Global settings for application launch"""
    __tablename__ = 'launch_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    is_launched = db.Column(db.Boolean, default=False)
    launch_date = db.Column(db.DateTime, nullable=True)
    allow_registration = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'is_launched': self.is_launched,
            'allow_registration': self.allow_registration,
            'launch_date': self.launch_date.isoformat() if self.launch_date else None
        }
