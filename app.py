import sqlite3
from flask import Flask, render_template, request, redirect, session, flash, jsonify
import os
from dotenv import load_dotenv
import requests
from werkzeug.utils import secure_filename
import uuid
import base64
import json
import threading
import schedule
import time
import random
from datetime import datetime, timedelta
import pytz
from linkedin_integration import linkedin_api, is_linkedin_configured, post_to_linkedin_with_retry
from instagram_integration import instagram_api, is_instagram_configured, post_to_instagram_with_retry

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'momentum_secret_key_2024')

# Enable hot reloading for development
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

DATABASE = 'momentum.db'

# File upload configuration
UPLOAD_FOLDER = '/tmp/momentum_uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Custom Jinja2 filter for JSON parsing
@app.template_filter('from_json')
def from_json_filter(value):
    """Parse JSON string to Python object"""
    if not value:
        return None
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return None

# Static file routes
@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve static files from the static directory"""
    return send_from_directory('static', filename)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'mp4', 'avi', 'mov', 'webm', 'mkv'}

# Valid admin credentials
ADMIN_USERS = {
    'sabbari': 'momentum123',
    'admin': 'admin123',
    'momentum': 'social2024'
}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def upload_to_imgbb(file_path, api_key):
    """Upload file to ImgBB API v1 and return URL"""
    try:
        with open(file_path, 'rb') as f:
            # ImgBB API v1 endpoint
            url = "https://api.imgbb.com/1/upload"
            
            # Prepare the payload - ImgBB accepts base64 encoding
            payload = {
                "key": api_key,
                "image": base64.b64encode(f.read())
            }
            
            response = requests.post(url, data=payload, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    return data['data']['url']  # Direct image URL
                else:
                    raise Exception(f"ImgBB upload failed: {data.get('error', {}).get('message', 'Unknown error')}")
            else:
                raise Exception(f"ImgBB HTTP error: {response.status_code}")
                
    except Exception as e:
        print(f"ImgBB upload error: {str(e)}")
        return None

def generate_ai_image_pollinations(prompt):
    """Ultra-fast image generation using Pollinations API with optimized settings"""
    try:
        # Simple prompt cleaning for speed
        clean_prompt = prompt.replace(' ', '%20')
        clean_prompt = ''.join(c for c in clean_prompt if c.isalnum() or c in ['%', '2', '0', '_', '-'])
        
        # Optimized Pollinations API URL for maximum speed
        image_url = f"https://image.pollinations.ai/prompt/{clean_prompt}?width=512&height=512&nologo=true&enhance=true"
        
        print(f"🔗 Generating image: {image_url}")
        
        # Ultra-fast check with minimal timeout
        response = requests.head(image_url, timeout=3)
        if response.status_code == 200:
            # Add timestamp for uniqueness
            final_url = f"{image_url}&t={int(time.time())}"
            print(f"✅ Image generated successfully")
            return final_url
        else:
            print(f"❌ Image generation failed: {response.status_code}")
            return None
        
    except Exception as e:
        print(f"❌ Image generation error: {e}")
        return None

def upload_generated_image_to_imgbb(image_url):
    """Fast ImgBB upload for permanent storage - Optimized for speed"""
    try:
        imgbb_api_key = os.getenv('IMGBB_API_KEY')
        if not imgbb_api_key or imgbb_api_key in ['temp_key_for_demo', 'your_imgbb_api_key_here']:
            print("⚠️ ImgBB API key not found - using original URL")
            return image_url
        
        print(f"🔄 Uploading to ImgBB...")
        
        # Download image with optimized timeout
        response = requests.get(image_url, timeout=15)
        if response.status_code != 200:
            return image_url
        
        # Upload to ImgBB with faster timeout
        upload_url = "https://api.imgbb.com/1/upload"
        payload = {
            "key": imgbb_api_key,
            "image": base64.b64encode(response.content).decode('utf-8')
        }
        
        upload_response = requests.post(upload_url, data=payload, timeout=20)
        
        if upload_response.status_code == 200:
            data = upload_response.json()
            if data.get('success'):
                print(f"✅ ImgBB upload successful")
                return data['data']['url']
        
        print(f"⚠️ ImgBB upload failed, using original URL")
        return image_url
        
    except Exception as e:
        print(f"❌ ImgBB upload error: {e}")
        return image_url

def upload_to_free_storage(file_path):
    """Upload file using ImgBB API v1"""
    api_key = os.getenv('IMGBB_API_KEY')
    
    if not api_key or api_key == 'temp_key_for_demo':
        print("⚠️ ImgBB API key not found - upload will fail")
        return None
    
    # Only use ImgBB for images
    if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
        return upload_to_imgbb(file_path, api_key)
    
    # For videos, try file.io as fallback
    try:
        with open(file_path, 'rb') as f:
            response = requests.post('https://file.io', files={'file': f}, timeout=60)
            
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                return data.get('link')
    except Exception as e:
        print(f"File upload error: {e}")
    
    return None

def init_db():
    """Create database tables if they don't exist"""
    conn = sqlite3.connect(DATABASE)
    
    # Existing users table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Enhanced posts table with media and AI images support
    conn.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            platforms TEXT NOT NULL,
            content_type TEXT NOT NULL,
            topic TEXT NOT NULL,
            content TEXT NOT NULL,
            hashtags TEXT,
            media_url TEXT,
            media_type TEXT,
            ai_images TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            scheduled_at TIMESTAMP,
            status TEXT DEFAULT 'draft',
            likes INTEGER DEFAULT 0,
            comments INTEGER DEFAULT 0,
            shares INTEGER DEFAULT 0,
            ai_generated BOOLEAN DEFAULT 0,
            automation_mode TEXT DEFAULT 'manual'
        )
    ''')
    
    # User settings table for automation preferences
    conn.execute('''
        CREATE TABLE IF NOT EXISTS user_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            automation_mode TEXT DEFAULT 'manual',
            schedule_type TEXT DEFAULT 'two_times',
            morning_time TEXT DEFAULT '09:00',
            evening_time TEXT DEFAULT '18:00',
            single_time TEXT DEFAULT '12:00',
            timezone TEXT DEFAULT 'UTC',
            auto_generate_content BOOLEAN DEFAULT 0,
            ai_content_keywords TEXT,
            auto_generate_images BOOLEAN DEFAULT 0,
            default_platforms TEXT DEFAULT 'linkedin',
            auto_post_enabled BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Social media accounts table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS social_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            platform TEXT NOT NULL,
            access_token TEXT,
            refresh_token TEXT,
            token_expires_at TIMESTAMP,
            profile_id TEXT,
            profile_name TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')  
    
    # Auto-generated content queue
    conn.execute('''
        CREATE TABLE IF NOT EXISTS content_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            topic TEXT NOT NULL,
            content TEXT NOT NULL,
            platforms TEXT NOT NULL,
            hashtags TEXT,
            ai_images TEXT,
            scheduled_for TIMESTAMP NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def get_user_settings(user_id):
    """Get user automation settings"""
    conn = get_db_connection()
    settings = conn.execute('''
        SELECT * FROM user_settings WHERE user_id = ?
    ''', (user_id,)).fetchone()
    
    if not settings:
        # Create default settings
        conn.execute('''
            INSERT INTO user_settings (user_id, automation_mode, morning_time, evening_time)
            VALUES (?, 'manual', '09:00', '18:00')
        ''', (user_id,))
        conn.commit()
        settings = conn.execute('''
            SELECT * FROM user_settings WHERE user_id = ?
        ''', (user_id,)).fetchone()
    
    conn.close()
    return settings

def update_user_settings(user_id, settings_data):
    """Update user automation settings"""
    conn = get_db_connection()
    conn.execute('''
        UPDATE user_settings 
        SET automation_mode = ?, schedule_type = ?, morning_time = ?, evening_time = ?, single_time = ?,
            auto_generate_content = ?, ai_content_keywords = ?, auto_generate_images = ?,
            default_platforms = ?, auto_post_enabled = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE user_id = ?
    ''', (
        settings_data.get('automation_mode', 'manual'),
        settings_data.get('schedule_type', 'two_times'),
        settings_data.get('morning_time', '09:00'),
        settings_data.get('evening_time', '18:00'),
        settings_data.get('single_time', '12:00'),
        settings_data.get('auto_generate_content', 0),
        settings_data.get('ai_content_keywords', ''),
        settings_data.get('auto_generate_images', 0),
        settings_data.get('default_platforms', 'linkedin'),
        settings_data.get('auto_post_enabled', 0),
        user_id
    ))
    conn.commit()
    conn.close()

def generate_and_queue_content(user_id, topic=None):
    """Generate AI content and queue for posting"""
    try:
        import google.generativeai as genai
        
        settings = get_user_settings(user_id)
        if not settings or not settings['auto_generate_content']:
            return False
            
        # Use provided topic or generate from user's keywords
        if not topic:
            if settings.get('ai_content_keywords') and settings['ai_content_keywords'].strip():
                # Use user's custom keywords/description
                keywords = settings['ai_content_keywords'].strip()
                # Generate random topic based on user's keywords
                topic = f"{keywords} - {random.choice(['daily insights', 'weekly update', 'trending topic', 'industry focus'])}"
                print(f"🎯 Using user keywords: {keywords}")
            else:
                # Fallback to default topics
                topic = "AI and technology trends in business"
                print(f"🎯 Using default topic: {topic}")
        
        # Configure Gemini API
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key or api_key in ['your_gemini_api_key_here', 'temp_key_for_demo']:
            print("❌ Gemini API key not configured for auto-generation")
            return False
            
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Generate content
        prompt = create_ai_prompt(topic, 'professional', 'linkedin')
        response = model.generate_content(prompt)
        content = response.text
        
        # Generate images only if user enabled it
        generated_images = []
        if settings.get('auto_generate_images'):
            try:
                image_prompts = [
                    f"Professional illustration about {topic}, modern clean design",
                    f"Business graphic for {topic}, minimalist professional look"
                ]
                
                for i, img_prompt in enumerate(image_prompts[:1]):  # One image for auto-posts
                    image_url = generate_ai_image_pollinations(img_prompt)
                    if image_url:
                        permanent_url = upload_generated_image_to_imgbb(image_url)
                        final_url = permanent_url if permanent_url else image_url
                        generated_images.append({
                            'url': final_url,
                            'prompt': img_prompt,
                            'id': i + 1,
                            'service': 'Pollinations AI'
                        })
            except Exception as e:
                print(f"⚠️ Image generation failed for auto-post: {e}")
        else:
            print(f"🖼️ Image generation disabled for user {user_id}")
        
        # Queue for next scheduled time
        conn = get_db_connection()
        
        # Calculate next posting time based on schedule type
        now = datetime.now()
        
        if settings.get('schedule_type') == 'one_time':
            # Single time schedule
            single_time = datetime.strptime(settings.get('single_time', '12:00'), '%H:%M').time()
            current_time = now.time()
            
            if current_time < single_time:
                next_post = datetime.combine(now.date(), single_time)
            else:
                # Next day
                next_post = datetime.combine(now.date() + timedelta(days=1), single_time)
        else:
            # Two times schedule (default)
            morning_time = datetime.strptime(settings['morning_time'], '%H:%M').time()
            evening_time = datetime.strptime(settings['evening_time'], '%H:%M').time()
            
            # Determine next posting slot
            current_time = now.time()
            if current_time < morning_time:
                next_post = datetime.combine(now.date(), morning_time)
            elif current_time < evening_time:
                next_post = datetime.combine(now.date(), evening_time)
            else:
                # Next day morning
                next_post = datetime.combine(now.date() + timedelta(days=1), morning_time)
        
        conn.execute('''
            INSERT INTO content_queue 
            (user_id, topic, content, platforms, ai_images, scheduled_for)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            user_id, topic, content, settings['default_platforms'],
            json.dumps(generated_images), next_post
        ))
        conn.commit()
        conn.close()
        
        print(f"✅ Auto-generated content queued for {user_id} at {next_post}")
        return True
        
    except ImportError:
        print("❌ Gemini AI not available for auto-generation")
        return False
    except Exception as e:
        print(f"❌ Auto-generation failed: {e}")
        return False

