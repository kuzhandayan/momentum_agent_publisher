# 🚀 Momentum - Social Media Automation Platform

A powerful, AI-driven social media automation platform that generates content, creates images, and manages posting across LinkedIn and Instagram with intelligent scheduling.

## ✨ **Features Overview**

### 🤖 **AI-Powered Content Generation**
- **Gemini AI Integration**: Professional content generation using Google's Gemini Pro
- **Smart Content Creation**: AI generates posts based on user-defined keywords and topics
- **Image Generation**: AI-created images using Pollinations AI with ImgBB storage
- **Content Personalization**: Tailored content based on industry and user preferences

### ⏰ **Flexible Scheduling System**
- **Two Times Daily**: Morning + Evening posts for maximum engagement
- **One Time Daily**: Single daily post at preferred time
- **Smart Timing**: Optimized posting times for professional audiences
- **Automated Generation**: Content created and posted automatically at scheduled times

### 📱 **Multi-Platform Support**
- **LinkedIn Integration**: Professional networking platform support
- **Instagram Integration**: Visual content platform support
- **OAuth 2.0 Authentication**: Secure social media account connections
- **Cross-Platform Posting**: Simultaneous posting to multiple platforms

### 🎯 **Dual Operation Modes**
- **AI Mode**: Fully automated content generation and posting
- **Manual Mode**: User-created content with AI assistance tools
- **Hybrid Approach**: Mix of automated and manual content creation

## 🏗️ **Architecture & Technology**

### **Backend Framework**
- **Flask**: Python web framework for robust API development
- **SQLite Database**: Lightweight, reliable data storage
- **Background Scheduler**: Automated task management using `schedule` library
- **Threading**: Non-blocking automation processes

### **AI & Image Services**
- **Google Gemini AI**: Advanced content generation (250 requests/day free tier)
- **Pollinations AI**: High-quality image generation
- **ImgBB API**: Permanent image storage and hosting
- **Smart Fallbacks**: Graceful degradation when services are unavailable

### **Security & Authentication**
- **Session Management**: Secure user authentication
- **OAuth 2.0**: Social media platform authentication
- **Environment Variables**: Secure API key management
- **Input Validation**: Comprehensive data sanitization

## 🚀 **Quick Start Guide**

### **1. Environment Setup**
```bash
# Clone the repository
git clone <repository-url>
cd social-automation-platform

# Install dependencies
pip install -r requirements.txt

# Create .env file with your API keys
cp .env.example .env
# Edit .env with your actual API keys
```

### **2. Required API Keys**
```env
# Gemini AI for content generation
GEMINI_API_KEY=your_gemini_api_key_here

# ImgBB for image storage
IMGBB_API_KEY=your_imgbb_api_key_here

# LinkedIn OAuth
LINKEDIN_CLIENT_ID=your_linkedin_client_id
LINKEDIN_CLIENT_SECRET=your_linkedin_client_secret

# Instagram OAuth
INSTAGRAM_CLIENT_ID=your_instagram_client_id
INSTAGRAM_CLIENT_SECRET=your_instagram_client_secret

# Flask secret key
SECRET_KEY=your_secret_key_here
```

### **3. Database Initialization**
```bash
# The database will be created automatically on first run
python app.py
```

### **4. Access the Platform**
- **URL**: `http://localhost:5000`
- **Default Admin**: `sabbari` / `momentum123`

## 📊 **Database Schema**

### **Core Tables**
```sql
-- Users table
users (id, username, password_hash, created_at)

-- Posts table with AI support
posts (
    id, user_id, platforms, content_type, topic, content,
    hashtags, media_url, media_type, ai_images,
    created_at, scheduled_at, status, likes, comments, shares,
    ai_generated, automation_mode
)

-- User automation settings
user_settings (
    id, user_id, automation_mode, schedule_type,
    morning_time, evening_time, single_time, timezone,
    auto_generate_content, ai_content_keywords,
    auto_generate_images, default_platforms,
    auto_post_enabled, created_at, updated_at
)

-- Social media accounts
social_accounts (
    id, user_id, platform, access_token, refresh_token,
    token_expires_at, profile_id, profile_name,
    is_active, created_at, updated_at
)

-- Content queue for automation
content_queue (
    id, user_id, topic, content, platforms,
    hashtags, ai_images, scheduled_for, status, created_at
)
```

## 🎮 **User Interface Features**

### **Dashboard**
- **Real-time Stats**: Post counts, engagement metrics, automation status
- **Recent Activity**: Latest posts with AI image previews
- **Quick Actions**: Direct access to all platform features
- **Automation Status**: Current mode and schedule information

### **Content Creation**
- **AI Content Generator**: One-click professional content creation
- **Image Generation**: Optional AI-generated images with content
- **Multi-platform Support**: Create posts for LinkedIn and Instagram
- **Real-time Preview**: See how posts will appear before publishing

### **Settings & Automation**
- **Flexible Scheduling**: Choose between one or two daily posts
- **AI Content Control**: Define keywords and content focus areas
- **Image Preferences**: Enable/disable AI image generation
- **Platform Management**: Connect and manage social media accounts

