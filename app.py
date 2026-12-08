import os
from flask import Flask, redirect, url_for, render_template
from flask_login import LoginManager, current_user

from flask_wtf.csrf import CSRFProtect

from config import Config
from models.database import (
    db, User, CandidateProfile, RecruiterProfile,
    InterviewSession, InterviewApplication, PracticeSession
)

# Initialize extensions
csrf = CSRFProtect()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'warning'

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Ensure upload and database paths exist
    os.makedirs(os.path.join(app.config['BASE_DIR'], 'database'), exist_ok=True)
    os.makedirs(app.config['RESUME_FOLDER'], exist_ok=True)
    os.makedirs(app.config['PHOTO_FOLDER'], exist_ok=True)
    os.makedirs(app.config['REPORT_FOLDER'], exist_ok=True)
    os.makedirs(app.config['BACKUP_FOLDER'], exist_ok=True)
    
    # Bind extensions
    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    
    
    
    
    
    # Import Blueprints
    from routes.auth import auth_bp
    from routes.candidate import candidate_bp
    from routes.recruiter import recruiter_bp
    from routes.admin import admin_bp
    from routes.interview import interview_bp
    from routes.api import api_bp
    
    # Register Blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(candidate_bp, url_prefix='/candidate')
    app.register_blueprint(recruiter_bp, url_prefix='/recruiter')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(interview_bp, url_prefix='/interview')
    app.register_blueprint(api_bp, url_prefix='/api')
    csrf.exempt(api_bp)
    from routes.interview import leave
    csrf.exempt(leave)
    
    @app.before_request
    def handle_interview_abandonment_on_navigation():
        if current_user.is_authenticated and getattr(current_user, 'role', None) == 'candidate':
            from flask import session, request
            active_id = session.get('active_interview_id')
            if active_id:
                endpoint = request.endpoint or ''
                allowed = {
                    'interview.active', 'interview.complete', 'interview.leave',
                    'static', 'uploaded_file'
                }
                if endpoint not in allowed:
                    session.pop('active_interview_id', None)
                    session.pop('interview_id', None)
                    session.pop('question_index', None)
                    session.pop('previous_questions', None)
                    session.pop('current_question_text', None)
                    try:
                        interv = db.session.get(InterviewSession, active_id)
                        if interv and interv.candidate_id == current_user.id and interv.status not in ('completed', 'terminated'):
                            interv.status = 'terminated'
                            app_rec = InterviewApplication.query.filter_by(interview_id=interv.id, candidate_id=current_user.id).first()
                            if app_rec and app_rec.status not in ('completed', 'selected', 'rejected'):
                                app_rec.status = 'terminated'
                            db.session.commit()
                    except Exception:
                        db.session.rollback()

    # User Loader for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))
    
    # Root redirect / Landing Page
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            if current_user.role == 'candidate':
                return redirect(url_for('candidate.dashboard'))
            elif current_user.role == 'recruiter':
                return redirect(url_for('recruiter.dashboard'))
            elif current_user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
        return render_template('landing.html')
    
    # Top-Level Password Reset Convenience Routes
    @app.route('/reset-password/<token>', methods=['GET', 'POST'])
    def reset_password_token(token):
        from routes.auth import reset_password_token as auth_reset_view
        return auth_reset_view(token)

    @app.route('/forgot-password', methods=['GET', 'POST'])
    def forgot_password():
        return redirect(url_for('auth.forgot_password'))

    # Serve uploaded files (photos, resumes, reports)
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        from flask import send_from_directory
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
        
    # Temporary Gemini API Diagnostic Test Route
    @app.route('/test/gemini')
    def test_gemini_route():
        from flask import request, Response
        import requests
        import re
        from utils.ai_service import sanitize_error
        
        # 1. Check API Key configuration
        key = Config.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        target_model = request.args.get('model') or getattr(Config, 'GEMINI_MODEL', None) or os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
        
        is_configured = bool(key and len(key.strip()) > 10 and 'your_' not in key.lower())
        
        if not is_configured:
            output = (
                "========================================\n"
                "HireTech Gemini API Test\n"
                "========================================\n\n"
                "API Key: MISSING\n"
                f"Model: {target_model}\n"
                "API Request: FAILED\n"
                "Overall Status: GEMINI API NOT WORKING\n\n"
                "Reason:\n"
                "Gemini API key is not configured in .env file.\n"
                "========================================"
            )
            return Response(output, mimetype='text/plain')
            
        key_clean = key.strip()
        test_prompt = (
            "Generate exactly 3 interview questions for a Software Testing fresher.\n\n"
            "Return only the 3 questions as a numbered list."
        )
        
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{target_model}:generateContent"
            headers = {
                "Content-Type": "application/json",
                "x-goog-api-key": key_clean
            }
            payload = {
                "contents": [{"role": "user", "parts": [{"text": test_prompt}]}]
            }
            
            res = requests.post(url, headers=headers, json=payload, timeout=25)
            
            if res.status_code == 200:
                data = res.json()
                text = data['candidates'][0]['content']['parts'][0]['text'].strip()
                
                lines = [line.strip() for line in text.split('\n') if line.strip()]
                q_count = len([line for line in lines if re.match(r'^\d+[\.\)]', line)])
                if q_count == 0:
                    q_count = len(lines)
                    
                output = (
                    "========================================\n"
                    "HireTech Gemini API Test\n"
                    "========================================\n\n"
                    "API Key: CONFIGURED\n"
                    f"Model: {target_model}\n"
                    "API Request: SUCCESS\n"
                    "API Response: RECEIVED\n"
                    f"Questions Generated: {q_count}\n"
                    "Source: Google Gemini API\n\n"
                    "Generated Questions:\n"
                    f"{text}\n\n"
                    "Overall Status: GEMINI API WORKING\n"
                    "========================================"
                )
                return Response(output, mimetype='text/plain')
            else:
                err_clean = sanitize_error(res.text, key_clean)
                try:
                    err_json = res.json()
                    err_clean = err_json.get('error', {}).get('message', err_clean)
                except Exception:
                    pass
                    
                output = (
                    "========================================\n"
                    "HireTech Gemini API Test\n"
                    "========================================\n\n"
                    "API Key: CONFIGURED\n"
                    f"Model: {target_model}\n"
                    "API Request: FAILED\n"
                    "Overall Status: GEMINI API NOT WORKING\n\n"
                    f"Reason:\n"
                    f"{res.status_code} Error: {err_clean}\n"
                    "========================================"
                )
                return Response(output, mimetype='text/plain')
                
        except Exception as e:
            err_clean = sanitize_error(str(e), key_clean)
            output = (
                "========================================\n"
                "HireTech Gemini API Test\n"
                "========================================\n\n"
                "API Key: CONFIGURED\n"
                f"Model: {target_model}\n"
                "API Request: FAILED\n"
                "Overall Status: GEMINI API NOT WORKING\n\n"
                f"Reason:\n"
                f"{type(e).__name__}: {err_clean}\n"
                "========================================"
            )
            return Response(output, mimetype='text/plain')
        
    # Global context processor to register helper functions in Jinja templates
    @app.context_processor
    def inject_global_data():
        return dict(
            enumerate=enumerate, 
            zip=zip, 
            len=len, 
            round=round, 
            min=min, 
            max=max, 
            int=int, 
            float=float, 
            str=str
        )
        
    # Setup Database (Ensure 6 tables and seed default users)
    with app.app_context():
        db.create_all()
        migrate_database(app)
        seed_database()
        
    return app

