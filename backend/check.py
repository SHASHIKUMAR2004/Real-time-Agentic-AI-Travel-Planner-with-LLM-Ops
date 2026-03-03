import tensorflow as tf
print(tf.config.list_physical_devices('GPU'))
import torch

is_available = torch.cuda.is_available()
print(f"Is CUDA (GPU) available for PyTorch? -> {is_available}")

if is_available:
    print(f"Number of GPUs found: {torch.cuda.device_count()}")
    print(f"GPU Name: {torch.cuda.get_device_name(0)}")
else:
    print("\nPyTorch cannot detect your GPU.")
    print("This could be because:")
    print("1. You don't have the correct NVIDIA drivers installed.")
    print("2. You haven't installed the NVIDIA CUDA Toolkit.")
    print("3. You installed the CPU-only version of PyTorch.")
    print("   (To fix, run: pip uninstall torch; pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118)")