### **Posts Management**
- **Complete Post History**: View all created posts with details
- **AI Image Display**: Full-size image viewing with modal interface
- **Automation Tracking**: See which posts were AI-generated vs. manual
- **Status Management**: Track post status and engagement metrics

## 🔧 **Advanced Features**

### **Smart Content Generation**
- **Keyword-based Content**: AI generates content based on user-defined topics
- **Industry Focus**: Tailored content for specific professional domains
- **Content Variety**: Different post types and engagement strategies
- **Quality Assurance**: Professional tone and relevant hashtags

### **Intelligent Scheduling**
- **Optimal Timing**: Based on professional audience activity patterns
- **Time Zone Awareness**: Global audience engagement optimization
- **Flexible Frequency**: Daily or twice-daily posting options
- **Automated Queuing**: Content generated and scheduled automatically

### **Image Management**
- **AI-Generated Images**: Professional visuals created using Pollinations AI
- **Permanent Storage**: Images hosted via ImgBB for reliability
- **Smart Fallbacks**: Graceful handling of image generation failures
- **Interactive Viewing**: Click images for full-size modal display

## 📈 **Automation Workflow**

### **AI Mode Workflow**
1. **User Configuration**: Set keywords, schedule, and platform preferences
2. **Automated Generation**: AI creates content at scheduled times
3. **Image Creation**: Optional AI-generated images for each post
4. **Smart Scheduling**: Content queued for optimal posting times
5. **Automatic Publishing**: Posts published to connected platforms
6. **Performance Tracking**: Engagement metrics and success monitoring

### **Manual Mode Workflow**
1. **Content Creation**: User writes posts with AI assistance
2. **AI Enhancement**: Optional AI-generated content and images
3. **Platform Selection**: Choose LinkedIn, Instagram, or both
4. **Preview & Edit**: Real-time post preview before publishing
5. **Manual Publishing**: User controls when and where to post

## 🛡️ **Error Handling & Reliability**

### **API Resilience**
- **Retry Logic**: Automatic retry for failed API calls
- **Fallback Mechanisms**: Graceful degradation when services fail
- **Timeout Management**: Configurable timeouts for all external calls
- **Error Logging**: Comprehensive error tracking and debugging

### **Data Integrity**
- **Input Validation**: All user inputs are sanitized and validated
- **Database Constraints**: Proper foreign key relationships and data types
- **Transaction Management**: Atomic operations for data consistency
- **Backup Considerations**: Database backup and recovery procedures

## 🚀 **Deployment & Scaling**

### **Development Setup**
```bash
# Run in development mode
python app.py

# Enable hot reloading
export FLASK_ENV=development
```

### **Production Deployment**
```bash
# Use production WSGI server
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Docker deployment
docker build -t momentum-platform .
docker run -p 5000:5000 momentum-platform
```

### **Environment Variables**
- **Production Settings**: Secure API keys and database connections
- **Logging Configuration**: Production-grade logging and monitoring
- **Performance Tuning**: Optimized for production workloads

## 📚 **API Documentation**

### **Core Endpoints**
- **`/login`**: User authentication
- **`/dashboard`**: Main user interface
- **`/create_post`**: Content creation interface
- **`/generate_ai_content`**: AI content generation
- **`/settings`**: Automation configuration
- **`/posts`**: Post management and viewing
- **`/analytics`**: Performance metrics and insights

### **Authentication Endpoints**
- **`/auth/linkedin`**: LinkedIn OAuth flow
- **`/auth/instagram`**: Instagram OAuth flow
- **`/logout`**: User session termination

## 🔍 **Troubleshooting**

### **Common Issues**
1. **API Key Errors**: Verify all API keys are correctly set in `.env`
2. **Database Issues**: Check database permissions and connection strings
3. **Image Generation Failures**: Verify Pollinations AI and ImgBB API access
4. **OAuth Problems**: Ensure social media app configurations are correct

### **Debug Mode**
```python
# Enable debug logging
app.config['DEBUG'] = True
app.logger.setLevel(logging.DEBUG)
```

## 🤝 **Contributing**

### **Development Guidelines**
- **Code Style**: Follow PEP 8 Python standards
- **Testing**: Include tests for new features
- **Documentation**: Update README for significant changes
- **Security**: Follow security best practices for all new code

### **Feature Requests**
- **Enhancement Ideas**: Submit via GitHub issues
- **Bug Reports**: Include detailed error logs and reproduction steps
- **Performance Issues**: Provide specific metrics and scenarios

## 📄 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 **Acknowledgments**

- **Google Gemini AI**: Advanced content generation capabilities
- **Pollinations AI**: High-quality image generation
- **ImgBB**: Reliable image hosting and storage
- **Flask Community**: Robust web framework and ecosystem

---

## 🎯 **Getting Started Checklist**

- [ ] Set up Python environment (3.8+)
- [ ] Install dependencies (`pip install -r requirements.txt`)
- [ ] Configure `.env` file with API keys
- [ ] Run the application (`python app.py`)
- [ ] Access platform at `http://localhost:5000`
- [ ] Create admin account and configure settings
- [ ] Connect social media accounts
- [ ] Test AI content generation
- [ ] Configure automation schedule
- [ ] Start your automated social media presence!

**Ready to revolutionize your social media automation? Start with Momentum today!** 🚀✨


# momentum_agent_publisher
