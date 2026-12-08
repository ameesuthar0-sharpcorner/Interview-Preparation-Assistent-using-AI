import json
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import event, UniqueConstraint
from sqlalchemy.engine import Engine
from sqlalchemy.ext.hybrid import hybrid_property

db = SQLAlchemy()

@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    try:
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA busy_timeout=30000;")
        except Exception:
            pass
        try:
            cursor.execute("PRAGMA foreign_keys=ON;")
        except Exception:
            pass
        try:
            cursor.execute("PRAGMA synchronous=NORMAL;")
        except Exception:
            pass
        cursor.close()
    except Exception:
        pass


class BaseModel:
    """Base mixin providing explicit constructor kwargs initialization for IDE static analysis and linting."""
    def __init__(self, **kwargs):
        cls_ = type(self)
        for k, v in kwargs.items():
            if not hasattr(cls_, k):
                raise TypeError(f"{k!r} is an invalid keyword argument for {cls_.__name__}")
            setattr(self, k, v)


# ====================================================================
# 1. USERS TABLE
# Central account table for Candidate, Recruiter and Admin
# ====================================================================
class User(BaseModel, db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'candidate', 'recruiter', 'admin'
    profile_photo = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(20), default='active')  # 'active', 'blocked'
    
    # Password recovery fields directly on User (avoids extra table)
    reset_token_hash = db.Column(db.String(64), nullable=True, index=True)
    reset_token_expires_at = db.Column(db.DateTime, nullable=True)
    reset_token_used = db.Column(db.Boolean, default=False, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # Relationships to profiles and sessions
    candidate_profile = db.relationship('CandidateProfile', backref='user', uselist=False, cascade="all, delete-orphan")
    recruiter_profile = db.relationship('RecruiterProfile', backref='user', uselist=False, cascade="all, delete-orphan")
    candidate_interviews = db.relationship('InterviewSession', foreign_keys='InterviewSession.candidate_id', backref='candidate', cascade="all, delete-orphan")
    recruiter_interviews = db.relationship('InterviewSession', foreign_keys='InterviewSession.recruiter_id', backref='recruiter')
    applications = db.relationship('InterviewApplication', foreign_keys='InterviewApplication.candidate_id', backref='candidate', cascade="all, delete-orphan")
    practice_sessions = db.relationship('PracticeSession', foreign_keys='PracticeSession.candidate_id', backref='candidate', cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def full_name(self):
        return self.name or ""

    @property
    def user(self):
        return self

    @property
    def is_blocked(self):
        return self.status == 'blocked'

    @is_blocked.setter
    def is_blocked(self, value):
        self.status = 'blocked' if value else 'active'

    @property
    def is_email_verified(self):
        return True

    @property
    def interviews(self):
        return self.candidate_interviews

    @property
    def practices(self):
        return self.practice_sessions

    @property
    def announcements(self):
        return self.applications

    @property
    def resumes(self):
        if self.candidate_profile and self.candidate_profile.resume_file:
            return [self.candidate_profile]
        return []

    @property
    def jobs(self):
        """Returns recruiter scheduled interviews as opportunities."""
        return self.recruiter_interviews


class SkillItem:
    def __init__(self, name):
        self.skill_name = name
    def __str__(self):
        return self.skill_name
    def __repr__(self):
        return self.skill_name


# ====================================================================
# 2. CANDIDATE_PROFILES TABLE
# Stores candidate-specific information & merged resume / ATS data
# ====================================================================
class CandidateProfile(BaseModel, db.Model):
    __tablename__ = 'candidate_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True, index=True)
    phone = db.Column(db.String(20), nullable=True)
    qualification = db.Column(db.String(100), nullable=True)    # Highest Qualification
    college = db.Column(db.String(100), nullable=True)
    university = db.Column(db.String(100), nullable=True)
    passing_year = db.Column(db.String(10), nullable=True)
    cgpa = db.Column(db.Float, nullable=True)
    experience = db.Column(db.Text, nullable=True)
    _skills = db.Column('skills', db.Text, nullable=True)
    preferred_role = db.Column(db.String(100), nullable=True)   # Desired Job Role
    resume_file = db.Column(db.String(255), nullable=True)      # Merged from resumes table
    ats_score = db.Column(db.Integer, nullable=True)            # Merged ATS score
    linkedin = db.Column(db.String(200), nullable=True)
    github = db.Column(db.String(200), nullable=True)
    city = db.Column(db.String(50), nullable=True)

    @hybrid_property
    def skills(self):
        if not self._skills:
            return []
        return [SkillItem(s.strip()) for s in self._skills.split(',') if s.strip()]

    @skills.setter
    def skills(self, value):
        if isinstance(value, list):
            self._skills = ", ".join([str(v) for v in value])
        elif value is None:
            self._skills = None
        else:
            self._skills = str(value).strip()

    @skills.expression
    def skills(cls):
        return cls._skills

    @property
    def skills_str(self):
        return self._skills or ""

    @property
    def designation(self):
        return self.preferred_role or ""

    @designation.setter
    def designation(self, val):
        self.preferred_role = val

    @property
    def experience_level(self):
        return "1 - 3 Years" if self.experience else "Fresher / Entry-Level"

    @experience_level.setter
    def experience_level(self, val):
        pass

    @property
    def full_name(self):
        return self.user.name if self.user and self.user.name else ""

    @full_name.setter
    def full_name(self, value):
        if self.user:
            self.user.name = value

    @property
    def profile_photo(self):
        return self.user.profile_photo if self.user else None

    @profile_photo.setter
    def profile_photo(self, value):
        if self.user:
            self.user.profile_photo = value

    @property
    def email(self):
        return self.user.email if self.user and self.user.email else ""

    @property
    def name(self):
        return self.user.name if self.user and self.user.name else ""

    # Compatibility properties for resume access
    @property
    def filename(self):
        return self.resume_file

    @property
    def file_path(self):
        return self.resume_file

    @property
    def technologies(self):
        return self._skills or ""

    @property
    def education(self):
        return f"{self.qualification or ''} - {self.college or ''}".strip(" -")

    @property
    def projects(self):
        return self.experience or ""

    @projects.setter
    def projects(self, val):
        if val:
            if self.experience:
                if str(val) not in self.experience:
                    self.experience = f"{self.experience}\nProjects: {val}"
            else:
                self.experience = f"Projects: {val}"

    @property
    def summary(self):
        return f"{self.preferred_role or 'Candidate'} with skills in {self._skills or 'relevant technologies'}."

    @property
    def resumes(self):
        return [self] if self.resume_file else []

    @property
    def interviews(self):
        return self.user.candidate_interviews if self.user else []

    @property
    def practices(self):
        return self.user.practice_sessions if self.user else []

    @property
    def applications(self):
        return self.user.applications if self.user else []


# ====================================================================
# 3. RECRUITER_PROFILES TABLE
# Stores recruiter and company corporate information together
# ====================================================================
class RecruiterProfile(BaseModel, db.Model):
    __tablename__ = 'recruiter_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True, index=True)
    company_name = db.Column(db.String(100), nullable=False)
    company_logo = db.Column(db.String(200), nullable=True)
    designation = db.Column(db.String(100), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    location = db.Column(db.String(100), nullable=True)
    website = db.Column(db.String(100), nullable=True)
    company_description = db.Column(db.Text, nullable=True)
    industry = db.Column(db.String(100), nullable=True)

    @property
    def recruiter_name(self):
        return self.user.name if self.user and self.user.name else ""

    @recruiter_name.setter
    def recruiter_name(self, value):
        if self.user:
            self.user.name = value

    @property
    def name(self):
        return self.company_name

    @property
    def logo(self):
        return self.company_logo

    @property
    def description(self):
        return self.company_description

    @property
    def open_positions(self):
        if self.user and self.user.recruiter_interviews:
            return len(self.user.recruiter_interviews)
        return 1

    @property
    def jobs(self):
        return self.user.recruiter_interviews if self.user else []


# ====================================================================
# 4. INTERVIEW_SESSIONS TABLE
# MAIN table managing interview configuration, Q&A, and AI results
# ====================================================================
class AnswerWrapper:
    """Helper proxy to provide backward-compatible access to Q&A answer objects."""
    def __init__(self, data, index=0):
        self.id = data.get('id', index + 1)
        self.question_text = data.get('question_text', '')
        self.candidate_answer = data.get('candidate_answer', '')
        self.ai_score = data.get('ai_score', 0.0)
        self.ai_feedback = data.get('ai_feedback', '')
        self.explanation_of_mistakes = data.get('explanation_of_mistakes', '')
        self.suggested_answer = data.get('suggested_answer', '')
        self.posture_score = data.get('posture_score')
        self.eye_contact_score = data.get('eye_contact_score')
        self.posture_feedback = data.get('posture_feedback', 'Good posture')

    @property
    def ai_accuracy(self):
        return round((self.ai_score or 0.0) * 10, 1)

    @property
    def ai_communication(self):
        return round((self.ai_score or 0.0) * 10, 1)

    @property
    def ai_technical_knowledge(self):
        return round((self.ai_score or 0.0) * 10, 1)

    @property
    def ai_grammar(self):
        return round(min(100.0, (self.ai_score or 0.0) * 10 + 5), 1)

    @property
    def ai_confidence(self):
        score = self.ai_score or 0.0
        return 'High' if score >= 7 else ('Medium' if score >= 4 else 'Low')

    @property
    def ai_completeness(self):
        return round((self.ai_score or 0.0) * 10, 1)

    @property
    def ai_rating(self):
        score = self.ai_score or 0.0
        if score >= 8:
            return 'Excellent'
        elif score >= 6:
            return 'Good'
        elif score >= 4:
            return 'Average'
        else:
            return 'Needs Improvement'

    def __getitem__(self, key):
        return getattr(self, key, None)

    def get(self, key, default=None):
        val = getattr(self, key, None)
        return val if val is not None else default


class ResultWrapper:
    """Helper proxy to provide backward-compatible access to final scorecard objects."""
    def __init__(self, data, session=None):
        self.session = session
        score_val = data.get('overall_score', (session.score if session else 0.0) or 0.0)
        self.overall_score = float(score_val) if score_val else 0.0
        pct_val = data.get('percentage')
        if pct_val is not None:
            self.percentage = float(pct_val)
        else:
            self.percentage = self.overall_score * 10 if self.overall_score <= 10 else self.overall_score
        self.strengths = data.get('strengths', 'Strong technical understanding.')
        self.weaknesses = data.get('weaknesses', 'Review deeper edge cases.')
        self.improvement_suggestions = data.get('improvement_suggestions', 'Continue practicing standard patterns.')
        self.ai_recommendation = data.get('ai_recommendation', 'Recommended')
        self.summary = data.get('summary', 'Interview completed successfully.')
        self.recruiter_remarks = data.get('recruiter_remarks', '')
        self.posture_score = data.get('posture_score')
        self.eye_contact_score = data.get('eye_contact_score')
        self.gesture_summary = data.get('gesture_summary')
        
        Django==6.1.4
        asgiref==3.13.0
        sqlparse==0.6.1
        tzdata==2026.6


    def __getitem__(self, key):
        return getattr(self, key, None)

    def get(self, key, default=None):
        val = getattr(self, key, None)
        return val if val is not None else default

    @property
    def correct_answers_count(self):
        if self.session and self.session.answers_list:
            return sum(1 for a in self.session.answers_list if (a.ai_score or 0) >= 5)
        return int(round((self.percentage / 100.0) * (self.session.num_questions if self.session else 5)))

    @property
    def wrong_answers_count(self):
        total = self.session.num_questions if self.session else 5
        return max(0, total - self.correct_answers_count)

    @property
    def learning_resources(self):
        return self.improvement_suggestions or ""


class CategoryWrapper:
    """Helper proxy to provide backward-compatible category object access."""
    def __init__(self, name, description=None, cat_id=1):
        self.id = cat_id
        self.name = name or "Technical"
        self.description = description or f"Core {self.name} interview assessment"
        self.questions = []


class InterviewSession(BaseModel, db.Model):
    __tablename__ = 'interview_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    recruiter_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True, index=True)
    title = db.Column(db.String(150), default="Technical Interview", nullable=True)
    category = db.Column(db.String(50), nullable=False)            # e.g., 'Python', 'SQL', 'HR'
    difficulty = db.Column(db.String(20), nullable=False)          # 'Easy', 'Medium', 'Hard'
    interview_type = db.Column(db.String(50), default="Technical") # 'Technical', 'Behavioral', 'Mixed'
    mode = db.Column(db.String(20), default='standard')            # 'standard', 'camera'
    num_questions = db.Column(db.Integer, default=5)
    duration = db.Column(db.Integer, default=30)                   # Duration in minutes
    scheduled_at = db.Column(db.String(50), nullable=True)         # Date/time string
    instructions = db.Column(db.Text, nullable=True)
    required_skills = db.Column(db.String(255), nullable=True)
    
    # JSON Document Stores (Merges questions, answers, and evaluations cleanly)
    _questions = db.Column('questions', db.Text, nullable=True)
    _answers = db.Column('answers', db.Text, nullable=True)
    score = db.Column(db.Float, nullable=True)                     # Composite / percentage score
    _feedback = db.Column('feedback', db.Text, nullable=True)      # JSON scorecard feedback
    recruiter_decision = db.Column(db.String(20), default='pending') # 'pending', 'shortlisted', 'selected', 'rejected'
    status = db.Column(db.String(20), default='started')           # 'started', 'completed'
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # Relationship to interview applications
    applications = db.relationship('InterviewApplication', backref='interview_session', cascade="all, delete-orphan")

    @property
    def questions_list(self):
        if not self._questions:
            return []
        try:
            return json.loads(self._questions)
        except Exception:
            return []

    @questions_list.setter
    def questions_list(self, val):
        self._questions = json.dumps(val) if val is not None else None

    @property
    def answers_list(self):
        if not self._answers:
            return []
        try:
            data = json.loads(self._answers)
            return [AnswerWrapper(a, idx) for idx, a in enumerate(data)]
        except Exception:
            return []

    @property
    def answers(self):
        return self.answers_list

    def set_answers_list(self, val):
        if val is None:
            self._answers = None
        elif isinstance(val, str):
            self._answers = val
        else:
            data = []
            for item in val:
                if isinstance(item, AnswerWrapper):
                    data.append({
                        'id': item.id,
                        'question_text': item.question_text,
                        'candidate_answer': item.candidate_answer,
                        'ai_score': item.ai_score,
                        'ai_feedback': item.ai_feedback,
                        'explanation_of_mistakes': item.explanation_of_mistakes,
                        'suggested_answer': item.suggested_answer,
                        'posture_score': item.posture_score,
                        'eye_contact_score': item.eye_contact_score,
                        'posture_feedback': item.posture_feedback
                    })
                elif isinstance(item, dict):
                    data.append(item)
            self._answers = json.dumps(data)

    def set_questions_list(self, val):
        self._questions = json.dumps(val) if val is not None else None

    def add_answer_record(self, answer_dict):
        current = []
        if self._answers:
            try:
                current = json.loads(self._answers)
            except Exception:
                current = []
        current.append(answer_dict)
        self._answers = json.dumps(current)

    @property
    def result(self):
        if not self._feedback and self.status != 'completed':
            return None
        data = {}
        if self._feedback:
            try:
                data = json.loads(self._feedback)
            except Exception:
                data = {}
        return ResultWrapper(data, self)

    @property
    def feedback_dict(self):
        if not self._feedback:
            return {}
        try:
            return json.loads(self._feedback)
        except Exception:
            return {}

    def set_feedback_dict(self, feedback_dict):
        self._feedback = json.dumps(feedback_dict) if feedback_dict else None

    @property
    def recruiter_remarks(self):
        d = self.feedback_dict
        return d.get('recruiter_remarks') or ""

    @recruiter_remarks.setter
    def recruiter_remarks(self, val):
        d = self.feedback_dict or {}
        d['recruiter_remarks'] = val
        self.set_feedback_dict(d)

    @property
    def status_recruiter(self):
        return self.recruiter_decision

    @status_recruiter.setter
    def status_recruiter(self, val):
        self.recruiter_decision = val

    @property
    def description(self):
        return self.instructions or ""

    @description.setter
    def description(self, val):
        if val:
            if self.instructions:
                if str(val) not in self.instructions:
                    self.instructions = f"{val}\nInstructions: {self.instructions}"
            else:
                self.instructions = str(val)

    @property
    def category_obj(self):
        return CategoryWrapper(self.category)

    # Legacy compatibility properties
    @property
    def category_id(self):
        return 1

    @property
    def job_role(self):
        return self.title

    @property
    def duration_minutes(self):
        return self.duration

    @duration_minutes.setter
    def duration_minutes(self, val):
        self.duration = int(val) if val else 30

    @property
    def scheduled_date(self):
        if self.scheduled_at and ' ' in self.scheduled_at:
            return self.scheduled_at.split(' ', 1)[0]
        return self.scheduled_at or ""

    @property
    def scheduled_time(self):
        if self.scheduled_at and ' ' in self.scheduled_at:
            return self.scheduled_at.split(' ', 1)[1]
        return ""

    @property
    def status_recruiter(self):
        return self.recruiter_decision

    @status_recruiter.setter
    def status_recruiter(self, val):
        self.recruiter_decision = val

    @property
    def company_name(self):
        if self.recruiter and self.recruiter.recruiter_profile and self.recruiter.recruiter_profile.company_name:
            return self.recruiter.recruiter_profile.company_name
        return "HireTech"

    @property
    def recruiter_name(self):
        if self.recruiter:
            return self.recruiter.name or self.recruiter.email
        return "HireTech Team"

    @property
    def announcement(self):
        return self.applications[0] if self.applications else None

    @property
    def announcements(self):
        return self.applications


# ====================================================================
# 5. INTERVIEW_APPLICATIONS TABLE
# Connects candidates with interview sessions & tracks application status
# ====================================================================
class InterviewApplication(BaseModel, db.Model):
    __tablename__ = 'interview_applications'
    __table_args__ = (
        UniqueConstraint('interview_id', 'candidate_id', name='uq_interview_candidate_application'),
    )
    
    id = db.Column(db.Integer, primary_key=True)
    interview_id = db.Column(db.Integer, db.ForeignKey('interview_sessions.id'), nullable=False, index=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    status = db.Column(db.String(30), default='invited')  # 'invited', 'applied', 'shortlisted', 'selected', 'rejected'
    created_at = db.Column(db.DateTime, default=datetime.now)

    @property
    def interview(self):
        return self.interview_session

    @property
    def title(self):
        if self.interview_session:
            return f"Interview Invitation: {self.interview_session.title}"
        return "Interview Invitation"

    @property
    def message(self):
        if self.interview_session:
            return f"You have been invited by {self.interview_session.company_name} for a {self.interview_session.interview_type} Interview for the role of {self.interview_session.title}."
        return "You have an interview invitation."


# ====================================================================
# 6. PRACTICE_SESSIONS TABLE
# Unified practice engine for MCQ quizzes and Aptitude assessments
# ====================================================================
class PracticeSession(BaseModel, db.Model):
    __tablename__ = 'practice_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    practice_type = db.Column(db.String(20), nullable=False)  # 'MCQ', 'Aptitude'
    category = db.Column(db.String(50), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)
    questions = db.Column(db.Text, nullable=False)            # JSON of quiz questions
    user_answers = db.Column(db.Text, nullable=True)          # JSON of user choices
    score = db.Column(db.Integer, nullable=True)
    total_marks = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    @property
    def questions_json(self):
        return self.questions

    @questions_json.setter
    def questions_json(self, val):
        self.questions = val

    @property
    def user_answers_json(self):
        return self.user_answers

    @user_answers_json.setter
    def user_answers_json(self, val):
        self.user_answers = val


# ====================================================================
# BACKWARD-COMPATIBILITY ALIASES & STUBS
# Guarantees zero imports or models break in any project module
# ====================================================================
Interview = InterviewSession
Practice = PracticeSession
Announcement = InterviewApplication
Application = InterviewApplication

# Dummy stubs to safely satisfy legacy imports if needed
class Resume:
    query = None
class InterviewAnswer:
    query = None
class InterviewResult:
    query = None
class InterviewCategory:
    @staticmethod
    def query_all():
        return [
            CategoryWrapper('Python'),
            CategoryWrapper('SQL'),
            CategoryWrapper('HR'),
            CategoryWrapper('Java'),
            CategoryWrapper('Resume-Based')
        ]
    class _MockQuery:
        def all(self):
            return InterviewCategory.query_all()
        def first(self):
            return CategoryWrapper('Python')
        def filter_by(self, **kwargs):
            name = kwargs.get('name', 'Python')
            return self._Single(CategoryWrapper(name))
        class _Single:
            def __init__(self, obj): self.obj = obj
            def first(self): return self.obj
        def count(self):
            return 5
    query = _MockQuery()

class AISettings:
    class _SettingsData:
        def __init__(self, **kwargs):
            self.active_provider = kwargs.get('active_provider', 'gemini')
            self.temperature = float(kwargs.get('temperature', 0.7))
            self.top_p = float(kwargs.get('top_p', 0.9))
            self.max_tokens = int(kwargs.get('max_tokens', 2000))
            self.default_difficulty = kwargs.get('default_difficulty', 'Medium')
            self.default_question_count = int(kwargs.get('default_question_count', 5))
            for k, v in kwargs.items():
                setattr(self, k, v)

    _instance = None

    def __init__(self, **kwargs):
        self.active_provider = kwargs.get('active_provider', 'gemini')
        self.temperature = float(kwargs.get('temperature', 0.7))
        self.top_p = float(kwargs.get('top_p', 0.9))
        self.max_tokens = int(kwargs.get('max_tokens', 2000))
        self.default_difficulty = kwargs.get('default_difficulty', 'Medium')
        self.default_question_count = int(kwargs.get('default_question_count', 5))
        inst = self.get_instance()
        for k, v in kwargs.items():
            setattr(inst, k, v)
            setattr(self, k, v)

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls._SettingsData()
        return cls._instance

    @staticmethod
    def first():
        return AISettings.get_instance()

    class _MockQuery:
        def first(self): return AISettings.get_instance()
    query = _MockQuery()
