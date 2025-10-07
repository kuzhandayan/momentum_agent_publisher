# 🚀 Momentum Setup Guide

Complete setup instructions for your AI-powered social media automation platform.

## 📋 Prerequisites

### Required Software
- **Python 3.8+** installed
- **Git** for cloning
- **Text editor** (VS Code recommended)

### API Keys Needed
1. **Gemini AI API Key** (Free tier: 250 requests/day)
2. **ImgBB API Key** (Free tier: unlimited)
3. **LinkedIn API Credentials** (Optional for LinkedIn posting)
4. **Instagram API Credentials** (Optional for Instagram posting)

---

## 🔧 Step 1: Get API Keys

### 1.1 Gemini AI API Key (Required)
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Copy your API key

### 1.2 ImgBB API Key (Required for image hosting)
1. Go to [ImgBB API](https://api.imgbb.com/)
2. Sign up for free account
3. Get your API key from dashboard

### 1.3 LinkedIn API (Optional)
1. Go to [LinkedIn Developers](https://developer.linkedin.com/)
2. Create a new app
3. Get Client ID and Client Secret
4. Add redirect URI: `http://localhost:5000/auth/linkedin/callback`

### 1.4 Instagram API (Optional)
1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Create Instagram Basic Display app
3. Get Client ID and Client Secret
4. Add redirect URI: `http://localhost:5000/auth/instagram/callback`

---

## 🛠️ Step 2: Installation

### 2.1 Clone and Setup
```bash
# Clone the repository
cd /path/to/your/projects
git clone <your-repo-url>
cd social-automation-platform

# Install dependencies
pip install -r requirements.txt
```

### 2.2 Create Environment File
Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env

# Edit with your actual API keys
nano .env
```

### 2.3 Configure .env File
```env
# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your_secure_secret_key_here
FLASK_DEBUG=True

# API Keys - Replace with your actual keys
GEMINI_API_KEY=your_gemini_api_key_here
IMGBB_API_KEY=your_imgbb_api_key_here

# Social Media API Keys (Optional)
LINKEDIN_CLIENT_ID=your_linkedin_client_id_here
LINKEDIN_CLIENT_SECRET=your_linkedin_client_secret_here
LINKEDIN_REDIRECT_URI=http://localhost:5000/auth/linkedin/callback

INSTAGRAM_CLIENT_ID=your_instagram_client_id_here
INSTAGRAM_CLIENT_SECRET=your_instagram_client_secret_here
INSTAGRAM_REDIRECT_URI=http://localhost:5000/auth/instagram/callback

# Automation Settings
AUTO_POST_MORNING_TIME=09:00
AUTO_POST_EVENING_TIME=18:00
DEFAULT_TIMEZONE=UTC
```

---

## 🚀 Step 3: Run the Application

### 3.1 Start the Server
```bash
python app.py
```

### 3.2 Access the Platform
Open your browser to: `http://localhost:5000`

### 3.3 Login Credentials
Use any of these test accounts:
- **Username:** `sabbari` **Password:** `momentum123`
- **Username:** `admin` **Password:** `admin123`
- **Username:** `momentum` **Password:** `social2024`

---

## ⚙️ Step 4: Configuration

### 4.1 Connect Social Media Accounts
1. Go to **Dashboard** → **Settings**
2. Click "Connect" next to LinkedIn/Instagram
3. Authorize the connections
4. Return to dashboard to see connected status

### 4.2 Configure Automation
1. Go to **Settings**
2. Choose your mode:
   - **Manual Mode**: Create posts manually with AI assistance
   - **AI Mode**: Fully automated posting with AI content generation
3. Set posting times (default: 9 AM & 6 PM)
4. Enable platforms and automation features
5. Save settings

### 4.3 Test the System
1. **Manual Test**: Go to "Create Post" and generate AI content
2. **Automation Test**: Enable AI mode and use "Generate Content Now"
3. **Image Test**: Verify AI image generation works
4. **Platform Test**: Create a test post to verify platform connections

---

## 🎯 Step 5: Usage Modes

### 📝 Manual Mode
- Create posts manually using the "Create Post" interface
- Use AI assistance for content and image generation
- Full control over timing and content
- Perfect for curated, high-quality posts

### 🤖 AI Mode
- Fully automated content generation and posting
- Posts created at 9 AM and 6 PM daily
- AI generates professional content with relevant images
- Uses trending topics and business insights
- Ideal for consistent daily presence

---

## 🔍 Step 6: Monitoring

### Dashboard Features
- **Real-time automation status**
- **Connected platforms overview**
- **Recent activity feed**
- **Performance analytics**
- **Content queue status**

### Key Metrics
- Total posts created
- Engagement statistics
- Automation success rate
- AI generation usage

---

## 🛡️ Security Best Practices

1. **Keep API keys secure** - Never commit .env file to git
2. **Use strong passwords** for admin accounts
3. **Regularly refresh tokens** for social media accounts
4. **Monitor API usage** to stay within free tier limits
5. **Backup your database** regularly

---

## 🔧 Troubleshooting

### Common Issues

#### "Gemini API key not found"
- Check your `.env` file has correct `GEMINI_API_KEY`
- Ensure the key is valid and not expired
- Verify you haven't exceeded the 250 requests/day limit

#### "Image generation failed"
- Check internet connection
- Verify ImgBB API key is correct
- Try generating images manually to test

#### "LinkedIn/Instagram connection failed"
- Verify API credentials in `.env`
- Check redirect URIs match exactly
- Ensure apps are in development/live mode

#### "Automation not working"
- Check automation is enabled in settings
- Verify morning/evening times are set
- Look for error messages in console logs

### Getting Help
1. Check console logs for error messages
2. Verify all API keys are correctly configured
3. Test individual components (AI generation, image creation, platform connections)
4. Review the application logs for detailed error information

---

## 🎉 You're All Set!

Your Momentum social media automation platform is now ready! 

### Next Steps:
1. **Connect your accounts** and start with manual mode
2. **Test AI generation** to familiarize yourself with the features
3. **Enable automation** when you're comfortable with the system
4. **Monitor performance** and adjust settings as needed

### Pro Tips:
- Start with LinkedIn-only automation to test
- Use manual mode first to understand AI content quality
- Monitor your API usage to stay within free limits
- Check posts regularly to ensure quality and relevance

### local build commands:
1. **build** docker build -t momentum .
2. **Run Command** docker run -p 5000:5000 -v $(pwd):/app -e FLASK_ENV=development momentum

### db details
- sqlite3 momentum.db 
---

**🚀 Happy Automating!**
