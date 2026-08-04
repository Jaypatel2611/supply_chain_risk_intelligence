# ml-service/scripts/quantize_model.py
"""
Quantizes the trained SCRIPClassifier (best_model.pt) to INT8 for
CPU-efficient production inference. Saves best_model_quantized.pt.

Run from ml-service/ with venv active:
    python scripts/quantize_model.py
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import torch
from torch import nn
from training.model import SCRIPClassifier  # adjust import path if class lives elsewhere

CHECKPOINT_DIR = PROJECT_ROOT / "models" / "checkpoints"
FP32_PATH = CHECKPOINT_DIR / "best_model.pt"
QUANTIZED_PATH = CHECKPOINT_DIR / "best_model_quantized.pt"


def quantize():
    print(f"Loading fp32 checkpoint from {FP32_PATH} ...")
    model = SCRIPClassifier()  # adjust constructor args if required (e.g. num_labels)
    state_dict = torch.load(FP32_PATH, map_location="cpu")
    model.load_state_dict(state_dict)
    model.eval()

    fp32_size = FP32_PATH.stat().st_size / (1024 * 1024)
    print(f"fp32 size on disk: {fp32_size:.1f} MB")

    print("Applying dynamic INT8 quantization to nn.Linear layers...")
    quantized_model = torch.quantization.quantize_dynamic(
        model,
        {nn.Linear},
        dtype=torch.qint8
    )

    # IMPORTANT: save state_dict only, not the full model object.
    # Saving the full model object can pull in fp32 buffers/embedding
    # tables that were never targeted by quantize_dynamic (it only
    # touches nn.Linear — nn.Embedding stays fp32 regardless), which
    # is the most likely reason a prior save came out ~132MB instead
    # of the expected ~65MB. state_dict-only save keeps the output
    # honest about what's actually quantized vs what isn't.
    torch.save(quantized_model.state_dict(), QUANTIZED_PATH)

    quantized_size = QUANTIZED_PATH.stat().st_size / (1024 * 1024)
    print(f"Quantized size on disk: {quantized_size:.1f} MB")
    print(f"Compression ratio: {fp32_size / quantized_size:.2f}x")

    if quantized_size > fp32_size * 0.6:
        print(
            "\n⚠ WARNING: quantized size is larger than expected for INT8 "
            "dynamic quantization (typically ~4x smaller for Linear-heavy "
            "models). DistilBERT's embedding layer (nn.Embedding) is NOT "
            "quantized by quantize_dynamic({nn.Linear}) — it stays fp32 and "
            "dominates model size, since it's the largest parameter block. "
            "This is expected behavior, not a bug, but explains why overall "
            "compression is lower than a naive 4x estimate. If you need "
            "smaller, look into embedding quantization or ONNX export — "
            "out of scope for this fix."
        )

    print("\n✅ Quantization complete.")


if __name__ == "__main__":
    quantize()