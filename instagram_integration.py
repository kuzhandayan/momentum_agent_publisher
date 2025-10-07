"""
Instagram API Integration for Momentum Social Media Platform
Handles Instagram Basic Display API and posting functionality
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

class InstagramAPI:
    def __init__(self):
        self.client_id = os.getenv('INSTAGRAM_CLIENT_ID')
        self.client_secret = os.getenv('INSTAGRAM_CLIENT_SECRET')
        self.redirect_uri = os.getenv('INSTAGRAM_REDIRECT_URI', 'http://localhost:5000/auth/instagram/callback')
        self.base_url = 'https://graph.instagram.com'
        
    def get_auth_url(self, state=None):
        """Generate Instagram OAuth authorization URL"""
        scope = 'user_profile,user_media'
        auth_url = f"https://api.instagram.com/oauth/authorize"
        params = {
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'scope': scope,
            'response_type': 'code',
            'state': state or 'momentum_instagram_auth'
        }
        
        query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
        return f"{auth_url}?{query_string}"
    
    def exchange_code_for_token(self, code):
        """Exchange authorization code for access token"""
        token_url = 'https://api.instagram.com/oauth/access_token'
        
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'grant_type': 'authorization_code',
            'redirect_uri': self.redirect_uri,
            'code': code
        }
        
        response = requests.post(token_url, data=data)
        
        if response.status_code == 200:
            short_token = response.json().get('access_token')
            return self.get_long_lived_token(short_token)
        else:
            print(f"Instagram token exchange failed: {response.status_code} - {response.text}")
            return None
    
    def get_long_lived_token(self, short_token):
        """Convert short-lived token to long-lived token (60 days)"""
        url = f"{self.base_url}/access_token"
        params = {
            'grant_type': 'ig_exchange_token',
            'client_secret': self.client_secret,
            'access_token': short_token
        }
        
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Long-lived token exchange failed: {response.status_code}")
            return {'access_token': short_token}  # Fallback to short token
    
    def get_user_profile(self, access_token):
        """Get Instagram user profile information"""
        url = f"{self.base_url}/me"
        params = {
            'fields': 'id,username,account_type,media_count',
            'access_token': access_token
        }
        
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Instagram profile fetch failed: {response.status_code}")
            return None
    
    def create_media_container(self, access_token, image_url, caption):
        """Create a media container for Instagram posting"""
        user_profile = self.get_user_profile(access_token)
        if not user_profile:
            return None
        
        user_id = user_profile['id']
        url = f"{self.base_url}/{user_id}/media"
        
        data = {
            'image_url': image_url,
            'caption': caption,
            'access_token': access_token
        }
        
        response = requests.post(url, data=data)
        
        if response.status_code == 200:
            return response.json().get('id')
        else:
            print(f"Media container creation failed: {response.status_code} - {response.text}")
            return None
    
    def publish_media(self, access_token, creation_id):
        """Publish the media container to Instagram"""
        user_profile = self.get_user_profile(access_token)
        if not user_profile:
            return None
        
        user_id = user_profile['id']
        url = f"{self.base_url}/{user_id}/media_publish"
        
        data = {
            'creation_id': creation_id,
            'access_token': access_token
        }
        
        response = requests.post(url, data=data)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Media publishing failed: {response.status_code} - {response.text}")
            return None
    
    def post_to_instagram(self, access_token, content, image_url):
        """Post content with image to Instagram"""
        if not image_url:
            return {'success': False, 'error': 'Instagram requires an image for posting'}
        
        try:

            creation_id = self.create_media_container(access_token, image_url, content)
            
            if not creation_id:
                return {'success': False, 'error': 'Failed to create media container'}
            

            import time
            time.sleep(2) 
            
            result = self.publish_media(access_token, creation_id)
            
            if result:
                return {'success': True, 'post_id': result.get('id')}
            else:
                return {'success': False, 'error': 'Failed to publish media'}
                
        except Exception as e:
            error_msg = f"Instagram posting error: {str(e)}"
            print(error_msg)
            return {'success': False, 'error': error_msg}


instagram_api = InstagramAPI()

def is_instagram_configured():
    """Check if Instagram API credentials are configured"""
    return all([
        os.getenv('INSTAGRAM_CLIENT_ID'),
        os.getenv('INSTAGRAM_CLIENT_SECRET')
    ])

def post_to_instagram_with_retry(access_token, content, image_url, max_retries=3):
    """Post to Instagram with retry logic"""
    if not image_url:
        return {'success': False, 'error': 'Instagram requires an image for posting'}
    
    for attempt in range(max_retries):
        try:
            result = instagram_api.post_to_instagram(access_token, content, image_url)
            if result['success']:
                print(f" Instagram post successful on attempt {attempt + 1}")
                return result
            else:
                print(f" Instagram post failed on attempt {attempt + 1}: {result['error']}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(10)  # Wait longer for Instagram
        except Exception as e:
            print(f" Instagram API error on attempt {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                import time
                time.sleep(10)
    
    return {'success': False, 'error': f'Failed after {max_retries} attempts'}
