# backend/ai/image_generator.py
from diffusers import StableDiffusionPipeline
import torch
import os

# Load the Stable Diffusion pipeline
pipe = StableDiffusionPipeline.from_pretrained(
    "runwayml/stable-diffusion-v1-5",
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
)
pipe = pipe.to("cuda" if torch.cuda.is_available() else "cpu")

def generate_poster(prompt: str, output_path: str = "poster.png"):
    image = pipe(prompt).images[0]
    image.save(output_path)
    return output_path