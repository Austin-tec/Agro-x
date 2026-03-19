"""
Flask backend for AgroX application
Main application with waitlist and user management
"""
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from email_validator import validate_email, EmailNotValidError
from datetime import datetime
import logging

from config import config
from models import db, Waitlist, User, LaunchSettings
from email_service import email_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    email_service.init_app(app)
    jwt = JWTManager(app)
    CORS(app, origins=getattr(app.config, 'CORS_ORIGINS', ['http://localhost:3000', 'http://localhost:5000', 'file://']))
    
    # Create tables
    with app.app_context():
        db.create_all()
        # Initialize launch settings if not exists
        if LaunchSettings.query.first() is None:
            # Default to pre-launch: no registrations until explicitly enabled
            launch_settings = LaunchSettings(
                is_launched=False,
                allow_registration=False
            )
            db.session.add(launch_settings)
            db.session.commit()
    
    # ==================== WAITLIST ROUTES ====================
    
    @app.route('/api/waitlist/register', methods=['POST'])
    def register_waitlist():
        """Register a user to the waitlist"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({'error': 'No data provided'}), 400
            
            email = data.get('email', '').strip().lower()
            
            # Validate email
            if not email:
                return jsonify({'error': 'Email is required'}), 400
            
            try:
                validate_email(email)
            except EmailNotValidError as e:
                return jsonify({'error': f'Invalid email: {str(e)}'}), 400
            
            # Check if already in waitlist or registered
            existing_waitlist = Waitlist.query.filter_by(email=email).first()
            if existing_waitlist:
                return jsonify({
                    'error': 'Email already in waitlist',
                    'position': existing_waitlist.position,
                    'status': existing_waitlist.status
                }), 409
            
            existing_user = User.query.filter_by(email=email).first()
            if existing_user:
                return jsonify({'error': 'Email already registered'}), 409
            
            # Get next position in waitlist
            last_waitlist = Waitlist.query.order_by(Waitlist.position.desc()).first()
            next_position = (last_waitlist.position + 1) if last_waitlist else 1
            
            # Create waitlist entry
            waitlist_entry = Waitlist(
                email=email,
                first_name=data.get('first_name', data.get('name', '')).split()[0] if data.get('first_name') or data.get('name') else '',
                last_name=data.get('last_name', ' '.join(data.get('name', '').split()[1:]) if data.get('name') else ''),
                phone=data.get('phone', ''),
                user_type=data.get('user_type', 'buyer'),
                location=data.get('location', ''),
                business_name=data.get('business_name', ''),
                farm_size=data.get('farm_size', ''),
                newsletter=data.get('newsletter', True),
                position=next_position,
                status='pending'
            )
            
            db.session.add(waitlist_entry)
            db.session.commit()
            
            # Send confirmation email
            email_service.send_waitlist_confirmation(
                email,
                waitlist_entry.first_name or 'Friend',
                next_position
            )
            
            # Notify existing waitlist members (optional - only if newsletter enabled)
            existing_waitlist_users = Waitlist.query.filter(
                Waitlist.id != waitlist_entry.id,
                Waitlist.newsletter == True
            ).all()
            
            if existing_waitlist_users:
                email_service.send_new_user_notification(
                    [u.to_dict() for u in existing_waitlist_users],
                    waitlist_entry.first_name or email,
                    email
                )
            
            return jsonify({
                'message': 'Successfully added to waitlist',
                'position': next_position,
                'status': 'pending',
                'email': email
            }), 201
            
        except Exception as e:
            logger.error(f"Error in register_waitlist: {str(e)}")
            return jsonify({'error': 'Server error: ' + str(e)}), 500
    
    
    @app.route('/api/waitlist/check/<email>', methods=['GET'])
    def check_waitlist_status(email):
        """Check if email is in waitlist and get position"""
        try:
            email = email.strip().lower()
            
            waitlist_entry = Waitlist.query.filter_by(email=email).first()
            
            if not waitlist_entry:
                return jsonify({'in_waitlist': False}), 404
            
            return jsonify({
                'in_waitlist': True,
                'position': waitlist_entry.position,
                'status': waitlist_entry.status,
                'total_ahead': Waitlist.query.filter(Waitlist.position < waitlist_entry.position).count(),
                'total_in_waitlist': Waitlist.query.count(),
                'created_at': waitlist_entry.created_at.isoformat()
            }), 200
            
        except Exception as e:
            logger.error(f"Error checking waitlist: {str(e)}")
            return jsonify({'error': 'Server error'}), 500
    
    
    @app.route('/api/waitlist/stats', methods=['GET'])
    def get_waitlist_stats():
        """Get overall waitlist statistics"""
        try:
            total_waitlist = Waitlist.query.count()
            pending = Waitlist.query.filter_by(status='pending').count()
            approved = Waitlist.query.filter_by(status='approved').count()
            registered = Waitlist.query.filter_by(status='registered').count()
            
            user_type_breakdown = db.session.query(
                Waitlist.user_type,
                db.func.count(Waitlist.id)
            ).group_by(Waitlist.user_type).all()
            
            return jsonify({
                'total_waitlist': total_waitlist,
                'pending': pending,
                'approved': approved,
                'registered': registered,
                'user_type_breakdown': {
                    user_type: count for user_type, count in user_type_breakdown
                }
            }), 200
            
        except Exception as e:
            logger.error(f"Error getting waitlist stats: {str(e)}")
            return jsonify({'error': 'Server error'}), 500
    
    
    # ==================== AUTHENTICATION ROUTES ====================
    
    @app.route('/api/auth/register', methods=['POST'])
    def register_user():
        """Register a user (only allowed after launch)"""
        try:
            # Check if application has been launched before allowing registration
            launch_settings = LaunchSettings.query.first()
            if launch_settings and not launch_settings.is_launched:
                return jsonify({
                    'error': 'Registration is not yet available. Please join our waitlist to get early access!'
                }), 403
            
            data = request.get_json()
            
            if not data:
                return jsonify({'error': 'No data provided'}), 400
            
            # Validate required fields
            email = data.get('email', '').strip().lower()
            password = data.get('password', '')
            first_name = data.get('first_name', '').strip()
            last_name = data.get('last_name', '').strip()
            user_type = data.get('user_type', 'buyer')
            
            if not all([email, password, first_name, last_name]):
                return jsonify({'error': 'Missing required fields'}), 400
            
            # Validate email
            try:
                validate_email(email)
            except EmailNotValidError as e:
                return jsonify({'error': f'Invalid email: {str(e)}'}), 400
            
            # Check if email already exists
            if User.query.filter_by(email=email).first():
                return jsonify({'error': 'Email already registered'}), 409
            
            # Check password strength
            if len(password) < 8:
                return jsonify({'error': 'Password must be at least 8 characters'}), 400
            
            if not any(c.isupper() for c in password):
                return jsonify({'error': 'Password must contain at least one uppercase letter'}), 400
            
            if not any(c.isdigit() for c in password):
                return jsonify({'error': 'Password must contain at least one digit'}), 400
            
            # Create new user
            user = User(
                email=email,
                first_name=first_name,
                last_name=last_name,
                phone=data.get('phone', ''),
                user_type=user_type,
                location=data.get('location', ''),
                business_name=data.get('business_name', ''),
                farm_size=data.get('farm_size', ''),
                newsletter=data.get('newsletter', True)
            )
            user.set_password(password)
            
            db.session.add(user)
            
            # Update waitlist status if they were on it
            waitlist_entry = Waitlist.query.filter_by(email=email).first()
            if waitlist_entry:
                waitlist_entry.status = 'registered'
            
            db.session.commit()
            
            # Create JWT token
            access_token = create_access_token(identity=user.id)
            
            return jsonify({
                'message': 'Registration successful',
                'token': access_token,
                'user': user.to_dict(),
                'waitlist_position': waitlist_entry.position if waitlist_entry else None
            }), 201
            
        except Exception as e:
            logger.error(f"Error in register_user: {str(e)}")
            db.session.rollback()
            return jsonify({'error': 'Server error: ' + str(e)}), 500
    
    
    @app.route('/api/auth/login', methods=['POST'])
    def login():
        """Login user"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({'error': 'No data provided'}), 400
            
            email = data.get('email', '').strip().lower()
            password = data.get('password', '')
            
            if not email or not password:
                return jsonify({'error': 'Email and password are required'}), 400
            
            # Find user
            user = User.query.filter_by(email=email).first()
            
            if not user or not user.check_password(password):
                return jsonify({'error': 'Invalid email or password'}), 401
            
            if not user.is_active:
                return jsonify({'error': 'Account is inactive'}), 403
            
            # Create JWT token
            access_token = create_access_token(identity=user.id)
            
            return jsonify({
                'message': 'Login successful',
                'token': access_token,
                'user': user.to_dict()
            }), 200
            
        except Exception as e:
            logger.error(f"Error in login: {str(e)}")
            return jsonify({'error': 'Server error'}), 500
    
    
    @app.route('/api/auth/me', methods=['GET'])
    @jwt_required()
    def get_current_user():
        """Get current logged-in user"""
        try:
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            return jsonify(user.to_dict()), 200
            
        except Exception as e:
            logger.error(f"Error getting current user: {str(e)}")
            return jsonify({'error': 'Server error'}), 500
    
    
    # ==================== ADMIN ROUTES ====================
    
    @app.route('/api/admin/launch-settings', methods=['GET'])
    def get_launch_settings():
        """Get current launch settings"""
        try:
            settings = LaunchSettings.query.first()
            if not settings:
                return jsonify({'error': 'Settings not found'}), 404
            
            return jsonify(settings.to_dict()), 200
            
        except Exception as e:
            logger.error(f"Error getting launch settings: {str(e)}")
            return jsonify({'error': 'Server error'}), 500
    
    
    @app.route('/api/admin/launch-settings', methods=['PUT'])
    def update_launch_settings():
        """Update launch settings (set is_launched to True and allow registrations)"""
        try:
            # In production, add authentication check here
            data = request.get_json()
            
            if not data:
                return jsonify({'error': 'No data provided'}), 400
            
            settings = LaunchSettings.query.first()
            if not settings:
                return jsonify({'error': 'Settings not found'}), 404
            
            # Update settings
            if 'is_launched' in data:
                settings.is_launched = data['is_launched']
            
            if 'allow_registration' in data:
                settings.allow_registration = data['allow_registration']
            
            if 'launch_date' in data:
                settings.launch_date = datetime.fromisoformat(data['launch_date'])
            
            db.session.commit()
            
            # If launching, send announcement emails
            if settings.is_launched and data.get('send_announcement', False):
                waitlist_emails = [w.email for w in Waitlist.query.all()]
                email_service.send_launch_announcement(waitlist_emails)
            
            return jsonify({
                'message': 'Launch settings updated',
                'settings': settings.to_dict()
            }), 200
            
        except Exception as e:
            logger.error(f"Error updating launch settings: {str(e)}")
            db.session.rollback()
            return jsonify({'error': 'Server error'}), 500
    
    
    @app.route('/api/admin/waitlist', methods=['GET'])
    def get_all_waitlist():
        """Get all waitlist entries (admin only)"""
        try:
            # In production, add authentication and authorization check here
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 50, type=int)
            
            waitlist = Waitlist.query.order_by(Waitlist.position).paginate(
                page=page,
                per_page=per_page
            )
            
            return jsonify({
                'total': waitlist.total,
                'pages': waitlist.pages,
                'current_page': page,
                'data': [entry.to_dict() for entry in waitlist.items]
            }), 200
            
        except Exception as e:
            logger.error(f"Error getting all waitlist: {str(e)}")
            return jsonify({'error': 'Server error'}), 500
    
    
    @app.route('/api/admin/waitlist/<int:waitlist_id>/approve', methods=['PUT'])
    def approve_waitlist_user(waitlist_id):
        """Approve a waitlist user for early access"""
        try:
            # In production, add authentication check here
            waitlist_entry = Waitlist.query.get(waitlist_id)
            
            if not waitlist_entry:
                return jsonify({'error': 'Waitlist entry not found'}), 404
            
            waitlist_entry.status = 'approved'
            db.session.commit()
            
            # Optionally send approval email
            return jsonify({
                'message': 'User approved for early access',
                'waitlist_entry': waitlist_entry.to_dict()
            }), 200
            
        except Exception as e:
            logger.error(f"Error approving waitlist user: {str(e)}")
            db.session.rollback()
            return jsonify({'error': 'Server error'}), 500
    
    
    @app.route('/api/admin/send-launch-announcement', methods=['POST'])
    def send_launch_announcement_route():
        """Send launch announcement to all waitlist users"""
        try:
            # In production, add authentication check here
            waitlist_users = Waitlist.query.filter_by(newsletter=True).all()
            emails = [user.email for user in waitlist_users]
            
            sent_count = email_service.send_launch_announcement(emails)
            
            return jsonify({
                'message': f'Launch announcement sent to {sent_count} users',
                'sent_count': sent_count
            }), 200
            
        except Exception as e:
            logger.error(f"Error sending launch announcement: {str(e)}")
            return jsonify({'error': 'Server error'}), 500
    
    
    # ==================== HEALTH CHECK ====================
    
    @app.route('/', methods=['GET'])
    def root():
        """Root endpoint (for browsing)"""
        return jsonify({
            'message': 'AgroX backend is running. Use front-end files from the `agrox/Template` folder or call /api/* endpoints.',
            'frontend': 'http://localhost:8000',
            'health': '/api/health'
        }), 200

    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'ok',
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    
    
    # ==================== ERROR HANDLERS ====================
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'error': 'Bad request'}), 400
    
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404
    
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal error: {str(error)}")
        return jsonify({'error': 'Internal server error'}), 500
    
    
    return app


if __name__ == '__main__':
    app = create_app('development')
    app.run(debug=True, host='127.0.0.1', port=5000)