def migrate_database(app):
    """
    Ensures essential 8 core performance indexes exist in the clean 6-table SQLite schema.
    """
    import sqlite3
    db_path = os.path.join(app.config['BASE_DIR'], 'database', 'database.db')
    if not os.path.exists(db_path):
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # Ensure reset_token_used column exists in users table
    try:
        cursor.execute("PRAGMA table_info(users);")
        cols = [col[1] for col in cursor.fetchall()]
        if 'reset_token_used' not in cols:
            cursor.execute("ALTER TABLE users ADD COLUMN reset_token_used BOOLEAN DEFAULT 0;")
            conn.commit()
    except Exception as e:
        print(f"[Database Migration Notice] Error checking reset_token_used: {e}")
    
    # Exact 8 core performance indexes for the 6 tables
    indexes = [
        ("ix_users_email", "users", "email"),
        ("ix_candidate_profiles_user_id", "candidate_profiles", "user_id"),
        ("ix_recruiter_profiles_user_id", "recruiter_profiles", "user_id"),
        ("ix_interview_sessions_candidate_id", "interview_sessions", "candidate_id"),
        ("ix_interview_sessions_recruiter_id", "interview_sessions", "recruiter_id"),
        ("ix_interview_applications_interview_id", "interview_applications", "interview_id"),
        ("ix_interview_applications_candidate_id", "interview_applications", "candidate_id"),
        ("ix_practice_sessions_candidate_id", "practice_sessions", "candidate_id"),
    ]
    for idx_name, tbl, col in indexes:
        try:
            cursor.execute(f"CREATE INDEX IF NOT EXISTS {idx_name} ON {tbl}({col});")
        except Exception:
            pass
    conn.commit()
    conn.close()

