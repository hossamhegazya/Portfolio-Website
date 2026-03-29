"""
============================================
🚀 Portfolio Backend - Flask + SQLite
============================================
API Endpoints:
  - POST   /api/contact          → إرسال رسالة تواصل
  - GET    /api/contacts         → كل الرسائل (أدمن)
  - DELETE /api/contacts/<id>    → حذف رسالة
  - PATCH  /api/contacts/<id>    → تحديث حالة الرسالة
  - GET    /api/projects         → كل المشاريع
  - POST   /api/projects         → إضافة مشروع (أدمن)
  - PUT    /api/projects/<id>    → تعديل مشروع
  - DELETE /api/projects/<id>    → حذف مشروع
  - GET    /api/testimonials     → كل الشهادات
  - POST   /api/testimonials     → إضافة شهادة (أدمن)
  - DELETE /api/testimonials/<id>→ حذف شهادة
  - GET    /api/services         → كل الخدمات
  - POST   /api/services         → إضافة خدمة
  - DELETE /api/services/<id>    → حذف خدمة
  - POST   /api/newsletter       → اشتراك في النشرة
  - GET    /api/subscribers      → كل المشتركين (أدمن)
  - GET    /api/stats            → إحصائيات الموقع
  - POST   /api/admin/login      → تسجيل دخول الأدمن
  - POST   /api/admin/logout     → تسجيل خروج
  - GET    /api/admin/check      → التحقق من حالة الأدمن
  - POST   /api/visitor          → تسجيل زيارة
  ────── 📝 Blog APIs (NEW) ──────
  - GET    /api/blog/posts       → كل المقالات (مع بحث وفلترة)
  - GET    /api/blog/posts/<slug>→ مقالة واحدة بالـ slug
  - POST   /api/blog/posts       → إضافة مقالة (أدمن)
  - PUT    /api/blog/posts/<id>  → تعديل مقالة (أدمن)
  - DELETE /api/blog/posts/<id>  → حذف مقالة (أدمن)
  - GET    /api/blog/categories  → كل التصنيفات
  - POST   /api/blog/posts/<id>/comment → إضافة تعليق
  - GET    /api/blog/posts/<id>/comments → تعليقات مقالة
  - DELETE /api/blog/comments/<id> → حذف تعليق (أدمن)
  - POST   /api/blog/posts/<id>/like → إعجاب بمقالة
============================================
"""

import os
import secrets
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, request, jsonify, send_from_directory, session
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_mail import Mail, Message as MailMessage
from werkzeug.security import generate_password_hash, check_password_hash

# ============================================
# ⚙️ App Configuration
# ============================================
app = Flask(__name__, static_folder='.', static_url_path='')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', secrets.token_hex(32))
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///portfolio.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)

# ── Email Configuration ──
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'true').lower() == 'true'
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', '')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', '')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@portfolio.com')
app.config['ADMIN_EMAIL'] = os.environ.get('ADMIN_EMAIL', 'admin@portfolio.com')

CORS(app, supports_credentials=True)
db = SQLAlchemy(app)
mail = Mail(app)

# ============================================
# 📊 Database Models
# ============================================

class Admin(db.Model):
    """جدول مديري الموقع"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    email = db.Column(db.String(120), unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }


class Contact(db.Model):
    """جدول رسائل التواصل"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(200), default='')
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    is_starred = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'subject': self.subject,
            'message': self.message,
            'is_read': self.is_read,
            'is_starred': self.is_starred,
            'created_at': self.created_at.isoformat(),
            'time_ago': self._time_ago()
        }

    def _time_ago(self):
        diff = datetime.utcnow() - self.created_at
        if diff.days > 30:
            return f"منذ {diff.days // 30} شهر"
        elif diff.days > 0:
            return f"منذ {diff.days} يوم"
        elif diff.seconds > 3600:
            return f"منذ {diff.seconds // 3600} ساعة"
        elif diff.seconds > 60:
            return f"منذ {diff.seconds // 60} دقيقة"
        else:
            return "الآن"


class Project(db.Model):
    """جدول المشاريع"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    short_desc = db.Column(db.String(300), default='')
    category = db.Column(db.String(50), default='web')  # web, app, design
    technologies = db.Column(db.String(500), default='')  # comma separated
    icon = db.Column(db.String(100), default='fas fa-code')
    gradient = db.Column(db.String(200), default='linear-gradient(135deg, #667eea, #764ba2)')
    live_url = db.Column(db.String(500), default='#')
    github_url = db.Column(db.String(500), default='#')
    is_featured = db.Column(db.Boolean, default=False)
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'short_desc': self.short_desc,
            'category': self.category,
            'technologies': self.technologies.split(',') if self.technologies else [],
            'icon': self.icon,
            'gradient': self.gradient,
            'live_url': self.live_url,
            'github_url': self.github_url,
            'is_featured': self.is_featured,
            'order': self.order,
            'created_at': self.created_at.isoformat()
        }


class Testimonial(db.Model):
    """جدول آراء العملاء"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(100), default='')
    text = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Float, default=5.0)
    icon = db.Column(db.String(100), default='fas fa-user')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'role': self.role,
            'text': self.text,
            'rating': self.rating,
            'icon': self.icon,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }


