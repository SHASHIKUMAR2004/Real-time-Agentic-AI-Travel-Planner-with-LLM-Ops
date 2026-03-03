from diffusers import DiffusionPipeline
import torch
from PIL import Image

# Install required packages first:
# pip install diffusers transformers accelerate torch torchvision

def generate_image():
    try:
        # Load the model (first time will download ~4GB)
        pipe = DiffusionPipeline.from_pretrained(
            "runwayml/stable-diffusion-v1-5",
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            use_safetensors=True
        )
        
        # Use GPU if available, otherwise CPU
        device = "cuda" if torch.cuda.is_available() else "cpu"
        pipe = pipe.to(device)
        
        # Generate image
        prompt = "A colorful travel poster of Telangana tourism with Charminar and nature"
        image = pipe(prompt, num_inference_steps=20, guidance_scale=7.5).images[0]
        
        # Save the image
        image.save("telangana_poster.png")
        print("✅ Image generated successfully: telangana_poster.png")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    generate_image()