def seed_database():
    """
    Seeds initial database values: Default Admin, Test Users, Category tags, and default AI settings.
    """
    # 1. Seed Admin
    admin_user = User.query.filter_by(email='admin@hiretech.com').first()
    if not admin_user:
        admin_user = User(
            email='admin@hiretech.com',
            role='admin',
            name='System Administrator',
            status='active'
        )
        admin_user.set_password('admin1234')
        db.session.add(admin_user)
        db.session.commit()
        print("Default admin account created: admin@hiretech.com / admin1234")

    # Seed / ensure test users for quick evaluation
    cand_test = User.query.filter_by(email='candidate@test.com').first()
    if not cand_test:
        cand_test = User(
            email='candidate@test.com',
            role='candidate',
            name='Test Candidate',
            status='active'
        )
        cand_test.set_password('password123')
        db.session.add(cand_test)
        db.session.commit()
    elif not cand_test.check_password('password123'):
        cand_test.set_password('password123')
        db.session.commit()

    # Ensure candidate profile exists
    if cand_test and not cand_test.candidate_profile:
        db.session.add(CandidateProfile(
            user_id=cand_test.id,
            qualification='MCA',
            college='Tech University',
            preferred_role='Full Stack Developer',
            skills='Python, Flask, SQLite, React'
        ))
        db.session.commit()

    rec_test = User.query.filter_by(email='recruiter@test.com').first()
    if not rec_test:
        rec_test = User(
            email='recruiter@test.com',
            role='recruiter',
            name='Test Recruiter',
            status='active'
        )
        rec_test.set_password('password123')
        db.session.add(rec_test)
        db.session.commit()
    elif not rec_test.check_password('password123'):
        rec_test.set_password('password123')
        db.session.commit()

    # Ensure recruiter profile exists
    if rec_test and not rec_test.recruiter_profile:
        db.session.add(RecruiterProfile(
            user_id=rec_test.id,
            company_name='HireTech Talent Corp',
            designation='Lead Technical Recruiter',
            industry='Information Technology'
        ))
        db.session.commit()

    # Safe Gemini API Configuration Diagnostic Notice
    gemini_key = Config.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY")
    gemini_model = getattr(Config, 'GEMINI_MODEL', None) or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    if not gemini_key or gemini_key.strip() in ('', 'your_gemini_api_key_here', 'YOUR_GEMINI_API_KEY_HERE'):
        print("[HireTech Info] Google Gemini API key is not configured. AI features will operate with structured offline templates.")
        print("[HireTech Info] To enable live AI generation: paste GEMINI_API_KEY in your .env file.")
    else:
        masked = gemini_key.strip()[:6] + "..." + gemini_key.strip()[-4:] if len(gemini_key.strip()) > 8 else "****"
        print(f"[HireTech Info] Google Gemini configured (Model: {gemini_model}) with key: {masked}")

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)


