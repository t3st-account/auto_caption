import ollama

class CaptionGen:
    def __init__(self):
        pass

    def generate_caption(self,encoded_image, language):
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
        print(f"{prompt}")
        caption = ollama.generate('llava', prompt, images=[encoded_image], stream=False)
        return caption['response']
        