def process_scheduled_posts():
    """Process posts that are ready to be published"""
    conn = get_db_connection()
    
    # Get posts ready for publishing
    ready_posts = conn.execute('''
        SELECT * FROM content_queue 
        WHERE status = 'pending' AND scheduled_for <= datetime('now')
    ''').fetchall()
    
    for post in ready_posts:
        try:
            # Create the actual post
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO posts 
                (user_id, platforms, content_type, topic, content, ai_images, status, ai_generated, scheduled_at, automation_mode)
                VALUES (?, ?, 'professional', ?, ?, ?, 'published', 1, ?, 'ai')
            ''', (
                post['user_id'], post['platforms'], post['topic'], 
                post['content'], post['ai_images'], post['scheduled_for']
            ))
            
            # Mark as processed
            conn.execute('''
                UPDATE content_queue SET status = 'published' WHERE id = ?
            ''', (post['id'],))
            
            print(f"✅ Auto-published post for user {post['user_id']}: {post['topic']}")
            
        except Exception as e:
            print(f"❌ Failed to publish auto-post {post['id']}: {e}")
            conn.execute('''
                UPDATE content_queue SET status = 'failed' WHERE id = ?
            ''', (post['id'],))
    
    conn.commit()
    conn.close()

def run_scheduler():
    """Background scheduler for automated posts"""
    def scheduler_thread():
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    # Schedule content generation and posting
    schedule.every().day.at("08:00").do(lambda: [
        generate_and_queue_content(user, "Morning productivity and tech insights")
        for user in get_active_auto_users()
    ])
    
    schedule.every().day.at("17:00").do(lambda: [
        generate_and_queue_content(user, "Evening industry updates and trends") 
        for user in get_active_auto_users()
    ])
    
    # Process scheduled posts every 5 minutes
    schedule.every(5).minutes.do(process_scheduled_posts)
    
    # Start background thread
    thread = threading.Thread(target=scheduler_thread, daemon=True)
    thread.start()
    print("🔄 Automation scheduler started")

def get_active_auto_users():
    """Get users with automation enabled"""
    conn = get_db_connection()
    users = conn.execute('''
        SELECT user_id FROM user_settings 
        WHERE automation_mode = 'ai' AND auto_post_enabled = 1
    ''').fetchall()
    conn.close()
    return [user['user_id'] for user in users]

@app.route('/')
def home():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username in ADMIN_USERS and ADMIN_USERS[username] == password:
            session['user'] = username
            flash(f'Welcome {username}! Login successful! 🚀', 'success')
            return redirect('/dashboard')
        else:
            flash('Invalid username or password! ❌', 'error')
            return render_template('login.html')
    
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        flash('Please login first! 🔐', 'warning')
        return redirect('/login')
    
    user = session['user']
    
    conn = get_db_connection()
    recent_posts = conn.execute('''
        SELECT * FROM posts 
        WHERE user_id = ? 
        ORDER BY created_at DESC 
        LIMIT 5
    ''', (user,)).fetchall()
    
    # Process AI images data for dashboard display
    processed_recent_posts = []
    for post in recent_posts:
        post_dict = dict(post)
        if post_dict['ai_images']:
            try:
                post_dict['ai_images_parsed'] = json.loads(post_dict['ai_images'])
            except json.JSONDecodeError:
                post_dict['ai_images_parsed'] = []
        else:
            post_dict['ai_images_parsed'] = []
        processed_recent_posts.append(post_dict)
    
    # Get post stats
    stats = conn.execute('''
        SELECT 
            COUNT(*) as total_posts,
            SUM(likes) as total_likes,
            SUM(comments) as total_comments,
            SUM(shares) as total_shares,
            COUNT(CASE WHEN status = 'scheduled' THEN 1 END) as scheduled_posts
        FROM posts 
        WHERE user_id = ?
    ''', (user,)).fetchone()
    
    # Get queued posts count
    queued_posts = conn.execute('''
        SELECT COUNT(*) as queued_count FROM content_queue 
        WHERE user_id = ? AND status = 'pending'
    ''', (user,)).fetchone()
    
    conn.close()
    
    # Get user automation settings
    user_settings = get_user_settings(user)
    
    # Get connected social accounts
    social_accounts = get_user_social_accounts(user)
    
    return render_template('dashboard.html', 
                         user=user, 
                         recent_posts=processed_recent_posts,
                         stats=stats,
                         settings=user_settings,
                         social_accounts=social_accounts,
                         queued_count=queued_posts['queued_count'] if queued_posts else 0)

@app.route('/upload_media', methods=['POST'])
def upload_media():
    """Handle media file uploads using ImgBB API v1"""
    if 'user' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'})
    
    if 'media_file' not in request.files:
        return jsonify({'success': False, 'error': 'No file selected'})
    
    file = request.files['media_file']
    if file.filename == '':
        return jsonify({'success': False, 'error': 'No file selected'})
    
    if file and allowed_file(file.filename):
        # Generate unique filename
        filename = secure_filename(file.filename)
        ext = filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4()}.{ext}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        # Save file temporarily
        try:
            file.save(file_path)
            file_size = os.path.getsize(file_path)
            print(f"File saved: {unique_filename}, Size: {file_size} bytes")
        except Exception as e:
            return jsonify({'success': False, 'error': f'Failed to save file: {str(e)}'})
        
        # Check API key
        api_key = os.getenv('IMGBB_API_KEY')
        if not api_key or api_key == 'temp_key_for_demo':
            return jsonify({'success': False, 'error': 'Please add your ImgBB API key to .env file'})
        
        # Upload to ImgBB (for images) or file.io (for videos)
        media_url = upload_to_free_storage(file_path)
        
        # Clean up local file
        try:
            os.remove(file_path)
        except Exception as e:
            print(f"Error removing temp file: {e}")
        
        if media_url:
            media_type = 'image' if ext in ['png', 'jpg', 'jpeg', 'gif', 'webp'] else 'video'
            return jsonify({
                'success': True, 
                'url': media_url, 
                'media_type': media_type,
                'filename': filename,
                'service': 'ImgBB API v1' if media_type == 'image' else 'file.io'
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to upload to cloud storage. Check your ImgBB API key.'})
    
    return jsonify({'success': False, 'error': 'Invalid file type'})

@app.route('/create_post', methods=['GET', 'POST'])
def create_post():
    if 'user' not in session:
        flash('Please login first! 🔐', 'warning')
        return redirect('/login')
    
    if request.method == 'POST':
        platforms = request.form.getlist('platforms')
        content_type = request.form.get('content_type')
        topic = request.form.get('topic')
        custom_content = request.form.get('custom_content')
        hashtags = request.form.get('hashtags', '')
        media_url = request.form.get('media_url', '')
        media_type = request.form.get('media_type', '')
        ai_images_data = request.form.get('ai_images', '')  # JSON string of generated images
        
        if not platforms:
            flash('Please select at least one platform! 📱', 'error')
            return render_template('create_post.html', user=session['user'])
        
        if not custom_content or not topic:
            flash('Please provide both topic and content! ✍️', 'error')
            return render_template('create_post.html', user=session['user'])
        
        # Simple AI images data processing
        ai_images_count = 0
        
        if ai_images_data:
            try:
                ai_images_list = json.loads(ai_images_data)
                ai_images_count = len([img for img in ai_images_list if img.get('url')])
                print(f"💾 Storing {ai_images_count} AI-generated images in database")
            except:
                print("⚠️ Failed to parse AI images data")
                ai_images_data = ''
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get user's current automation mode
        user_settings = get_user_settings(session['user'])
        automation_mode = user_settings.get('automation_mode', 'manual')
        
        # Insert post with AI images data and automation mode
        cursor.execute('''
            INSERT INTO posts (user_id, platforms, content_type, topic, content, hashtags, media_url, media_type, ai_images, status, ai_generated, automation_mode)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'draft', ?, ?)
        ''', (session['user'], ','.join(platforms), content_type, topic, custom_content, hashtags, media_url, media_type, ai_images_data, ai_images_count > 0, automation_mode))
        
        post_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Enhanced success message
        platform_names = ', '.join(platforms).title()
        media_info = f" with {media_type}" if media_url else ""
        ai_info = f" + {ai_images_count} AI images" if ai_images_count > 0 else ""
        flash(f'✅ Post created successfully{media_info}{ai_info}! Platforms: {platform_names}', 'success')
        
        print(f"🚀 Post {post_id} saved with {ai_images_count} AI images")
        return redirect('/dashboard')
    
    return render_template('create_post.html', user=session['user'])

@app.route('/generate_ai_content', methods=['POST'])
def generate_ai_content():
    if 'user' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'})
    
    try:
        import google.generativeai as genai
        
        # Configure Gemini API
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key or api_key in ['your_gemini_api_key_here', 'temp_key_for_demo']:
            return jsonify({'success': False, 'error': 'Please update your Gemini API key in .env file'})
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        data = request.get_json()
        topic = data.get('topic')
        content_type = data.get('content_type', 'professional')
        platforms = data.get('platforms', ['linkedin'])
        
        if not topic:
            return jsonify({'success': False, 'error': 'Topic is required'})
        
        # Get image generation preference from request
        generate_images = data.get('generate_images', True)
        
        # Create platform-specific prompt
        primary_platform = platforms[0] if platforms else 'linkedin'
        prompt = create_ai_prompt(topic, content_type, primary_platform)
        
        # Generate content with Gemini
        response = model.generate_content(prompt)
        ai_content = response.text
        
        # Generate images if requested - Optimized for speed
        generated_images = []
        if generate_images:
            print(f"🖼️ Generating images for topic: {topic}")
            
            # Optimized image generation - parallel processing for speed
            image_prompts = [
                f"Professional illustration about {topic}",
                f"Business graphic for {topic}"
            ]
            
            # Generate images in parallel for faster processing
            import concurrent.futures
            
            def generate_single_image(prompt, img_id):
                try:
                    print(f"🎨 Generating image {img_id}: {prompt}")
                    
                    # Generate image using optimized Pollinations API
                    image_url = generate_ai_image_pollinations(prompt)
                    
                    if image_url:
                        # Fast ImgBB upload with timeout
                        try:
                            permanent_url = upload_generated_image_to_imgbb(image_url)
                            final_url = permanent_url if permanent_url != image_url else image_url
                        except Exception as e:
                            print(f"⚠️ ImgBB upload failed, using direct URL: {e}")
                            final_url = image_url
                        
                        return {
                            'url': final_url,
                            'prompt': prompt,
                            'id': img_id,
                            'service': 'Pollinations AI'
                        }
                    else:
                        print(f"❌ Failed to generate image {img_id}")
                        return None
                
                except Exception as e:
                    print(f"❌ Image generation error: {e}")
                    return None
            
            # Use ThreadPoolExecutor for parallel image generation
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
                futures = [
                    executor.submit(generate_single_image, prompt, i+1)
                    for i, prompt in enumerate(image_prompts[:2])
                ]
                
                for future in concurrent.futures.as_completed(futures):
                    result = future.result()
                    if result:
                        generated_images.append(result)
                        print(f"✅ Image {result['id']} generated successfully")
            
            print(f"📊 Generated {len(generated_images)} images in parallel")
        else:
            print(f"⏭️ Skipping image generation - not requested")
        
        return jsonify({
            'success': True, 
            'content': ai_content,
            'images': generated_images,
            'generated_by': f'Gemini AI + {len(generated_images)} images',
            'debug_info': f'Images requested: {generate_images}, Generated: {len(generated_images)}'
        })
        
    except ImportError:
        return jsonify({'success': False, 'error': 'Gemini AI package not installed.'})
    except Exception as e:
        print(f"❌ Main generation error: {str(e)}")
        # Fallback to template content with error info
        fallback_content = create_fallback_content(topic, content_type)
        return jsonify({
            'success': True, 
            'content': fallback_content,
            'images': [],
            'generated_by': f'Template (AI error: {str(e)})',
            'debug_info': f'Error occurred: {str(e)}'
        })

def create_ai_prompt(topic, content_type, platform):
    """Create optimized prompts for Gemini AI"""
    
    platform_guidelines = {
        "linkedin": "Professional tone, business-focused, 2-3 paragraphs max, include hashtags, end with engagement question",
        "instagram": "Casual tone, visual-friendly, use emojis, shorter format, relevant hashtags"
    }
    
    content_prompts = {
        "professional": f"""
        Create a professional {platform} post about {topic}.
        
        Requirements:
        - 2-3 short paragraphs maximum
        - Professional but engaging tone
        - Include 3-5 relevant hashtags at the end
        - End with a thought-provoking question to encourage engagement
        - Focus on industry insights and trends
        - Keep it under 1500 characters
        
        Topic: {topic}
        Platform: {platform}
        Style: {platform_guidelines.get(platform, platform_guidelines['linkedin'])}
        """,
        
        "educational": f"""
        Create an educational post about {topic} that teaches something valuable.
        
        Requirements:
        - Start with an interesting fact or statistic
        - Include 3-4 key learning points with bullet points or numbers
        - Make it actionable and practical
        - Add relevant hashtags at the end
        - Encourage saves and shares
        - Keep it under 1500 characters
        
        Topic: {topic}
        Platform: {platform}
        """,
        
        "motivational": f"""
        Create an inspiring motivational post about {topic}.
        
        Requirements:
        - Start with a powerful statement or inspiring quote
        - Include personal insights or universal truths
        - Use inspiring and uplifting language
        - Include call-to-action for engagement
        - Add motivational hashtags at the end
        - Keep it under 1500 characters
        
        Topic: {topic}
        Platform: {platform}
        """,
        
        "industry_news": f"""
        Create a post about recent developments in {topic}.
        
        Requirements:
        - Reference current trends or updates
        - Provide analysis and perspective on the implications
        - Include what this means for professionals in the field
        - Add industry-relevant hashtags at the end
        - Encourage discussion with a question
        - Keep it under 1500 characters
        
        Topic: {topic}
        Platform: {platform}
        """,
        
        "personal_story": f"""
        Create a personal story post related to {topic}.
        
        Requirements:
        - Share a relatable experience or lesson learned
        - Include challenges faced and outcomes achieved
        - Make it authentic and genuine in tone
        - Connect the story to broader themes
        - Encourage others to share their experiences
        - Keep it under 1500 characters
        
        Topic: {topic}
        Platform: {platform}
        """,
        
        "custom": f"""
        Create an engaging social media post about {topic}.
        
        Requirements:
        - Make it interesting and relevant to your audience
        - Include valuable insights or perspectives
        - Use appropriate tone for {platform}
        - Add relevant hashtags at the end
        - Include a call-to-action or question for engagement
        - Keep it under 1500 characters
        
        Topic: {topic}
        Platform: {platform}
        """
    }
    
    return content_prompts.get(content_type, content_prompts["professional"])

def create_fallback_content(topic, content_type):
    """Fallback content if AI fails"""
    return f"""🚀 Exploring {topic} in today's digital landscape!

The world of {topic} continues to evolve rapidly, bringing exciting opportunities and new challenges for professionals everywhere.

Key insights about {topic}:
• Innovation drives progress and opens new possibilities
• Staying updated is crucial for success in this field
• Community knowledge sharing accelerates growth

What's your experience with {topic}? I'd love to hear your thoughts and insights in the comments below!

#Innovation #Technology #Growth #{topic.replace(' ', '').replace(',', '')} #SocialMedia #Automation"""

@app.route('/analytics')
def analytics():
    if 'user' not in session:
        flash('Please login first! 🔐', 'warning')
        return redirect('/login')
    
    user = session['user']
    conn = get_db_connection()
    
    analytics_data = conn.execute('''
        SELECT 
            platforms,
            content_type,
            COUNT(*) as post_count,
            AVG(likes) as avg_likes,
            AVG(comments) as avg_comments,
            AVG(shares) as avg_shares
        FROM posts 
        WHERE user_id = ?
        GROUP BY platforms, content_type
        ORDER BY post_count DESC
    ''', (user,)).fetchall()
    
    conn.close()
    
    return render_template('analytics.html', user=user, analytics=analytics_data)

@app.route('/posts')
def view_posts():
    if 'user' not in session:
        flash('Please login first! 🔐', 'warning')
        return redirect('/login')
    
    user = session['user']
    conn = get_db_connection()
    posts = conn.execute('''
        SELECT * FROM posts 
        WHERE user_id = ? 
        ORDER BY created_at DESC
    ''', (user,)).fetchall()
    
    # Process AI images data for display
    processed_posts = []
    for post in posts:
        post_dict = dict(post)
        if post_dict['ai_images']:
            try:
                post_dict['ai_images_parsed'] = json.loads(post_dict['ai_images'])
            except json.JSONDecodeError:
                post_dict['ai_images_parsed'] = []
        else:
            post_dict['ai_images_parsed'] = []
        processed_posts.append(post_dict)
    
    conn.close()
    return render_template('posts.html', user=user, posts=processed_posts)

@app.route('/settings', methods=['GET', 'POST'])
def automation_settings():
    if 'user' not in session:
        flash('Please login first! 🔐', 'warning')
        return redirect('/login')
    
    user = session['user']
    
    if request.method == 'POST':
        settings_data = {
            'automation_mode': request.form.get('automation_mode', 'manual'),
            'schedule_type': request.form.get('schedule_type', 'two_times'),
            'morning_time': request.form.get('morning_time', '09:00'),
            'evening_time': request.form.get('evening_time', '18:00'),
            'single_time': request.form.get('single_time', '12:00'),
            'auto_generate_content': 1 if request.form.get('auto_generate_content') else 0,
            'ai_content_keywords': request.form.get('ai_content_keywords', ''),
            'auto_generate_images': 1 if request.form.get('auto_generate_images') else 0,
            'default_platforms': ','.join(request.form.getlist('default_platforms')),
            'auto_post_enabled': 1 if request.form.get('auto_post_enabled') else 0
        }
        
        update_user_settings(user, settings_data)
        
        if settings_data['automation_mode'] == 'ai' and settings_data['auto_post_enabled']:
            flash('🤖 AI Automation enabled! Posts will be generated at ' + 
                  settings_data['morning_time'] + ' and ' + settings_data['evening_time'], 'success')
        else:
            flash('⚙️ Settings updated successfully!', 'success')
            
        return redirect('/dashboard')
    
    user_settings = get_user_settings(user)
    return render_template('settings.html', user=user, settings=user_settings)

@app.route('/generate_now', methods=['POST'])
def generate_now():
    """Manually trigger AI content generation"""
    if 'user' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'})
    
    user = session['user']
    topic = request.json.get('topic', 'Current technology and business trends')
    
    success = generate_and_queue_content(user, topic)
    
    if success:
        return jsonify({
            'success': True, 
            'message': 'Content generated and queued for next posting time!'
        })
    else:
        return jsonify({
            'success': False, 
            'error': 'Failed to generate content. Check your settings and API keys.'
        })

@app.route('/test_image_generation')
def test_image_generation():
    """Debug endpoint to test image generation and storage pipeline"""
    test_prompt = "professional business illustration about technology trends"
    
    print("🧪 Testing complete image generation pipeline...")
    
    # Step 1: Generate image
    image_url = generate_ai_image_pollinations(test_prompt)
    
    results = {
        'test_prompt': test_prompt,
        'step1_generation': {
            'success': image_url is not None,
            'url': image_url
        }
    }
    
    # Step 2: Upload to ImgBB if generation succeeded
    if image_url:
        print("🔄 Testing ImgBB upload...")
        permanent_url = upload_generated_image_to_imgbb(image_url)
        results['step2_imgbb_upload'] = {
            'success': permanent_url != image_url,
            'permanent_url': permanent_url,
            'original_url': image_url
        }
        
        # Step 3: Test final accessibility
        try:
            final_test = requests.head(permanent_url or image_url, timeout=10)
            results['step3_accessibility'] = {
                'success': final_test.status_code == 200,
                'status_code': final_test.status_code,
                'final_url': permanent_url or image_url
            }
        except Exception as e:
            results['step3_accessibility'] = {
                'success': False,
                'error': str(e)
            }
    else:
        results['step2_imgbb_upload'] = {'success': False, 'error': 'No image to upload'}
        results['step3_accessibility'] = {'success': False, 'error': 'No image to test'}
    
    # Overall success
    results['overall_success'] = all([
        results['step1_generation']['success'],
        results.get('step3_accessibility', {}).get('success', False)
    ])
    
    print(f"🏁 Test completed. Overall success: {results['overall_success']}")
    
    return jsonify(results)

@app.route('/auth/linkedin')
def linkedin_auth():
    """Start LinkedIn OAuth flow"""
    if 'user' not in session:
        flash('Please login first! 🔐', 'warning')
        return redirect('/login')
    
    if not is_linkedin_configured():
        flash('LinkedIn integration not configured. Please check your API keys.', 'error')
        return redirect('/settings')
    
    auth_url = linkedin_api.get_auth_url(state=session['user'])
    return redirect(auth_url)

@app.route('/auth/linkedin/callback')
def linkedin_callback():
    """Handle LinkedIn OAuth callback"""
    if 'user' not in session:
        flash('Session expired. Please login again.', 'warning')
        return redirect('/login')
    
    code = request.args.get('code')
    state = request.args.get('state')
    error = request.args.get('error')
    
    if error:
        flash(f'LinkedIn authentication failed: {error}', 'error')
        return redirect('/settings')
    
    if state != session['user']:
        flash('Invalid authentication state.', 'error')
        return redirect('/settings')
    
    # Exchange code for token
    token_data = linkedin_api.exchange_code_for_token(code)
    
    if token_data:
        # Get user profile
        profile = linkedin_api.get_user_profile(token_data['access_token'])
        
        if profile:
            # Save to database
            conn = get_db_connection()
            conn.execute('''
                INSERT OR REPLACE INTO social_accounts 
                (user_id, platform, access_token, profile_id, profile_name, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                session['user'], 'linkedin', token_data['access_token'],
                profile['id'], profile.get('localizedFirstName', 'LinkedIn User'), 1
            ))
            conn.commit()
            conn.close()
            
            flash('✅ LinkedIn connected successfully!', 'success')
        else:
            flash('Failed to get LinkedIn profile information.', 'error')
    else:
        flash('Failed to authenticate with LinkedIn.', 'error')
    
    return redirect('/settings')

