import ollama
import httpx
import asyncio
import json

class CaptionGen:
    def __init__(self):
        pass

    def test_ollama():
        try:
            response = ollama.list()
            models = [model['name'] for model in response.get('models', [])]
            if 'llava:latest' not in models:
                return 2
            return 0
        except httpx.ConnectError:
            return 1

        
    async def generate_caption(self, encoded_image, language):
        
        
        prompts = {
            'English': 'What is in this image: Respond in English',
            'German': 'Was ist in diesem Bild: Antworten Sie auf Deutsch',
            'Spanish': 'Qué hay en esta imagen: Responda en español',
            'French': 'Que y a-t-il dans cette image : Répondez en français',
            'Chinese': '这张图片中有什么：用中文回答'
        }

        if language not in prompts:
            raise ValueError("Unsupported language")
        prompt = prompts[language]

        try:
            caption_generator = await asyncio.to_thread(ollama.generate, 'llava', prompt, images=[encoded_image], stream=False)
            
            if isinstance(caption_generator, dict) and 'response' in caption_generator:
                return caption_generator['response']
            elif hasattr(caption_generator, '__iter__'):
                response = "".join([chunk['response'] for chunk in caption_generator])
                return response
            else:
                return "Unexpected response format."
        except ollama.ResponseError as e:
            if e.status_code == 404:
                await asyncio.to_thread(ollama.pull, "llava:latest")
                return f"Ollama returned an error:\n\t{e}"