class Service(db.Model):
    """جدول الخدمات"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    icon = db.Column(db.String(100), default='fas fa-code')
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'icon': self.icon,
            'order': self.order
        }


class Subscriber(db.Model):
    """جدول مشتركي النشرة البريدية"""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }


class Visitor(db.Model):
    """جدول تتبع الزوار"""
    id = db.Column(db.Integer, primary_key=True)
    ip_address = db.Column(db.String(50))
    user_agent = db.Column(db.String(500))
    page = db.Column(db.String(200), default='/')
    referrer = db.Column(db.String(500), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class BlogPost(db.Model):
    """جدول مقالات المدونة"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    slug = db.Column(db.String(300), unique=True, nullable=False)
    excerpt = db.Column(db.String(500), default='')
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100), default='عام')
    tags = db.Column(db.String(500), default='')
    icon = db.Column(db.String(100), default='fas fa-file-alt')
    gradient = db.Column(db.String(200), default='linear-gradient(135deg, #667eea, #764ba2)')
    is_published = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    reading_time = db.Column(db.Integer, default=5)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    comments = db.relationship('BlogComment', backref='post', lazy=True, cascade='all, delete-orphan')

    def to_dict(self, include_content=True):
        data = {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'excerpt': self.excerpt,
            'category': self.category,
            'tags': [t.strip() for t in self.tags.split(',') if t.strip()] if self.tags else [],
            'icon': self.icon,
            'gradient': self.gradient,
            'is_published': self.is_published,
            'is_featured': self.is_featured,
            'views': self.views,
            'likes': self.likes,
            'reading_time': self.reading_time,
            'comments_count': len(self.comments),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'date_formatted': self._format_date()
        }
        if include_content:
            data['content'] = self.content
        return data

    def _format_date(self):
        months = ['يناير','فبراير','مارس','أبريل','مايو','يونيو',
                  'يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
        return f"{self.created_at.day} {months[self.created_at.month-1]} {self.created_at.year}"


class BlogComment(db.Model):
    """جدول تعليقات المدونة"""
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('blog_post.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_approved = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'post_id': self.post_id,
            'name': self.name,
            'email': self.email,
            'content': self.content,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat(),
            'time_ago': self._time_ago()
        }

    def _time_ago(self):
        diff = datetime.utcnow() - self.created_at
        if diff.days > 30:
            return f"منذ {diff.days // 30} شهر"
        elif diff.days > 0:
            return f"منذ {diff.days} يوم"
        elif diff.seconds > 3600:
            return f"منذ {diff.seconds // 3600} ساعة"
        elif diff.seconds > 60:
            return f"منذ {diff.seconds // 60} دقيقة"
        else:
            return "الآن"


# ============================================
# 🔐 Authentication Decorator
# ============================================
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'admin_id' not in session:
            return jsonify({'error': 'غير مصرح لك بالوصول', 'auth': False}), 401
        return f(*args, **kwargs)
    return decorated


# ============================================
# 🌐 Static File Routes
# ============================================
@app.route('/')
def serve_index():
    return send_from_directory('.', 'index.html')

@app.route('/admin')
def serve_admin():
    return send_from_directory('.', 'admin.html')

@app.route('/blog')
def serve_blog():
    return send_from_directory('.', 'blog.html')

@app.route('/analytics')
def serve_analytics():
    return send_from_directory('.', 'analytics.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)


# ============================================
# 📧 Email Helper Functions
# ============================================
def send_email_safe(subject, recipient, html_body):
    """إرسال إيميل بشكل آمن (لا يوقف التطبيق إذا فشل)"""
    try:
        if not app.config['MAIL_USERNAME']:
            print(f"⚠️ الإيميل غير مُفعّل - الرسالة: {subject}")
            return False
        msg = MailMessage(subject=subject, recipients=[recipient])
        msg.html = html_body
        mail.send(msg)
        print(f"✅ تم إرسال إيميل إلى: {recipient}")
        return True
    except Exception as e:
        print(f"❌ فشل إرسال الإيميل: {e}")
        return False


def notify_admin_new_contact(contact):
    """إشعار الأدمن برسالة تواصل جديدة"""
    html = f"""
    <div style="font-family:Arial;direction:rtl;max-width:600px;margin:auto;border:1px solid #e0e0e0;border-radius:12px;overflow:hidden;">
        <div style="background:linear-gradient(135deg,#667eea,#764ba2);padding:20px;text-align:center;">
            <h2 style="color:white;margin:0;">📧 رسالة تواصل جديدة</h2>
        </div>
        <div style="padding:24px;">
            <p><strong>الاسم:</strong> {contact.name}</p>
            <p><strong>البريد:</strong> {contact.email}</p>
            <p><strong>الموضوع:</strong> {contact.subject or 'بدون موضوع'}</p>
            <div style="background:#f5f5f5;padding:16px;border-radius:8px;margin:16px 0;">
                <p style="margin:0;">{contact.message}</p>
            </div>
            <p style="color:#888;font-size:12px;">📅 {contact.created_at.strftime('%Y-%m-%d %H:%M')}</p>
        </div>
    </div>"""
    send_email_safe('📧 رسالة تواصل جديدة من الموقع', app.config['ADMIN_EMAIL'], html)


def send_contact_confirmation(contact):
    """إرسال تأكيد استلام الرسالة للمُرسل"""
    html = f"""
    <div style="font-family:Arial;direction:rtl;max-width:600px;margin:auto;border:1px solid #e0e0e0;border-radius:12px;overflow:hidden;">
        <div style="background:linear-gradient(135deg,#43e97b,#38f9d7);padding:20px;text-align:center;">
            <h2 style="color:white;margin:0;">✅ تم استلام رسالتك</h2>
        </div>
        <div style="padding:24px;">
            <p>مرحباً <strong>{contact.name}</strong>،</p>
            <p>شكراً لتواصلك معنا! تم استلام رسالتك بنجاح وسنرد عليك في أقرب وقت ممكن.</p>
            <div style="background:#f5f5f5;padding:16px;border-radius:8px;margin:16px 0;">
                <p style="margin:0;color:#666;"><strong>رسالتك:</strong> {contact.message[:200]}...</p>
            </div>
            <p>مع أطيب التحيات،<br>فريق Portfolio</p>
        </div>
    </div>"""
    send_email_safe('✅ تم استلام رسالتك - Portfolio', contact.email, html)


def send_welcome_subscriber(email):
    """إرسال رسالة ترحيب للمشترك الجديد"""
    html = f"""
    <div style="font-family:Arial;direction:rtl;max-width:600px;margin:auto;border:1px solid #e0e0e0;border-radius:12px;overflow:hidden;">
        <div style="background:linear-gradient(135deg,#f093fb,#f5576c);padding:20px;text-align:center;">
            <h2 style="color:white;margin:0;">🎉 مرحباً بك في نشرتنا البريدية!</h2>
        </div>
        <div style="padding:24px;">
            <p>شكراً لاشتراكك! ستصلك أحدث المقالات والأخبار التقنية مباشرة.</p>
            <ul>
                <li>📝 مقالات تقنية حصرية</li>
                <li>💡 نصائح ودروس عملية</li>
                <li>🚀 آخر أخبار التقنية</li>
            </ul>
            <p>مع أطيب التحيات،<br>فريق Portfolio</p>
        </div>
    </div>"""
    send_email_safe('🎉 مرحباً بك في نشرتنا البريدية!', email, html)


# ============================================
# 📧 Email API
# ============================================
@app.route('/api/email/test', methods=['POST'])
@admin_required
def test_email():
    """إرسال إيميل تجريبي"""
    data = request.get_json()
    recipient = data.get('email', app.config['ADMIN_EMAIL']) if data else app.config['ADMIN_EMAIL']
    success = send_email_safe(
        '🧪 إيميل تجريبي من Portfolio',
        recipient,
        '<div style="font-family:Arial;direction:rtl;text-align:center;padding:40px;"><h1>✅ نظام الإيميل يعمل بنجاح!</h1><p>تم إرسال هذا الإيميل التجريبي من لوحة تحكم Portfolio.</p></div>'
    )
    if success:
        return jsonify({'success': True, 'message': f'تم إرسال إيميل تجريبي إلى {recipient}'})
    return jsonify({'error': 'فشل إرسال الإيميل. تحقق من إعدادات SMTP'}), 500


@app.route('/api/email/send', methods=['POST'])
@admin_required
def send_custom_email():
    """إرسال إيميل مخصص"""
    data = request.get_json()
    if not data or not data.get('to') or not data.get('subject') or not data.get('body'):
        return jsonify({'error': 'المستلم والموضوع والمحتوى مطلوبين'}), 400

    success = send_email_safe(data['subject'], data['to'], data['body'])
    if success:
        return jsonify({'success': True, 'message': 'تم إرسال الإيميل بنجاح'})
    return jsonify({'error': 'فشل إرسال الإيميل'}), 500


@app.route('/api/email/broadcast', methods=['POST'])
@admin_required
def broadcast_email():
    """إرسال إيميل لكل المشتركين"""
    data = request.get_json()
    if not data or not data.get('subject') or not data.get('body'):
        return jsonify({'error': 'الموضوع والمحتوى مطلوبين'}), 400

    subscribers = Subscriber.query.filter_by(is_active=True).all()
    sent = 0
    failed = 0
    for sub in subscribers:
        if send_email_safe(data['subject'], sub.email, data['body']):
            sent += 1
        else:
            failed += 1

    return jsonify({
        'success': True,
        'message': f'تم الإرسال: {sent} نجح، {failed} فشل',
        'sent': sent,
        'failed': failed,
        'total': len(subscribers)
    })


# ============================================
# 📊 Analytics API
# ============================================
@app.route('/api/analytics/overview', methods=['GET'])
@admin_required
def analytics_overview():
    """إحصائيات شاملة للوحة التحليلات"""
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    year_ago = today - timedelta(days=365)

    # ── الزوار ──
    total_visitors = Visitor.query.count()
    today_visitors = Visitor.query.filter(db.func.date(Visitor.created_at) == today).count()
    week_visitors = Visitor.query.filter(db.func.date(Visitor.created_at) >= week_ago).count()
    month_visitors = Visitor.query.filter(db.func.date(Visitor.created_at) >= month_ago).count()

    # ── الزوار يومياً (آخر 30 يوم) ──
    daily_visitors = []
    for i in range(29, -1, -1):
        day = today - timedelta(days=i)
        count = Visitor.query.filter(db.func.date(Visitor.created_at) == day).count()
        daily_visitors.append({'date': day.isoformat(), 'day': day.strftime('%d/%m'), 'count': count})

    # ── الزوار شهرياً (آخر 12 شهر) ──
    monthly_visitors = []
    months_ar = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
    for i in range(11, -1, -1):
        m_date = today - timedelta(days=i*30)
        m_start = m_date.replace(day=1)
        if m_date.month == 12:
            m_end = m_date.replace(year=m_date.year+1, month=1, day=1)
        else:
            m_end = m_date.replace(month=m_date.month+1, day=1)
        count = Visitor.query.filter(
            db.func.date(Visitor.created_at) >= m_start,
            db.func.date(Visitor.created_at) < m_end
        ).count()
        monthly_visitors.append({'month': months_ar[m_date.month-1], 'count': count})

    # ── أكثر الصفحات زيارة ──
    top_pages = db.session.query(
        Visitor.page, db.func.count(Visitor.id).label('visits')
    ).group_by(Visitor.page).order_by(db.text('visits DESC')).limit(10).all()

    # ── الرسائل ──
    total_contacts = Contact.query.count()
    unread_contacts = Contact.query.filter_by(is_read=False).count()
    contacts_this_month = Contact.query.filter(db.func.date(Contact.created_at) >= month_ago).count()

    # رسائل يومياً (آخر 30 يوم)
    daily_contacts = []
    for i in range(29, -1, -1):
        day = today - timedelta(days=i)
        count = Contact.query.filter(db.func.date(Contact.created_at) == day).count()
        daily_contacts.append({'date': day.isoformat(), 'day': day.strftime('%d/%m'), 'count': count})

    # ── المدونة ──
    total_posts = BlogPost.query.filter_by(is_published=True).count()
    total_comments = BlogComment.query.count()
    total_views = db.session.query(db.func.sum(BlogPost.views)).scalar() or 0
    total_likes = db.session.query(db.func.sum(BlogPost.likes)).scalar() or 0

    # أكثر المقالات مشاهدة
    top_posts = BlogPost.query.filter_by(is_published=True).order_by(
        BlogPost.views.desc()
    ).limit(5).all()

    # مقالات حسب التصنيف
    posts_by_category = db.session.query(
        BlogPost.category, db.func.count(BlogPost.id)
    ).filter_by(is_published=True).group_by(BlogPost.category).all()

    # ── المشتركين ──
    total_subscribers = Subscriber.query.filter_by(is_active=True).count()
    subs_this_month = Subscriber.query.filter(
        db.func.date(Subscriber.created_at) >= month_ago,
        Subscriber.is_active == True
    ).count()

    # مشتركين يومياً (آخر 30 يوم)
    daily_subs = []
    for i in range(29, -1, -1):
        day = today - timedelta(days=i)
        count = Subscriber.query.filter(db.func.date(Subscriber.created_at) == day).count()
        daily_subs.append({'date': day.isoformat(), 'day': day.strftime('%d/%m'), 'count': count})

    # ── المشاريع والشهادات ──
    total_projects = Project.query.count()
    total_testimonials = Testimonial.query.filter_by(is_active=True).count()

    # ── نسب النمو ──
    prev_month_start = month_ago - timedelta(days=30)
    prev_month_visitors = Visitor.query.filter(
        db.func.date(Visitor.created_at) >= prev_month_start,
        db.func.date(Visitor.created_at) < month_ago
    ).count()
    visitor_growth = round(((month_visitors - prev_month_visitors) / max(prev_month_visitors, 1)) * 100, 1)

    prev_month_contacts = Contact.query.filter(
        db.func.date(Contact.created_at) >= prev_month_start,
        db.func.date(Contact.created_at) < month_ago
    ).count()
    contact_growth = round(((contacts_this_month - prev_month_contacts) / max(prev_month_contacts, 1)) * 100, 1)

    return jsonify({
        'visitors': {
            'total': total_visitors,
            'today': today_visitors,
            'week': week_visitors,
            'month': month_visitors,
            'growth': visitor_growth,
            'daily': daily_visitors,
            'monthly': monthly_visitors,
            'top_pages': [{'page': p[0], 'visits': p[1]} for p in top_pages]
        },
        'contacts': {
            'total': total_contacts,
            'unread': unread_contacts,
            'this_month': contacts_this_month,
            'growth': contact_growth,
            'daily': daily_contacts
        },
        'blog': {
            'posts': total_posts,
            'comments': total_comments,
            'views': total_views,
            'likes': total_likes,
            'top_posts': [{'title': p.title, 'views': p.views, 'likes': p.likes, 'slug': p.slug} for p in top_posts],
            'by_category': [{'category': c[0], 'count': c[1]} for c in posts_by_category]
        },
        'subscribers': {
            'total': total_subscribers,
            'this_month': subs_this_month,
            'daily': daily_subs
        },
        'projects': total_projects,
        'testimonials': total_testimonials,
        'summary': {
            'total_visitors': total_visitors,
            'total_contacts': total_contacts,
            'total_posts': total_posts,
            'total_subscribers': total_subscribers
        }
    })


# ============================================
# 📧 Contact API
# ============================================
@app.route('/api/contact', methods=['POST'])
def submit_contact():
    """إرسال رسالة تواصل جديدة"""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'لا توجد بيانات'}), 400

    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    subject = data.get('subject', '').strip()
    message = data.get('message', '').strip()

    # Validation
    errors = []
    if not name or len(name) < 2:
        errors.append('الاسم مطلوب (حرفين على الأقل)')
    if not email or '@' not in email:
        errors.append('البريد الإلكتروني غير صالح')
    if not message or len(message) < 10:
        errors.append('الرسالة مطلوبة (10 أحرف على الأقل)')

    if errors:
        return jsonify({'error': errors}), 400

    contact = Contact(
        name=name,
        email=email,
        subject=subject,
        message=message
    )
    db.session.add(contact)
    db.session.commit()

    # 📧 إرسال إشعارات بريدية
    notify_admin_new_contact(contact)
    send_contact_confirmation(contact)

    return jsonify({
        'success': True,
        'message': 'تم إرسال رسالتك بنجاح! سأرد عليك في أقرب وقت.',
        'contact': contact.to_dict()
    }), 201


