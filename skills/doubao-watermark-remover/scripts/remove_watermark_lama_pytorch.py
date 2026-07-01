#!/usr/bin/env python3
"""
LaMa AI Inpainting - Video Watermark Removal (PyTorch JIT Version)
Uses PyTorch JIT model for seamless watermark removal.
No 512x512 limitation - processes full resolution directly.
"""
import argparse
import os
import subprocess
import sys
import tempfile
import time

import cv2
import numpy as np
import torch


def norm_img(np_img):
    """Normalize image to [C, H, W] float32 [0,1]"""
    if len(np_img.shape) == 2:
        np_img = np_img[:, :, np.newaxis]
    np_img = np.transpose(np_img, (2, 0, 1))
    np_img = np_img.astype("float32") / 255
    return np_img


def pad_img_to_modulo(img, mod=8):
    """Pad image to be divisible by mod"""
    if len(img.shape) == 2:
        img = img[:, :, np.newaxis]
    height, width = img.shape[:2]
    out_height = ((height + mod - 1) // mod) * mod
    out_width = ((width + mod - 1) // mod) * mod
    return np.pad(
        img,
        ((0, out_height - height), (0, out_width - width), (0, 0)),
        mode="symmetric",
    )


class LaMaInpainter:
    """LaMa inpainting model wrapper using PyTorch JIT."""

    def __init__(self, model_path=None, device="cpu"):
        if model_path is None:
            model_path = os.path.expanduser("~/.cache/torch/hub/checkpoints/big-lama.pt")

        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"LaMa model not found at: {model_path}\n"
                f"Download from: https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt"
            )

        print(f"Loading LaMa model: {model_path}")
        self.device = torch.device(device)
        self.model = torch.jit.load(model_path, map_location="cpu").to(self.device)
        self.model.eval()
        print(f"LaMa model loaded on {self.device}")

    def inpaint(self, image, mask):
        """
        Inpaint image using LaMa model.

        Args:
            image: numpy array, shape [H, W, C], BGR, uint8
            mask: numpy array, shape [H, W], uint8 (255 = inpaint region)

        Returns:
            inpainted image: numpy array, shape [H, W, C], BGR, uint8
        """
        original_h, original_w = image.shape[:2]

        # Convert BGR to RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Pad image and mask to mod 8
        pad_image = pad_img_to_modulo(image_rgb)
        pad_mask = pad_img_to_modulo(mask[:, :, np.newaxis])[:, :, 0]

        # Normalize
        image_tensor = torch.from_numpy(norm_img(pad_image)).unsqueeze(0).to(self.device)
        mask_tensor = torch.from_numpy(norm_img(pad_mask))
        mask_tensor = (mask_tensor > 0) * 1
        mask_tensor = mask_tensor.unsqueeze(0).to(self.device)

        # Run inference
        with torch.inference_mode():
            output = self.model(image_tensor, mask_tensor)

        # Post-process
        result = output[0].permute(1, 2, 0).cpu().numpy()
        result = np.clip(result * 255, 0, 255).astype("uint8")
        result = result[:original_h, :original_w, :]  # Crop back to original size
        result_bgr = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)

        return result_bgr


def create_watermark_mask(h, w, regions):
    """
    Create a binary mask for watermark regions.

    Args:
        h, w: image dimensions
        regions: list of (x, y, width, height) tuples

    Returns:
        mask: numpy array [H, W], uint8, 255 = watermark region
    """
    mask = np.zeros((h, w), dtype=np.uint8)
    for x, y, rw, rh in regions:
        x1 = max(0, int(x))
        y1 = max(0, int(y))
        x2 = min(w, int(x + rw))
        y2 = min(h, int(y + rh))

        # Add some padding for better coverage
        pad = 5
        x1 = max(0, x1 - pad)
        y1 = max(0, y1 - pad)
        x2 = min(w, x2 + pad)
        y2 = min(h, y2 + pad)

        mask[y1:y2, x1:x2] = 255
    return mask


