import re
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
import os
import requests
import torch

model_name = "facebook/nllb-200-distilled-600M"

# Global variables for lazy loading
model = None
tokenizer = None
device = None

def load_model():
    global model, tokenizer, device
    if model is not None:
        return
    
    print("🔧 Loading NLLB translation model...")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"📊 Using device: {device} (CUDA available: {torch.cuda.is_available()})")
    
    try:
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

        # Move model to GPU if available
        if torch.cuda.is_available():
            # Check GPU memory
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3  # GB
            print(f"💾 GPU memory: {gpu_memory:.1f}GB")

            if gpu_memory >= 8:  # If 8GB+ GPU, use full precision
                model = model.to('cuda')
                print("✅ Model moved to GPU (full precision)")
            else:  # For smaller GPUs, use half precision
                model = model.to('cuda').half()
                print("✅ Model moved to GPU (half precision for memory efficiency)")
        else:
            print("📱 Model staying on CPU")

    except Exception as e:
        print(f"❌ Error loading model: {e}")
        # Fallback to CPU
        device = "cpu"
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

lang_map = {
    "English": "eng_Latn",
    "Telugu": "tel_Telu", 
    "Hindi": "hin_Deva",
    "Urdu": "urd_Arab",
    "Tamil": "tam_Taml",
    "Kannada": "kan_Knda",
    "Marathi": "mar_Deva",
    "Bengali": "ben_Beng",
    "Gujarati": "guj_Gujr",
    "Punjabi": "pan_Guru"
}

def strip_markdown(text):
    # Remove bold, italics, bullets, and numbered lists
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)  # **bold**
    text = re.sub(r'\*([^*]+)\*', r'\1', text)      # *italic*
    text = re.sub(r'^\s*\*\s*', '', text, flags=re.MULTILINE)  # bullet points
    text = re.sub(r'^\s*\d+\.\s*', '', text, flags=re.MULTILINE)  # numbered lists
    return text

def clean_repetitions(text):
    # Remove excessive repeated symbols or lines
    text = re.sub(r'(\*{3,}|\\1{3,})+', '', text)  # Remove long runs of * or \1
    lines = text.splitlines()
    cleaned = []
    for line in lines:
        if line.strip() and (not cleaned or line.strip() != cleaned[-1].strip()):
            cleaned.append(line)
    return '\n'.join(cleaned)

def chunk_text(text, max_chunk_size=800):
    # Try to chunk at paragraph or bullet boundaries
    paragraphs = re.split(r'\n\s*\n', text)
    chunks = []
    current_chunk = ""
    for para in paragraphs:
        if len(current_chunk) + len(para) > max_chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = para
        else:
            if current_chunk:
                current_chunk += "\n\n" + para
            else:
                current_chunk = para
    if current_chunk:
        chunks.append(current_chunk.strip())
    return chunks

def translate_text(text: str, target_language: str) -> str:
    try:
        # Load model if not loaded
        load_model()
        
        if target_language.lower() == "english":
            return text

        tgt_code = lang_map.get(target_language)
        if not tgt_code:
            raise ValueError(f"Unsupported language: {target_language}. Supported: {list(lang_map.keys())}")

        # Clean markdown before translation
        text = strip_markdown(text)

        # Use GPU if available
        device = 0 if torch.cuda.is_available() else -1
        print(f"🔧 Device detection: CUDA available = {torch.cuda.is_available()}, Using device = {device}")

        try:
            translator = pipeline(
                "translation",
                model=model,
                tokenizer=tokenizer,
                src_lang="eng_Latn",
                tgt_lang=tgt_code
                # Removed device parameter - pipeline auto-detects model device
            )
            print(f"✅ Translation pipeline created successfully")
        except Exception as pipeline_error:
            print(f"❌ Failed to create pipeline: {pipeline_error}")
            raise

        # Chunk if too long
        if len(text) > 1000:
            chunks = chunk_text(text, max_chunk_size=800)
            translated_chunks = []
            for i, chunk in enumerate(chunks):
                try:
                    print(f"🔄 Translating chunk {i+1}/{len(chunks)} (GPU memory: {torch.cuda.memory_allocated()/1024**2:.1f}MB used)" if torch.cuda.is_available() else f"🔄 Translating chunk {i+1}/{len(chunks)}")
                    translated_chunk = translator(chunk, max_length=1024, truncation=True)
                    translated_chunks.append(clean_repetitions(translated_chunk[0]['translation_text']))

                    # Clear GPU cache if using GPU
                    if torch.cuda.is_available():
                        torch.cuda.empty_cache()

                except Exception as chunk_error:
                    print(f"❌ Error translating chunk {i+1}: {chunk_error}")
                    translated_chunks.append(chunk)
            return "\n\n".join(translated_chunks)
        else:
            print(f"🔄 Translating text (GPU memory: {torch.cuda.memory_allocated()/1024**2:.1f}MB used)" if torch.cuda.is_available() else "🔄 Translating text")
            translated = translator(text, max_length=1024, truncation=True)
            result = clean_repetitions(translated[0]['translation_text'])

            # Clear GPU cache
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

            return result

    except Exception as e:
        print(f"Translation error: {e}")
        return text

def generate_multilingual_content(base_content: str, target_language: str) -> str:
    if target_language.lower() == "english":
        return base_content
    print(f"🌐 Translating content to {target_language}...")
    translated_content = translate_text(base_content, target_language)
    print(f"✅ Translation completed!")
    return translated_content

def call_groq_llm(prompt, api_key):
    url = "https://api.groq.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "mixtral-8x7b-32768",  # or "llama3-70b-8192"
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 512,
        "temperature": 0.7
    }
    response = requests.post(url, headers=headers, json=data)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]