import os
import requests
import asyncio
import io
import base64
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv
import torch
from diffusers import StableDiffusionPipeline
from PIL import Image
import threading
import time
from ai.translator import translate_text
from fastapi import Body

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create images directory if it doesn't exist
os.makedirs("generated_images", exist_ok=True)

# Mount static files for serving images
app.mount("/images", StaticFiles(directory="generated_images"), name="images")

# Global variable to store the pipeline
pipeline = None
pipeline_lock = threading.Lock()
is_loading = False

class ItineraryRequest(BaseModel):
    days: int
    interests: str
    language: str
    destination: str = None

class PosterRequest(BaseModel):
    prompt: str

class PosterStatus(BaseModel):
    status: str
    message: str
    image_url: str = None

# Store generation status
generation_status = {}

class ChatbotRequest(BaseModel):
    message: str
    language: str  # 'English', 'Telugu', 'Hindi'

class ChatbotResponse(BaseModel):
    response: str
    language: str
    status: str

class ChatbotError(BaseModel):
    error: str
    status: str

def load_stable_diffusion_model():
    """Load Stable Diffusion model once at startup"""
    global pipeline, is_loading
    
    if pipeline is not None:
        return pipeline
    
    with pipeline_lock:
        if pipeline is not None:
            return pipeline
            
        is_loading = True
        print("🚀 Loading Stable Diffusion model...")
        
        try:
            # Use a smaller, faster model for better performance
            model_id = "runwayml/stable-diffusion-v1-5"
            
            # Check if CUDA is available
            device = "cuda" if torch.cuda.is_available() else "cpu"
            # Force float32 precision. Some GPUs (like GTX 16-series) can produce
            # black images with float16 due to numerical instability (NaNs).
            torch_dtype = torch.float32
            
            print(f"Loading model on {device} with dtype: {torch_dtype}...")
            
            pipeline = StableDiffusionPipeline.from_pretrained(
                model_id,
                torch_dtype=torch_dtype,
                use_safetensors=True
                # The 'variant' argument is not used when forcing float32
            )
            
            pipeline = pipeline.to(device)
            
            # Optimize for memory efficiency
            if device == "cuda":
                try:
                    # Use xformers for the best performance and memory usage
                    pipeline.enable_xformers_memory_efficient_attention()
                    print("✅ Using xformers for memory-efficient attention.")
                except Exception:
                    # Fallback to attention slicing if xformers is not available
                    print("⚠️ xformers not available. Falling back to attention slicing.")
                    pipeline.enable_attention_slicing()
            else: # cpu
                pipeline.enable_attention_slicing()
            
            print("✅ Model loaded successfully!")
            is_loading = False
            return pipeline
            
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            is_loading = False
            return None