@app.route('/api/contacts', methods=['GET'])
@admin_required
def get_contacts():
    """جلب كل الرسائل (أدمن)"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    filter_type = request.args.get('filter', 'all')  # all, unread, starred

    query = Contact.query

    if filter_type == 'unread':
        query = query.filter_by(is_read=False)
    elif filter_type == 'starred':
        query = query.filter_by(is_starred=True)

    contacts = query.order_by(Contact.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    unread_count = Contact.query.filter_by(is_read=False).count()

    return jsonify({
        'contacts': [c.to_dict() for c in contacts.items],
        'total': contacts.total,
        'pages': contacts.pages,
        'current_page': page,
        'unread_count': unread_count
    })


@app.route('/api/contacts/<int:id>', methods=['DELETE'])
@admin_required
def delete_contact(id):
    """حذف رسالة"""
    contact = Contact.query.get_or_404(id)
    db.session.delete(contact)
    db.session.commit()
    return jsonify({'success': True, 'message': 'تم حذف الرسالة'})


@app.route('/api/contacts/<int:id>', methods=['PATCH'])
@admin_required
def update_contact(id):
    """تحديث حالة الرسالة"""
    contact = Contact.query.get_or_404(id)
    data = request.get_json()

    if 'is_read' in data:
        contact.is_read = data['is_read']
    if 'is_starred' in data:
        contact.is_starred = data['is_starred']

    db.session.commit()
    return jsonify({'success': True, 'contact': contact.to_dict()})


# ============================================
# 💼 Projects API
# ============================================
@app.route('/api/projects', methods=['GET'])
def get_projects():
    """جلب كل المشاريع"""
    category = request.args.get('category', 'all')

    query = Project.query
    if category != 'all':
        query = query.filter_by(category=category)

    projects = query.order_by(Project.order.asc(), Project.created_at.desc()).all()
    return jsonify({
        'projects': [p.to_dict() for p in projects],
        'total': len(projects)
    })


@app.route('/api/projects', methods=['POST'])
@admin_required
def create_project():
    """إضافة مشروع جديد"""
    data = request.get_json()

    if not data or not data.get('title') or not data.get('description'):
        return jsonify({'error': 'العنوان والوصف مطلوبان'}), 400

    project = Project(
        title=data['title'],
        description=data['description'],
        short_desc=data.get('short_desc', ''),
        category=data.get('category', 'web'),
        technologies=data.get('technologies', ''),
        icon=data.get('icon', 'fas fa-code'),
        gradient=data.get('gradient', 'linear-gradient(135deg, #667eea, #764ba2)'),
        live_url=data.get('live_url', '#'),
        github_url=data.get('github_url', '#'),
        is_featured=data.get('is_featured', False),
        order=data.get('order', 0)
    )
    db.session.add(project)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'تم إضافة المشروع بنجاح',
        'project': project.to_dict()
    }), 201


@app.route('/api/projects/<int:id>', methods=['PUT'])
@admin_required
def update_project(id):
    """تعديل مشروع"""
    project = Project.query.get_or_404(id)
    data = request.get_json()

    if data.get('title'): project.title = data['title']
    if data.get('description'): project.description = data['description']
    if 'short_desc' in data: project.short_desc = data['short_desc']
    if 'category' in data: project.category = data['category']
    if 'technologies' in data: project.technologies = data['technologies']
    if 'icon' in data: project.icon = data['icon']
    if 'gradient' in data: project.gradient = data['gradient']
    if 'live_url' in data: project.live_url = data['live_url']
    if 'github_url' in data: project.github_url = data['github_url']
    if 'is_featured' in data: project.is_featured = data['is_featured']
    if 'order' in data: project.order = data['order']

    db.session.commit()
    return jsonify({'success': True, 'project': project.to_dict()})


@app.route('/api/projects/<int:id>', methods=['DELETE'])
@admin_required
def delete_project(id):
    """حذف مشروع"""
    project = Project.query.get_or_404(id)
    db.session.delete(project)
    db.session.commit()
    return jsonify({'success': True, 'message': 'تم حذف المشروع'})


# ============================================
# ⭐ Testimonials API
# ============================================
@app.route('/api/testimonials', methods=['GET'])
def get_testimonials():
    """جلب آراء العملاء"""
    testimonials = Testimonial.query.filter_by(is_active=True).order_by(
        Testimonial.created_at.desc()
    ).all()
    return jsonify({
        'testimonials': [t.to_dict() for t in testimonials],
        'total': len(testimonials)
    })


@app.route('/api/testimonials', methods=['POST'])
@admin_required
def create_testimonial():
    """إضافة رأي عميل"""
    data = request.get_json()

    if not data or not data.get('name') or not data.get('text'):
        return jsonify({'error': 'الاسم والنص مطلوبان'}), 400

    testimonial = Testimonial(
        name=data['name'],
        role=data.get('role', ''),
        text=data['text'],
        rating=data.get('rating', 5.0),
        icon=data.get('icon', 'fas fa-user')
    )
    db.session.add(testimonial)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'تم إضافة الرأي بنجاح',
        'testimonial': testimonial.to_dict()
    }), 201


@app.route('/api/testimonials/<int:id>', methods=['DELETE'])
@admin_required
def delete_testimonial(id):
    """حذف رأي عميل"""
    testimonial = Testimonial.query.get_or_404(id)
    db.session.delete(testimonial)
    db.session.commit()
    return jsonify({'success': True, 'message': 'تم الحذف'})


# ============================================
# 🛠️ Services API
# ============================================
@app.route('/api/services', methods=['GET'])
def get_services():
    """جلب كل الخدمات"""
    services = Service.query.order_by(Service.order.asc()).all()
    return jsonify({
        'services': [s.to_dict() for s in services],
        'total': len(services)
    })


@app.route('/api/services', methods=['POST'])
@admin_required
def create_service():
    """إضافة خدمة"""
    data = request.get_json()
    if not data or not data.get('title'):
        return jsonify({'error': 'عنوان الخدمة مطلوب'}), 400

    service = Service(
        title=data['title'],
        description=data.get('description', ''),
        icon=data.get('icon', 'fas fa-code'),
        order=data.get('order', 0)
    )
    db.session.add(service)
    db.session.commit()
    return jsonify({'success': True, 'service': service.to_dict()}), 201


@app.route('/api/services/<int:id>', methods=['DELETE'])
@admin_required
def delete_service(id):
    """حذف خدمة"""
    service = Service.query.get_or_404(id)
    db.session.delete(service)
    db.session.commit()
    return jsonify({'success': True, 'message': 'تم حذف الخدمة'})


# ============================================
# 📰 Newsletter API
# ============================================
@app.route('/api/newsletter', methods=['POST'])
def subscribe_newsletter():
    """الاشتراك في النشرة البريدية"""
    data = request.get_json()
    email = data.get('email', '').strip() if data else ''

    if not email or '@' not in email:
        return jsonify({'error': 'البريد الإلكتروني غير صالح'}), 400

    existing = Subscriber.query.filter_by(email=email).first()
    if existing:
        if existing.is_active:
            return jsonify({'message': 'أنت مشترك بالفعل!'}), 200
        else:
            existing.is_active = True
            db.session.commit()
            return jsonify({'success': True, 'message': 'تم إعادة تفعيل اشتراكك!'})

    subscriber = Subscriber(email=email)
    db.session.add(subscriber)
    db.session.commit()

    # 📧 إرسال رسالة ترحيب
    send_welcome_subscriber(email)

    return jsonify({
        'success': True,
        'message': 'تم الاشتراك بنجاح! شكراً لك.'
    }), 201


@app.route('/api/subscribers', methods=['GET'])
@admin_required
def get_subscribers():
    """جلب كل المشتركين (أدمن)"""
    subscribers = Subscriber.query.filter_by(is_active=True).order_by(
        Subscriber.created_at.desc()
    ).all()
    return jsonify({
        'subscribers': [s.to_dict() for s in subscribers],
        'total': len(subscribers)
    })


# ============================================
# 📊 Statistics API
# ============================================
@app.route('/api/visitor', methods=['POST'])
def track_visitor():
    """تسجيل زيارة جديدة"""
    visitor = Visitor(
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent', '')[:500],
        page=request.json.get('page', '/') if request.json else '/',
        referrer=request.referrer or ''
    )
    db.session.add(visitor)
    db.session.commit()
    return jsonify({'success': True}), 201


@app.route('/api/stats', methods=['GET'])
@admin_required
def get_stats():
    """إحصائيات الموقع الشاملة"""
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)

    # Total counts
    total_contacts = Contact.query.count()
    unread_contacts = Contact.query.filter_by(is_read=False).count()
    total_projects = Project.query.count()
    total_testimonials = Testimonial.query.count()
    total_subscribers = Subscriber.query.filter_by(is_active=True).count()
    total_visitors = Visitor.query.count()

    # Today visitors
    today_visitors = Visitor.query.filter(
        db.func.date(Visitor.created_at) == today
    ).count()

    # This week visitors
    week_visitors = Visitor.query.filter(
        db.func.date(Visitor.created_at) >= week_ago
    ).count()

    # This month visitors
    month_visitors = Visitor.query.filter(
        db.func.date(Visitor.created_at) >= month_ago
    ).count()

    # Recent contacts
    recent_contacts = Contact.query.order_by(
        Contact.created_at.desc()
    ).limit(5).all()

    # Daily visitors for chart (last 7 days)
    daily_visitors = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = Visitor.query.filter(
            db.func.date(Visitor.created_at) == day
        ).count()
        daily_visitors.append({
            'date': day.isoformat(),
            'count': count
        })

    # Blog stats
    total_posts = BlogPost.query.filter_by(is_published=True).count()
    total_comments = BlogComment.query.count()
    total_blog_views = db.session.query(db.func.sum(BlogPost.views)).scalar() or 0
    total_blog_likes = db.session.query(db.func.sum(BlogPost.likes)).scalar() or 0

    return jsonify({
        'contacts': {
            'total': total_contacts,
            'unread': unread_contacts
        },
        'projects': total_projects,
        'testimonials': total_testimonials,
        'subscribers': total_subscribers,
        'visitors': {
            'total': total_visitors,
            'today': today_visitors,
            'week': week_visitors,
            'month': month_visitors,
            'daily': daily_visitors
        },
        'blog': {
            'posts': total_posts,
            'comments': total_comments,
            'views': total_blog_views,
            'likes': total_blog_likes
        },
        'recent_contacts': [c.to_dict() for c in recent_contacts]
    })


# ============================================
# 🔐 Admin Authentication API
# ============================================
@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """تسجيل دخول الأدمن"""
    data = request.get_json()
    username = data.get('username', '').strip() if data else ''
    password = data.get('password', '') if data else ''

    if not username or not password:
        return jsonify({'error': 'اسم المستخدم وكلمة المرور مطلوبان'}), 400

    admin = Admin.query.filter_by(username=username).first()

    if admin and admin.check_password(password):
        session.permanent = True
        session['admin_id'] = admin.id
        session['admin_username'] = admin.username
        return jsonify({
            'success': True,
            'message': f'مرحباً {admin.username}!',
            'admin': admin.to_dict()
        })
    else:
        return jsonify({'error': 'بيانات الدخول غير صحيحة'}), 401


@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    """تسجيل خروج الأدمن"""
    session.clear()
    return jsonify({'success': True, 'message': 'تم تسجيل الخروج'})


@app.route('/api/admin/check', methods=['GET'])
def check_admin():
    """التحقق من حالة تسجيل الدخول"""
    if 'admin_id' in session:
        admin = Admin.query.get(session['admin_id'])
        if admin:
            return jsonify({'authenticated': True, 'admin': admin.to_dict()})
    return jsonify({'authenticated': False}), 401


# ============================================
# 📝 Blog API
# ============================================
import re as regex_module

def generate_slug(title):
    """إنشاء slug من العنوان"""
    slug = title.lower().strip()
    slug = regex_module.sub(r'[^\w\s-]', '', slug)
    slug = regex_module.sub(r'[\s_]+', '-', slug)
    slug = regex_module.sub(r'-+', '-', slug).strip('-')
    if not slug:
        slug = f"post-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    existing = BlogPost.query.filter_by(slug=slug).first()
    if existing:
        slug = f"{slug}-{datetime.utcnow().strftime('%H%M%S')}"
    return slug


@app.route('/api/blog/posts', methods=['GET'])
def get_blog_posts():
    """جلب المقالات مع بحث وفلترة وتصفح"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 9, type=int)
    category = request.args.get('category', 'all')
    search = request.args.get('search', '').strip()
    tag = request.args.get('tag', '').strip()
    featured = request.args.get('featured', None)

    query = BlogPost.query.filter_by(is_published=True)

    if category != 'all':
        query = query.filter_by(category=category)
    if search:
        query = query.filter(
            db.or_(
                BlogPost.title.contains(search),
                BlogPost.excerpt.contains(search),
                BlogPost.content.contains(search),
                BlogPost.tags.contains(search)
            )
        )
    if tag:
        query = query.filter(BlogPost.tags.contains(tag))
    if featured:
        query = query.filter_by(is_featured=True)

    posts = query.order_by(BlogPost.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    # Get all categories with counts
    categories = db.session.query(
        BlogPost.category, db.func.count(BlogPost.id)
    ).filter_by(is_published=True).group_by(BlogPost.category).all()

    return jsonify({
        'posts': [p.to_dict(include_content=False) for p in posts.items],
        'total': posts.total,
        'pages': posts.pages,
        'current_page': page,
        'categories': [{'name': c[0], 'count': c[1]} for c in categories]
    })


@app.route('/api/blog/posts/<slug>', methods=['GET'])
def get_blog_post(slug):
    """جلب مقالة واحدة بالـ slug"""
    post = BlogPost.query.filter_by(slug=slug, is_published=True).first_or_404()
    post.views += 1
    db.session.commit()

    # Get related posts (same category)
    related = BlogPost.query.filter(
        BlogPost.category == post.category,
        BlogPost.id != post.id,
        BlogPost.is_published == True
    ).order_by(db.func.random()).limit(3).all()

    return jsonify({
        'post': post.to_dict(),
        'comments': [c.to_dict() for c in post.comments if c.is_approved],
        'related': [p.to_dict(include_content=False) for p in related]
    })


@app.route('/api/blog/posts', methods=['POST'])
@admin_required
def create_blog_post():
    """إضافة مقالة جديدة"""
    data = request.get_json()
    if not data or not data.get('title') or not data.get('content'):
        return jsonify({'error': 'العنوان والمحتوى مطلوبان'}), 400

    slug = data.get('slug') or generate_slug(data['title'])

    # Calculate reading time (~200 words/min for Arabic)
    word_count = len(data['content'].split())
    reading_time = max(1, round(word_count / 200))

    post = BlogPost(
        title=data['title'],
        slug=slug,
        excerpt=data.get('excerpt', data['content'][:200] + '...'),
        content=data['content'],
        category=data.get('category', 'عام'),
        tags=data.get('tags', ''),
        icon=data.get('icon', 'fas fa-file-alt'),
        gradient=data.get('gradient', 'linear-gradient(135deg, #667eea, #764ba2)'),
        is_published=data.get('is_published', True),
        is_featured=data.get('is_featured', False),
        reading_time=reading_time
    )
    db.session.add(post)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'تم نشر المقالة بنجاح!',
        'post': post.to_dict()
    }), 201