@app.route('/auth/instagram')
def instagram_auth():
    """Start Instagram OAuth flow"""
    if 'user' not in session:
        flash('Please login first! 🔐', 'warning')
        return redirect('/login')
    
    if not is_instagram_configured():
        flash('Instagram integration not configured. Please check your API keys.', 'error')
        return redirect('/settings')
    
    auth_url = instagram_api.get_auth_url(state=session['user'])
    return redirect(auth_url)

@app.route('/auth/instagram/callback')
def instagram_callback():
    """Handle Instagram OAuth callback"""
    if 'user' not in session:
        flash('Session expired. Please login again.', 'warning')
        return redirect('/login')
    
    code = request.args.get('code')
    state = request.args.get('state')
    error = request.args.get('error')
    
    if error:
        flash(f'Instagram authentication failed: {error}', 'error')
        return redirect('/settings')
    
    if state != session['user']:
        flash('Invalid authentication state.', 'error')
        return redirect('/settings')
    
    # Exchange code for token
    token_data = instagram_api.exchange_code_for_token(code)
    
    if token_data:
        # Get user profile
        profile = instagram_api.get_user_profile(token_data['access_token'])
        
        if profile:
            # Save to database
            conn = get_db_connection()
            conn.execute('''
                INSERT OR REPLACE INTO social_accounts 
                (user_id, platform, access_token, profile_id, profile_name, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                session['user'], 'instagram', token_data['access_token'],
                profile['id'], profile.get('username', 'Instagram User'), 1
            ))
            conn.commit()
            conn.close()
            
            flash('✅ Instagram connected successfully!', 'success')
        else:
            flash('Failed to get Instagram profile information.', 'error')
    else:
        flash('Failed to authenticate with Instagram.', 'error')
    
    return redirect('/settings')

def get_user_social_accounts(user_id):
    """Get user's connected social media accounts"""
    conn = get_db_connection()
    accounts = conn.execute('''
        SELECT * FROM social_accounts 
        WHERE user_id = ? AND is_active = 1
    ''', (user_id,)).fetchall()
    conn.close()
    return accounts

def publish_to_platforms(post_data, platforms, user_id):
    """Publish content to selected social media platforms"""
    results = {}
    accounts = get_user_social_accounts(user_id)
    
    # Create account lookup
    account_lookup = {acc['platform']: acc for acc in accounts}
    
    for platform in platforms:
        if platform in account_lookup:
            account = account_lookup[platform]
            
            if platform == 'linkedin':
                result = post_to_linkedin_with_retry(
                    account['access_token'],
                    post_data['content'],
                    post_data.get('image_url')
                )
                results[platform] = result
                
            elif platform == 'instagram':
                if post_data.get('image_url'):
                    result = post_to_instagram_with_retry(
                        account['access_token'],
                        post_data['content'],
                        post_data['image_url']
                    )
                    results[platform] = result
                else:
                    results[platform] = {'success': False, 'error': 'Instagram requires an image'}
        else:
            results[platform] = {'success': False, 'error': f'{platform.title()} not connected'}
    
    return results

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Logged out successfully! 👋', 'info')
    return redirect('/login')

if __name__ == '__main__':
    init_db()
    
    # Start automation scheduler
    try:
        run_scheduler()
    except Exception as e:
        print(f"⚠️ Scheduler failed to start: {e}")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=True,
        use_debugger=True,
        threaded=True,
        extra_files=['templates/login.html', 'templates/dashboard.html', 'templates/create_post.html', 'templates/posts.html', 'templates/analytics.html', 'templates/settings.html']
    )
    print("Momentum AI app with automation and enhanced image generation is running... ")
