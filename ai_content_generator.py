from google import genai
import os
from dotenv import load_dotenv
import requests
import uuid
import base64

load_dotenv()

class MomentumAI:
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if self.api_key and self.api_key != 'your_gemini_api_key_here':
            try:
                # Initialize the client with your API key
                self.client = genai.Client(api_key=self.api_key)
                print("✅ Gemini AI initialized successfully")
            except Exception as e:
                print(f"❌ Gemini initialization error: {e}")
                self.client = None
        else:
            self.client = None
            print("⚠️ Gemini API key not found - using fallback content")
    
    def generate_content(self, topic, content_type, platform="linkedin"):
        """Generate AI content based on topic and type"""
        if not self.client:
            return self._fallback_content(topic, content_type)
        
        prompt = self._create_prompt(topic, content_type, platform)
        
        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            print(f"✅ AI generated content for: {topic}")
            return response.text
        except Exception as e:
            print(f"❌ AI Generation Error: {e}")
            return self._fallback_content(topic, content_type)
    
    def generate_images(self, topic, count=2):
        """Generate 1-2 images for the given topic using free APIs"""
        generated_images = []
        
        try:
            # Method 1: Try Pollinations API (completely free, no API key needed)
            image_prompts = [
                f"Professional social media graphic about {topic}, modern design, clean layout",
                f"Engaging visual illustration for {topic}, business style, minimalist"
            ]
            
            for i, prompt in enumerate(image_prompts[:count]):
                image_url = self._generate_pollinations_image(prompt)
                if image_url:
                    # Upload to ImgBB for permanent storage
                    permanent_url = self._upload_generated_image(image_url)
                    if permanent_url:
                        generated_images.append({
                            'url': permanent_url,
                            'prompt': prompt,
                            'id': i + 1,
                            'service': 'Pollinations + ImgBB'
                        })
            
            return generated_images
            
        except Exception as e:
            print(f"❌ Image generation error: {e}")
            return []
    
    def _generate_pollinations_image(self, prompt):
        """Generate image using free Pollinations API"""
        try:
            # Clean prompt for URL
            clean_prompt = prompt.replace(' ', '%20').replace(',', '').replace('!', '').replace('?', '')
            clean_prompt = clean_prompt.replace(':', '').replace(';', '')
            
            # Pollinations API URL (completely free)
            image_url = f"https://image.pollinations.ai/prompt/{clean_prompt}?width=1024&height=1024&nologo=true"
            
            # Test if image is accessible
            response = requests.head(image_url, timeout=10)
            if response.status_code == 200:
                return image_url
            
            return None
            
        except Exception as e:
            print(f"Pollinations API error: {e}")
            return None
    
    def _upload_generated_image(self, image_url):
        """Upload generated image to ImgBB for permanent storage"""
        try:
            imgbb_api_key = os.getenv('IMGBB_API_KEY')
            if not imgbb_api_key or imgbb_api_key == 'temp_key_for_demo':
                print("⚠️ ImgBB API key not found - returning temporary URL")
                return image_url  # Return original URL if no ImgBB key
            
            # Download image from Pollinations
            response = requests.get(image_url, timeout=30)
            if response.status_code != 200:
                return image_url
            
            # Upload to ImgBB for permanent storage
            url = "https://api.imgbb.com/1/upload"
            payload = {
                "key": imgbb_api_key,
                "image": base64.b64encode(response.content)
            }
            
            upload_response = requests.post(url, data=payload, timeout=60)
            
            if upload_response.status_code == 200:
                data = upload_response.json()
                if data.get('success'):
                    return data['data']['url']
            
            # Return original URL if upload fails
            return image_url
            
        except Exception as e:
            print(f"Image upload error: {e}")
            return image_url  # Return original URL as fallback
    
    def generate_content_with_images(self, topic, content_type, platform="linkedin", generate_images=True):
        """Generate both content and images together"""
        # Generate text content
        content = self.generate_content(topic, content_type, platform)
        
        # Generate images if requested
        images = []
        if generate_images:
            print(f"🖼️ Generating images for: {topic}")
            images = self.generate_images(topic, count=2)
            print(f"✅ Generated {len(images)} images")
        
        return {
            'content': content,
            'images': images,
            'topic': topic,
            'content_type': content_type,
            'platform': platform
        }
    
    def _create_prompt(self, topic, content_type, platform):
        """Create optimized prompts for different content types"""
        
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
            Style: {platform_guidelines.get(platform, platform_guidelines['linkedin'])}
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
            Style: {platform_guidelines.get(platform, platform_guidelines['linkedin'])}
            """,
            
            "industry_news": f"""
            Create a post about recent developments in {topic}.
            
            Requirements:
            - Reference current trends or updates (you can be general about timing)
            - Provide analysis and perspective on the implications
            - Include what this means for professionals in the field
            - Add industry-relevant hashtags at the end
            - Encourage discussion with a question
            - Keep it under 1500 characters
            
            Topic: {topic}
            Platform: {platform}
            Style: {platform_guidelines.get(platform, platform_guidelines['linkedin'])}
            """,
            
            "personal_story": f"""
            Create a personal story post related to {topic}.
            
            Requirements:
            - Share a relatable experience or lesson learned
            - Include challenges faced and outcomes achieved
            - Make it authentic and genuine in tone
            - Connect the story to broader themes relevant to your audience
            - Encourage others to share their experiences
            - Keep it under 1500 characters
            
            Topic: {topic}
            Platform: {platform}
            Style: {platform_guidelines.get(platform, platform_guidelines['linkedin'])}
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
            Style: {platform_guidelines.get(platform, platform_guidelines['linkedin'])}
            """
        }
        
        return content_prompts.get(content_type, content_prompts["professional"])
    
    def _fallback_content(self, topic, content_type):
        """Fallback content if AI fails or API key missing"""
        return f"""🚀 Exploring {topic} in today's digital landscape!

The world of {topic} continues to evolve rapidly, bringing exciting opportunities and new challenges for professionals everywhere.

Key insights about {topic}:
• Innovation drives progress and opens new possibilities
• Staying updated is crucial for success in this field
• Community knowledge sharing accelerates growth

What's your experience with {topic}? I'd love to hear your thoughts and insights in the comments below!

#Innovation #Technology #Growth #{topic.replace(' ', '').replace(',', '')} #SocialMedia #Automation"""

# Initialize the AI generator
momentum_ai = MomentumAI()