def generate_image_background(task_id: str, prompt: str):
    """Background task to generate image"""
    global generation_status
    
    try:
        print(f"🎨 Starting image generation for task: {task_id}")
        print(f"📝 Prompt: {prompt}")
        generation_status[task_id] = {"status": "loading_model", "message": "Loading AI model..."}
        
        # Load model if not already loaded
        pipe = load_stable_diffusion_model()
        if pipe is None:
            print(f"❌ Model loading failed for task: {task_id}")
            generation_status[task_id] = {"status": "error", "message": "Failed to load AI model"}
            return
        
        # Disable the safety checker to prevent false positives from creating black images.
        # The checker can sometimes be overly sensitive with non-NSFW prompts.
        def dummy_checker(images, **kwargs):
            return images, [False] * len(images)
        pipe.safety_checker = dummy_checker

        print(f"🚀 Model loaded, starting generation for: {prompt}")
        generation_status[task_id] = {"status": "generating", "message": "Generating your poster..."}
        
        # Enhanced prompt for better tourism poster results with variety
        import random
        
        # Add variety to the prompt style
        style_variations = [
            "vintage poster style",
            "modern travel poster style", 
            "artistic illustration style",
            "photorealistic poster style",
            "watercolor painting style",
            "digital art poster style"
        ]
        
        color_variations = [
            "bright vibrant colors",
            "warm golden colors",
            "cool blue and green tones",
            "rich cultural colors",
            "sunset orange and red tones",
            "traditional Indian color palette"
        ]
        
        selected_style = random.choice(style_variations)
        selected_colors = random.choice(color_variations)
        
        enhanced_prompt = f"""
        A {selected_style} travel tourism poster of {prompt}, 
        featuring Telangana's iconic landmarks, traditional architecture, 
        beautiful landscapes, cultural elements, {selected_colors}, 
        high quality, detailed, artistic, promotional design
        """
        
        negative_prompt = """
        blurry, low quality, distorted, ugly, bad anatomy, 
        text, watermark, signature, dark, gloomy, nsfw, nude
        """
        
        print(f"🎯 Enhanced prompt: {enhanced_prompt}")
        print(f"🚫 Negative prompt: {negative_prompt}")
        
        # Generate image with random seed for variety
        with torch.no_grad():
            # Use random seed for variety in generated images
            random_seed = torch.randint(0, 1000000, (1,)).item()
            # Add variety to generation parameters
            guidance_scale = random.uniform(7.0, 8.5)  # Random guidance scale
            num_steps = random.choice([20, 25, 30])    # Random number of steps
            
            print(f"🎯 Generating image with enhanced prompt...")
            print(f"🎨 Style: {selected_style}, Colors: {selected_colors}")
            print(f"🔧 Parameters: Steps={num_steps}, Guidance={guidance_scale:.2f}, Seed={random_seed}")
            
            result = pipe(
                prompt=enhanced_prompt,
                negative_prompt=negative_prompt,
                num_inference_steps=num_steps,
                guidance_scale=guidance_scale,
                width=512,
                height=768,  # Portrait orientation for poster
                generator=torch.Generator().manual_seed(random_seed)  # Random seed for variety
            )
            image = result.images[0]
        
        print(f"✅ Image generated successfully! Size: {image.size}")
        print(f"📊 Image mode: {image.mode}, Image format: {image.format}")
        
        # Save image to file instead of Base64
        filename = f"poster_{task_id}.png"
        filepath = os.path.join("generated_images", filename)
        image.save(filepath, format='PNG', optimize=True, quality=95)
        
        print(f"💾 Image saved as: {filepath}")
        
        # Verify the file was created and has content
        if os.path.exists(filepath):
            file_size = os.path.getsize(filepath)
            print(f"📁 File size: {file_size} bytes")
            if file_size == 0:
                print("❌ WARNING: Generated file is empty (0 bytes)!")
        else:
            print("❌ ERROR: File was not created!")
        
        # Create image URL
        image_url = f"/images/{filename}"
        
        print(f"🔗 Image URL: {image_url}")
        
        generation_status[task_id] = {
            "status": "completed", 
            "message": "Poster generated successfully!",
            "image_url": image_url,
            "filename": filename
        }
        
        print(f"✅ Task {task_id} completed successfully!")
        
    except Exception as e:
        print(f"❌ Error generating image for task {task_id}: {e}")
        import traceback
        traceback.print_exc()
        generation_status[task_id] = {
            "status": "error", 
            "message": f"Error generating poster: {str(e)}"
        }

@app.on_event("startup")
async def startup_event():
    """Load the model when the server starts"""
    print("🚀 Starting server and loading AI model...")
    # Load model in background thread to avoid blocking startup
    threading.Thread(target=load_stable_diffusion_model, daemon=True).start()

@app.get("/")
def read_root():
    frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "index.html")
    if os.path.exists(frontend_path):
        return FileResponse(frontend_path, media_type="text/html")
    else:
        return {"error": "Frontend file not found", "status": "error"}

@app.get("/model-status")
def get_model_status():
    """Check if the AI model is ready"""
    global pipeline, is_loading
    
    if pipeline is not None:
        return {"status": "ready", "message": "AI model is loaded and ready"}
    elif is_loading:
        return {"status": "loading", "message": "AI model is loading, please wait..."}
    else:
        return {"status": "not_loaded", "message": "AI model not loaded"}

@app.post("/generate-itinerary")
def generate_itinerary(data: ItineraryRequest):
    try:
        # Import the enhanced itinerary generator
        from ai.itinerary_generator import generate_itinerary as generate_itinerary_ai
        
        # Get destination from request if available
        destination = getattr(data, 'destination', None)
        
        # Generate itinerary using the enhanced AI module
        content = generate_itinerary_ai(
            days=data.days,
            interests=data.interests,
            language=data.language,
            destination=destination
        )
        
        return {"itinerary": content, "status": "success"}

    except Exception as e:
        print("Itinerary Generation Error:", e)
        return {"itinerary": f"Error generating itinerary: {str(e)}", "status": "error"}