@app.route('/api/blog/posts/<int:id>', methods=['PUT'])
@admin_required
def update_blog_post(id):
    """تعديل مقالة"""
    post = BlogPost.query.get_or_404(id)
    data = request.get_json()

    if data.get('title'): post.title = data['title']
    if data.get('content'):
        post.content = data['content']
        post.reading_time = max(1, round(len(data['content'].split()) / 200))
    if 'excerpt' in data: post.excerpt = data['excerpt']
    if 'category' in data: post.category = data['category']
    if 'tags' in data: post.tags = data['tags']
    if 'icon' in data: post.icon = data['icon']
    if 'gradient' in data: post.gradient = data['gradient']
    if 'is_published' in data: post.is_published = data['is_published']
    if 'is_featured' in data: post.is_featured = data['is_featured']
    if 'slug' in data: post.slug = data['slug']

    post.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify({'success': True, 'post': post.to_dict()})


@app.route('/api/blog/posts/<int:id>', methods=['DELETE'])
@admin_required
def delete_blog_post(id):
    """حذف مقالة"""
    post = BlogPost.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()
    return jsonify({'success': True, 'message': 'تم حذف المقالة'})


@app.route('/api/blog/categories', methods=['GET'])
def get_blog_categories():
    """جلب كل التصنيفات"""
    categories = db.session.query(
        BlogPost.category, db.func.count(BlogPost.id)
    ).filter_by(is_published=True).group_by(BlogPost.category).all()

    return jsonify({
        'categories': [{'name': c[0], 'count': c[1]} for c in categories]
    })


