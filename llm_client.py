import os
import openai

class LLMClient:
    def __init__(self, config=None):
        self.config = config or {}
        self.llm_config = self.config.get('llm', {})
        self.provider = self.llm_config.get('provider', 'openai')
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.model = self.llm_config.get('model', 'gpt-4o')
        
        if self.provider == 'openai':
            openai.api_key = self.api_key

    def get_step_action(self, prompt, image_base64=None):
        if self.provider == 'openai':
            client = openai.OpenAI(api_key=self.api_key)
            
            messages = []
            
            if image_base64:
                messages.append({
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        }
                    ]
                })
            else:
                messages.append({"role": "user", "content": prompt})

            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=300
            )
            # Extract the command from the response
            return response.choices[0].message.content.strip()
            
        elif self.provider == 'gemini':
            import google.generativeai as genai
            
            # Configure Gemini
            gemini_key = os.getenv('GEMINI_API_KEY')
            if not gemini_key:
                raise ValueError("GEMINI_API_KEY not found in environment variables")
                
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel(self.model)
            
            content = [prompt]
            if image_base64:
                import base64
                from io import BytesIO
                from PIL import Image
                
                # Decode base64 to Image
                image_data = base64.b64decode(image_base64)
                image = Image.open(BytesIO(image_data))
                content.append(image)
                
            response = model.generate_content(content)
            return response.text.strip()
            
        else:
            # Future: Add support for other providers
            return f"Action for: {prompt}"

# For backward compatibility
def get_step_action(prompt, image_base64=None):
    # Note: This fallback doesn't have access to config, so it defaults to hardcoded values
    # Ideally, the caller should instantiate LLMClient with config.
    client = LLMClient()
    return client.get_step_action(prompt, image_base64)

# Simple test block for LLM integration
if __name__ == "__main__":
    import sys
    step = sys.argv[1] if len(sys.argv) > 1 else "Given I am on the login page"
    client = LLMClient()
    print("Step:", step)
    print("LLM Action:", client.get_step_action(step))