@app.post("/generate-place-description")
def generate_place_description(data: dict):
    """Generate detailed description of a specific place in Telangana"""
    try:
        from ai.itinerary_generator import generate_place_description as generate_place_desc_ai
        
        place_name = data.get("place_name")
        language = data.get("language", "English")
        
        if not place_name:
            return {"error": "Place name is required", "status": "error"}
        
        content = generate_place_desc_ai(place_name, language)
        return {"description": content, "status": "success"}
        
    except Exception as e:
        print("Place Description Error:", e)
        return {"description": f"Error generating description: {str(e)}", "status": "error"}

@app.post("/generate-poster")
def generate_poster(data: PosterRequest, background_tasks: BackgroundTasks):
    """Start poster generation and return task ID"""
    global pipeline, is_loading
    
    # Check if model is ready
    if pipeline is None and not is_loading:
        return {"error": "AI model not loaded. Please try again in a few moments.", "status": "model_not_ready"}
    
    if is_loading:
        return {"error": "AI model is still loading. Please wait and try again.", "status": "model_loading"}
    
    # Generate unique task ID
    task_id = f"poster_{int(time.time() * 1000)}"
    
    # Start background task
    background_tasks.add_task(generate_image_background, task_id, data.prompt)
    
    return {"task_id": task_id, "status": "started", "message": "Poster generation started"}

@app.get("/poster-status/{task_id}")
def get_poster_status(task_id: str):
    """Check the status of poster generation"""
    global generation_status
    
    if task_id not in generation_status:
        return {"status": "not_found", "message": "Task not found"}
    
    return generation_status[task_id]

@app.delete("/poster-status/{task_id}")
def cleanup_poster_task(task_id: str):
    """Clean up completed task"""
    global generation_status
    
    if task_id in generation_status:
        # Also delete the image file
        if "filename" in generation_status[task_id]:
            filepath = os.path.join("generated_images", generation_status[task_id]["filename"])
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
                    print(f"🗑️ Deleted image file: {filepath}")
            except Exception as e:
                print(f"Error deleting file: {e}")
        
        del generation_status[task_id]
        return {"status": "cleaned", "message": "Task cleaned up"}
    
    return {"status": "not_found", "message": "Task not found"}

@app.post("/chatbot", response_model=ChatbotResponse, response_model_exclude_none=True)
def chatbot_endpoint(data: ChatbotRequest):
    """Conversational AI chatbot for Telangana tourism (English, Telugu, Hindi)"""
    try:
        user_message = data.message
        user_language = data.language
        
        # Translate to English if needed
        if user_language.lower() != "english":
            prompt_en = translate_text(user_message, "English")
        else:
            prompt_en = user_message

        # Call Groq API (Mixtral or LLaMA 3)
        def call_groq_llm(prompt, api_key):
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            data = {
                "model": "llama-3.3-70b-versatile",  # <-- update this line
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 512,
                "temperature": 0.7
            }
            resp = requests.post(url, headers=headers, json=data)
            print("Groq API response:", resp.status_code, resp.text)
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]

        if not GROQ_API_KEY:
            return {"error": "GROQ_API_KEY not set in environment.", "status": "error"}

        llm_response_en = call_groq_llm(prompt_en, GROQ_API_KEY)

        # Translate back to user language if needed
        if user_language.lower() != "english":
            llm_response = translate_text(llm_response_en, user_language)
        else:
            llm_response = llm_response_en

        return {"response": llm_response, "language": user_language, "status": "success"}
    except Exception as e:
        print(f"Chatbot error: {e}")
        return {"response": f"Error: {str(e)}", "language": data.language, "status": "error"}

# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "model_ready": pipeline is not None,
        "model_loading": is_loading,
        "device": "cuda" if torch.cuda.is_available() else "cpu"
    }

@app.post("/speech-to-text")
def speech_to_text(audio_data: dict):
    """
    Process speech audio data to text (for future enhancement)
    Currently using client-side Web Speech API
    """
    try:
        # Placeholder for future server-side STT implementation
        # Could integrate with Google Speech-to-Text, Azure Speech, etc.
        return {"status": "success", "text": "Server-side STT not implemented yet"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/text-to-speech")
def text_to_speech(text_data: dict):
    """
    Convert text to speech audio (for future enhancement)
    Currently using client-side Web Speech API
    """
    try:
        # Placeholder for future server-side TTS implementation
        # Could integrate with Google TTS, Azure Speech, Coqui TTS, etc.
        return {"status": "success", "audio_url": "Server-side TTS not implemented yet"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    import uvicorn
    print("�� Starting Telangana Tourism AI API...")
    uvicorn.run(app, host="0.0.0.0", port=8000)