@app.route('/api/blog/posts/<int:id>/comments', methods=['GET'])
def get_post_comments(id):
    """جلب تعليقات مقالة"""
    post = BlogPost.query.get_or_404(id)
    comments = BlogComment.query.filter_by(
        post_id=id, is_approved=True
    ).order_by(BlogComment.created_at.desc()).all()
    return jsonify({
        'comments': [c.to_dict() for c in comments],
        'total': len(comments)
    })


@app.route('/api/blog/posts/<int:id>/comment', methods=['POST'])
def add_comment(id):
    """إضافة تعليق على مقالة"""
    post = BlogPost.query.get_or_404(id)
    data = request.get_json()

    if not data:
        return jsonify({'error': 'لا توجد بيانات'}), 400

    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    content = data.get('content', '').strip()

    errors = []
    if not name or len(name) < 2:
        errors.append('الاسم مطلوب')
    if not email or '@' not in email:
        errors.append('البريد الإلكتروني غير صالح')
    if not content or len(content) < 3:
        errors.append('التعليق مطلوب')

    if errors:
        return jsonify({'error': errors}), 400

    comment = BlogComment(
        post_id=id,
        name=name,
        email=email,
        content=content
    )
    db.session.add(comment)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'تم إضافة تعليقك بنجاح!',
        'comment': comment.to_dict()
    }), 201