def process_video(input_path, output_path, regions, model_path=None, device="cpu", fps=None):
    """
    Process video to remove watermarks using LaMa inpainting.

    Args:
        input_path: path to input video
        output_path: path to output video
        regions: list of (x, y, width, height) watermark regions
        model_path: path to LaMa PyTorch JIT model
        device: "cpu" or "mps" (Apple Silicon GPU)
        fps: output FPS (None = same as input)
    """
    # Initialize inpainter
    inpainter = LaMaInpainter(model_path, device)

    # Create temp directory for frames
    with tempfile.TemporaryDirectory() as tmpdir:
        frames_dir = os.path.join(tmpdir, "frames")
        os.makedirs(frames_dir)

        # Extract frames using ffmpeg
        print("Extracting frames...")
        extract_cmd = [
            "ffmpeg", "-y", "-i", input_path,
            "-q:v", "2",
            os.path.join(frames_dir, "frame_%06d.png")
        ]
        subprocess.run(extract_cmd, capture_output=True, check=True)

        # Count frames
        frames = sorted([f for f in os.listdir(frames_dir) if f.endswith(".png")])
        total_frames = len(frames)
        print(f"Total frames: {total_frames}")

        if total_frames == 0:
            print("ERROR: No frames extracted!")
            sys.exit(1)

        # Read first frame to get dimensions
        first_frame = cv2.imread(os.path.join(frames_dir, frames[0]))
        h, w = first_frame.shape[:2]

        # Create mask
        mask = create_watermark_mask(h, w, regions)
        print(f"Image size: {w}x{h}")
        print(f"Watermark regions: {regions}")
        print(f"Mask pixels: {np.count_nonzero(mask)} ({np.count_nonzero(mask) / (h * w) * 100:.2f}%)")

        # Process each frame
        print(f"Processing {total_frames} frames with LaMa AI Inpainting...")
        start_time = time.time()

        for i, frame_name in enumerate(frames):
            frame_path = os.path.join(frames_dir, frame_name)
            frame = cv2.imread(frame_path)

            if frame is None:
                print(f"  WARNING: Could not read frame {frame_name}")
                continue

            # Inpaint
            result = inpainter.inpaint(frame, mask)

            # Save result (overwrite original)
            cv2.imwrite(frame_path, result)

            # Progress
            elapsed = time.time() - start_time
            if i > 0:
                eta = elapsed / (i + 1) * (total_frames - i - 1)
            else:
                eta = 0

            pct = (i + 1) / total_frames * 100
            fps_rate = (i + 1) / elapsed if elapsed > 0 else 0
            sys.stdout.write(
                f"\r  Progress: {pct:.1f}% ({i+1}/{total_frames}) "
                f"Speed: {fps_rate:.1f} fps ETA: {eta:.0f}s"
            )
            sys.stdout.flush()

        print(f"\n  Processing complete! Total time: {time.time() - start_time:.1f}s")

        # Reassemble video using ffmpeg
        print("Reassembling video...")
        assemble_cmd = [
            "ffmpeg", "-y",
            "-i", os.path.join(frames_dir, "frame_%06d.png"),
            "-i", input_path,  # audio source
            "-map", "0:v",
            "-map", "1:a?",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-shortest",
            output_path
        ]
        subprocess.run(assemble_cmd, capture_output=True, check=True)

    print(f"Output saved to: {output_path}")
    size_mb = os.path.getsize(output_path) / 1024 / 1024
    print(f"Output size: {size_mb:.1f} MB")


def main():
    parser = argparse.ArgumentParser(description="Remove watermarks from video using LaMa AI Inpainting")
    parser.add_argument("input", help="Input video file path")
    parser.add_argument("-o", "--output", help="Output video file path")
    parser.add_argument("--model", help="Path to LaMa PyTorch JIT model", default=None)
    parser.add_argument("--device", choices=["cpu", "mps"], default="cpu",
                        help="Device to use (cpu or mps for Apple Silicon)")
    parser.add_argument(
        "--regions", nargs=4, type=int, action="append",
        metavar=("X", "Y", "W", "H"),
        help="Watermark region (x y width height), can specify multiple"
    )
    args = parser.parse_args()

    if args.output is None:
        base, ext = os.path.splitext(args.input)
        args.output = f"{base}_lama去水印{ext}"

    # Default regions for "豆包AI生成" watermark
    # Based on precise pixel-level measurement of actual watermark bounds + safety margin
    # Top-left watermark measured: Y=26~76, X=58~399 → with 8px margin: Y=18~84, X=48~410
    # Bottom-right watermark measured: Y=1143~1265, X=344~714 → current coverage OK
    if not args.regions:
        print("No regions specified, using default 豆包AI生成 watermark positions")
        print("  Top-left: x=45, y=16, w=370, h=70")
        print("  Bottom-right: x=320, y=1125, w=410, h=145")
        args.regions = [
            [45, 16, 370, 70],     # 左上角 (扩大覆盖: 原y=15~55→y=16~86, 原 x=5~335→x=45~415)
            [320, 1125, 410, 145], # 右下角 (稍作扩大确保覆盖)
        ]

    process_video(args.input, args.output, args.regions, args.model, args.device)


if __name__ == "__main__":
    main()