@app.route('/api/blog/comments/<int:id>', methods=['DELETE'])
@admin_required
def delete_comment(id):
    """حذف تعليق"""
    comment = BlogComment.query.get_or_404(id)
    db.session.delete(comment)
    db.session.commit()
    return jsonify({'success': True, 'message': 'تم حذف التعليق'})


@app.route('/api/blog/posts/<int:id>/like', methods=['POST'])
def like_post(id):
    """إعجاب بمقالة"""
    post = BlogPost.query.get_or_404(id)
    post.likes += 1
    db.session.commit()
    return jsonify({'success': True, 'likes': post.likes})


# ============================================
# 🌱 Database Initialization & Seed Data
# ============================================
def seed_database():
    """إضافة بيانات افتراضية عند أول تشغيل"""

    # Create default admin
    if not Admin.query.first():
        admin = Admin(
            username='admin',
            email='admin@portfolio.com'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        print("✅ تم إنشاء حساب الأدمن: admin / admin123")

    # Seed Projects
    if not Project.query.first():
        projects = [
            Project(
                title='متجر إلكتروني',
                description='متجر إلكتروني متكامل مع نظام سلة تسوق ذكي، بوابة دفع آمنة، لوحة تحكم للمشرف، ونظام تتبع الطلبات.',
                short_desc='متجر كامل مع سلة تسوق ونظام دفع',
                category='web',
                technologies='React,Node.js,MongoDB,Stripe,Redux',
                icon='fas fa-shopping-cart',
                gradient='linear-gradient(135deg, #667eea, #764ba2)',
                order=1
            ),
            Project(
                title='مدونة شخصية',
                description='مدونة عصرية بتصميم بسيط وأنيق مع نظام إدارة محتوى كامل، دعم Markdown، نظام تعليقات.',
                short_desc='مدونة عصرية مع نظام إدارة محتوى',
                category='design',
                technologies='Vue.js,Firebase,Vuex,Markdown,PWA',
                icon='fas fa-blog',
                gradient='linear-gradient(135deg, #f093fb, #f5576c)',
                order=2
            ),
            Project(
                title='لوحة تحكم',
                description='داشبورد تفاعلي متقدم لإدارة وتحليل البيانات مع رسوم بيانية ديناميكية وتقارير قابلة للتصدير.',
                short_desc='داشبورد تفاعلي لإدارة البيانات',
                category='app',
                technologies='Angular,D3.js,TypeScript,RxJS,NgRx',
                icon='fas fa-chart-line',
                gradient='linear-gradient(135deg, #4facfe, #00f2fe)',
                order=3
            ),
            Project(
                title='منصة تعليمية',
                description='منصة تعليم إلكتروني شاملة مع نظام فيديوهات، اختبارات تفاعلية، شهادات إتمام.',
                short_desc='منصة تعليم إلكتروني مع فيديوهات',
                category='web',
                technologies='Next.js,MongoDB,AWS S3,Prisma,Tailwind',
                icon='fas fa-graduation-cap',
                gradient='linear-gradient(135deg, #43e97b, #38f9d7)',
                order=4
            )
        ]
        db.session.add_all(projects)
        print("✅ تم إضافة المشاريع الافتراضية")

    # Seed Testimonials
    if not Testimonial.query.first():
        testimonials = [
            Testimonial(
                name='محمد عبدالله',
                role='مدير شركة تقنية',
                text='عمل احترافي جداً! أحمد نفّذ مشروع المتجر الإلكتروني بجودة عالية وفي الوقت المحدد.',
                rating=5.0,
                icon='fas fa-user-tie'
            ),
            Testimonial(
                name='سارة أحمد',
                role='مؤسسة منصة تعليمية',
                text='تعاملت مع أحمد في بناء منصة تعليمية وكانت النتيجة أفضل من المتوقع.',
                rating=5.0,
                icon='fas fa-user-graduate'
            ),
            Testimonial(
                name='خالد الحسن',
                role='رائد أعمال',
                text='أحمد مطور موهوب ومحترف. قام بتطوير لوحة تحكم متقدمة لشركتنا بتصميم عصري.',
                rating=4.5,
                icon='fas fa-user-astronaut'
            ),
            Testimonial(
                name='فاطمة علي',
                role='صاحبة مشروع تجاري',
                text='خدمة ممتازة من البداية للنهاية. الموقع يعمل بكفاءة عالية وتصميمه مبهر.',
                rating=5.0,
                icon='fas fa-user-shield'
            )
        ]
        db.session.add_all(testimonials)
        print("✅ تم إضافة آراء العملاء الافتراضية")

    # Seed Services
    if not Service.query.first():
        services = [
            Service(title='تطوير المواقع', description='بناء مواقع ويب متجاوبة وسريعة باستخدام أحدث التقنيات.', icon='fas fa-laptop-code', order=1),
            Service(title='تصميم UI/UX', description='تصميم واجهات مستخدم جذابة وتجربة مستخدم سلسة.', icon='fas fa-paint-brush', order=2),
            Service(title='تطبيقات الجوال', description='تطوير تطبيقات جوال هجينة تعمل على أندرويد و iOS.', icon='fas fa-mobile-alt', order=3),
            Service(title='تحسين SEO', description='تحسين ظهور موقعك في محركات البحث وزيادة الزيارات.', icon='fas fa-search', order=4),
        ]
        db.session.add_all(services)
        print("✅ تم إضافة الخدمات الافتراضية")

    # Seed Blog Posts
    if not BlogPost.query.first():
        blog_posts = [
            BlogPost(
                title='دليلك الشامل لتعلم React.js في 2024',
                slug='learn-react-2024',
                excerpt='تعلم React.js من الصفر حتى الاحتراف مع هذا الدليل الشامل الذي يغطي كل المفاهيم الأساسية والمتقدمة.',
                content='''<h2>مقدمة عن React.js</h2>
<p>React.js هي مكتبة JavaScript مفتوحة المصدر لبناء واجهات المستخدم، طورتها شركة Meta (فيسبوك سابقاً). تعتبر من أكثر المكتبات شعبية في عالم تطوير الويب.</p>

<h2>لماذا React؟</h2>
<ul>
<li><strong>Virtual DOM:</strong> أداء عالي وتحديثات سريعة</li>
<li><strong>Component-Based:</strong> إعادة استخدام المكونات</li>
<li><strong>مجتمع كبير:</strong> آلاف المكتبات والأدوات المساعدة</li>
<li><strong>سوق العمل:</strong> طلب كبير على مطوري React</li>
</ul>

<h2>المتطلبات الأساسية</h2>
<p>قبل البدء في تعلم React، تأكد من إتقانك لـ:</p>
<ol>
<li>HTML و CSS</li>
<li>JavaScript (ES6+)</li>
<li>أساسيات Git</li>
</ol>

<h2>خطوات التعلم</h2>
<h3>1. فهم JSX</h3>
<p>JSX هي صيغة تسمح لك بكتابة HTML داخل JavaScript. تبدو مثل HTML لكنها في الحقيقة JavaScript.</p>

<h3>2. المكونات (Components)</h3>
<p>المكونات هي اللبنات الأساسية في React. يمكنك بناء واجهات معقدة من مكونات بسيطة.</p>

<h3>3. الحالة (State) والخصائص (Props)</h3>
<p>State هي البيانات المتغيرة داخل المكون، بينما Props هي البيانات المُمررة من مكون أب لمكون ابن.</p>

<h3>4. Hooks</h3>
<p>useState, useEffect, useContext وغيرها من الـ Hooks الأساسية التي تحتاجها.</p>

<h2>الخلاصة</h2>
<p>React أداة قوية ومرنة. ابدأ بالأساسيات وتدرج في التعلم، ومارس كثيراً ببناء مشاريع حقيقية.</p>''',
                category='برمجة',
                tags='React,JavaScript,Frontend,تطوير ويب',
                icon='fab fa-react',
                gradient='linear-gradient(135deg, #61dafb, #764ba2)',
                is_featured=True,
                reading_time=8
            ),
            BlogPost(
                title='أفضل 10 ممارسات لتصميم UI/UX ناجح',
                slug='ui-ux-best-practices',
                excerpt='اكتشف أهم الممارسات التي يتبعها المصممون المحترفون لإنشاء تجارب مستخدم لا تُنسى.',
                content='''<h2>أهمية تصميم UI/UX</h2>
<p>تصميم واجهة المستخدم وتجربة المستخدم هو العامل الأساسي في نجاح أي منتج رقمي. التصميم الجيد يزيد من رضا المستخدمين ومعدل التحويل.</p>

<h2>الممارسات العشر</h2>

<h3>1. البساطة أولاً</h3>
<p>أبسط التصميمات هي الأكثر فعالية. تخلص من كل عنصر لا يخدم هدفاً واضحاً.</p>

<h3>2. التناسق في التصميم</h3>
<p>استخدم نظام تصميم موحد (Design System) يشمل الألوان والخطوط والمسافات.</p>

<h3>3. التسلسل البصري</h3>
<p>وجّه عين المستخدم بترتيب العناصر حسب أهميتها باستخدام الحجم واللون والموقع.</p>

<h3>4. الاستجابة والتكيف</h3>
<p>صمم لجميع الأجهزة: موبايل، تابلت، وسطح المكتب.</p>

<h3>5. سرعة التحميل</h3>
<p>المستخدم لن ينتظر أكثر من 3 ثوانٍ. حسّن الأداء دائماً.</p>

<h3>6. إمكانية الوصول (Accessibility)</h3>
<p>تأكد من أن تصميمك يمكن استخدامه من الجميع بما فيهم ذوي الاحتياجات الخاصة.</p>

<h3>7. التغذية الراجعة</h3>
<p>أعطِ المستخدم تأكيداً فورياً عند كل تفاعل.</p>

<h3>8. اختبار المستخدمين</h3>
<p>اختبر تصميمك مع مستخدمين حقيقيين واجمع ملاحظاتهم.</p>

<h3>9. المساحات البيضاء</h3>
<p>لا تخف من الفراغ. المساحات البيضاء تحسن القراءة والتركيز.</p>

<h3>10. الألوان والمشاعر</h3>
<p>اختر ألوانك بعناية لأنها تؤثر على مشاعر المستخدم وقراراته.</p>''',
                category='تصميم',
                tags='UI,UX,تصميم,واجهات',
                icon='fas fa-palette',
                gradient='linear-gradient(135deg, #f093fb, #f5576c)',
                is_featured=True,
                reading_time=6
            ),
            BlogPost(
                title='كيف تبني API احترافي باستخدام Python Flask',
                slug='python-flask-api',
                excerpt='تعلم بناء RESTful API متكامل باستخدام Python و Flask مع أفضل الممارسات الأمنية.',
                content='''<h2>ما هو REST API؟</h2>
<p>REST API هو واجهة برمجية تتبع مبادئ REST المعمارية، وتسمح للتطبيقات بالتواصل مع بعضها عبر بروتوكول HTTP.</p>

<h2>لماذا Flask؟</h2>
<p>Flask هو إطار عمل خفيف ومرن لبايثون. سهل التعلم وقوي بما يكفي لبناء تطبيقات حقيقية.</p>

<h2>بناء أول API</h2>
<h3>1. التثبيت</h3>
<p>ابدأ بتثبيت Flask عبر pip وإنشاء بنية المشروع.</p>

<h3>2. إنشاء التطبيق</h3>
<p>أنشئ ملف app.py واستورد Flask ثم أنشئ أول route.</p>

<h3>3. قاعدة البيانات</h3>
<p>استخدم SQLAlchemy كـ ORM للتعامل مع قاعدة البيانات بسهولة.</p>

<h3>4. المصادقة</h3>
<p>أضف نظام مصادقة باستخدام JWT أو Sessions لحماية الـ endpoints.</p>

<h3>5. التحقق من البيانات</h3>
<p>تحقق من كل البيانات المُدخلة قبل حفظها في قاعدة البيانات.</p>

<h2>نصائح مهمة</h2>
<ul>
<li>استخدم HTTP Status Codes الصحيحة</li>
<li>أضف Rate Limiting لمنع الإساءة</li>
<li>وثّق الـ API باستخدام Swagger</li>
<li>اكتب Unit Tests لكل endpoint</li>
</ul>''',
                category='برمجة',
                tags='Python,Flask,API,Backend,بايثون',
                icon='fab fa-python',
                gradient='linear-gradient(135deg, #4facfe, #00f2fe)',
                is_featured=False,
                reading_time=7
            ),
            BlogPost(
                title='مستقبل الذكاء الاصطناعي في تطوير الويب',
                slug='ai-web-development',
                excerpt='كيف يغير الذكاء الاصطناعي طريقة بناء المواقع والتطبيقات؟ نظرة على الحاضر والمستقبل.',
                content='''<h2>ثورة الذكاء الاصطناعي</h2>
<p>الذكاء الاصطناعي يُحدث تحولاً جذرياً في كل المجالات، وتطوير الويب ليس استثناءً. من أدوات كتابة الكود إلى التصميم الآلي.</p>

<h2>أدوات AI في التطوير</h2>
<h3>1. GitHub Copilot</h3>
<p>مساعد برمجي ذكي يقترح كوداً كاملاً أثناء الكتابة.</p>

<h3>2. ChatGPT / Claude</h3>
<p>نماذج لغوية تساعد في حل المشاكل البرمجية وشرح المفاهيم.</p>

<h3>3. أدوات التصميم الذكية</h3>
<p>Figma AI, Midjourney وغيرها لتوليد تصاميم احترافية.</p>

<h2>تأثير AI على المطورين</h2>
<p>AI لن يحل محل المطورين بل سيزيد إنتاجيتهم. المطور الذي يستخدم AI سيتفوق على من لا يستخدمه.</p>

<h2>ماذا يجب أن تتعلم؟</h2>
<ul>
<li>أساسيات Machine Learning</li>
<li>استخدام APIs الذكاء الاصطناعي</li>
<li>Prompt Engineering</li>
<li>دمج AI في مشاريعك</li>
</ul>''',
                category='تقنية',
                tags='AI,ذكاء اصطناعي,مستقبل,تقنية',
                icon='fas fa-robot',
                gradient='linear-gradient(135deg, #43e97b, #38f9d7)',
                is_featured=True,
                reading_time=5
            ),
            BlogPost(
                title='دليل شامل لأمن تطبيقات الويب',
                slug='web-security-guide',
                excerpt='تعرف على أشهر الثغرات الأمنية وكيف تحمي تطبيقك منها بممارسات عملية.',
                content='''<h2>أهمية أمن الويب</h2>
<p>أمن تطبيقات الويب ليس رفاهية بل ضرورة. اختراق واحد يمكن أن يدمر سمعتك ويفقدك ثقة عملائك.</p>

<h2>أشهر الثغرات (OWASP Top 10)</h2>

<h3>1. SQL Injection</h3>
<p>حقن أوامر SQL عبر المدخلات غير المُعقمة. الحل: استخدم Parameterized Queries.</p>

<h3>2. XSS (Cross-Site Scripting)</h3>
<p>حقن سكربتات ضارة في الصفحات. الحل: عقّم كل المخرجات.</p>

<h3>3. CSRF</h3>
<p>تنفيذ عمليات بدون موافقة المستخدم. الحل: استخدم CSRF Tokens.</p>

<h3>4. Authentication Broken</h3>
<p>ضعف في نظام المصادقة. الحل: كلمات مرور قوية + 2FA.</p>

<h2>نصائح عملية</h2>
<ul>
<li>شفّر كل البيانات الحساسة</li>
<li>استخدم HTTPS دائماً</li>
<li>حدّث المكتبات باستمرار</li>
<li>طبّق مبدأ أقل الصلاحيات</li>
<li>سجّل كل الأحداث الأمنية</li>
</ul>''',
                category='أمن معلومات',
                tags='أمن,Security,OWASP,حماية',
                icon='fas fa-shield-alt',
                gradient='linear-gradient(135deg, #fa709a, #fee140)',
                is_featured=False,
                reading_time=6
            ),
            BlogPost(
                title='كيف تبدأ مشروعك البرمجي كـ Freelancer',
                slug='freelancer-guide',
                excerpt='دليل عملي للانطلاق في عالم العمل الحر كمطور ويب وبناء مسيرة مهنية ناجحة.',
                content='''<h2>لماذا العمل الحر؟</h2>
<p>العمل الحر يمنحك حرية اختيار مشاريعك وأوقات عملك ومكانك. لكنه يحتاج انضباطاً ذاتياً وتخطيطاً جيداً.</p>

<h2>خطوات البداية</h2>

<h3>1. بناء Portfolio قوي</h3>
<p>أنشئ موقعاً شخصياً يعرض أعمالك ومهاراتك بشكل احترافي.</p>

<h3>2. اختيار المنصة المناسبة</h3>
<p>سجّل في منصات مثل Upwork, Freelancer, مستقل, خمسات.</p>

<h3>3. التسعير الصحيح</h3>
<p>لا تقلل من قيمة عملك. ابحث عن أسعار السوق وسعّر بناءً على القيمة.</p>

<h3>4. التواصل المحترف</h3>
<p>تواصل بوضوح مع العملاء وضع توقعات واقعية.</p>

<h3>5. إدارة الوقت</h3>
<p>استخدم أدوات مثل Trello و Toggl لتنظيم مهامك وتتبع وقتك.</p>

<h2>أخطاء يجب تجنبها</h2>
<ul>
<li>قبول كل المشاريع بدون تقييم</li>
<li>عدم توقيع عقود</li>
<li>تجاهل التسويق الذاتي</li>
<li>إهمال التعلم المستمر</li>
</ul>''',
                category='مهني',
                tags='Freelance,عمل حر,مهنة,نصائح',
                icon='fas fa-briefcase',
                gradient='linear-gradient(135deg, #a18cd1, #fbc2eb)',
                is_featured=False,
                reading_time=5
            )
        ]
        db.session.add_all(blog_posts)
        print("✅ تم إضافة مقالات المدونة الافتراضية")

    db.session.commit()


# ============================================
# 🚀 Run Application
# ============================================
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_database()
        print("\n" + "=" * 50)
        print("🚀 السيرفر شغال على: http://localhost:5000")
        print("🔐 لوحة التحكم: http://localhost:5000/admin")
        print("👤 أدمن: admin / admin123")
        print("=" * 50 + "\n")

    app.run(debug=True, port=5000)
