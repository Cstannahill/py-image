"""
AI Image Enhancement Service using RealESRGAN
"""

from io import BytesIO
import logging
from pathlib import Path
from typing import Optional, Tuple

from PIL import Image


logger = logging.getLogger(__name__)


def _load_enhancement_runtime():
    try:
        import cv2
        import numpy as np
        import sys

        try:
            import torchvision.transforms.functional_tensor  # noqa: F401
        except ModuleNotFoundError:
            import torchvision.transforms.functional as functional

            sys.modules["torchvision.transforms.functional_tensor"] = functional

        from basicsr.archs.rrdbnet_arch import RRDBNet
        from realesrgan import RealESRGANer
    except ImportError as exc:
        raise RuntimeError(
            "Enhancement dependencies are not installed. Install requirements-enhancement.txt before using enhancement endpoints."
        ) from exc

    return cv2, np, RRDBNet, RealESRGANer


class EnhancementService:
    """
    Service for AI-powered image enhancement using RealESRGAN model.
    Follows singleton pattern to load model once.
    """

    def __init__(self, model_dir: Optional[str] = None):
        """
        Initialize the enhancement service with RealESRGAN model.

        Args:
            model_dir: Directory to store/cache models. Defaults to ./models/
        """
        cv2, np, rrdbnet, realesrganer = _load_enhancement_runtime()

        self._cv2 = cv2
        self._np = np
        self._rrdbnet = rrdbnet
        self._realesrganer = realesrganer
        self.model_dir = Path(model_dir) if model_dir else Path("./models")
        self.model_dir.mkdir(parents=True, exist_ok=True)

        logger.info("Loading AI enhancement model")
        self.model = self._load_model()
        logger.info("Enhancement model loaded")

    def _load_model(self):
        """Load or download the RealESRGAN model."""
        model_path = self.model_dir / "RealESRGAN_x4plus.pth"

        # Download model if not present
        if not model_path.exists():
            import urllib.request

            logger.info("Downloading enhancement model to %s", model_path)
            urllib.request.urlretrieve(
                "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth",
                model_path,
            )
            logger.info("Enhancement model download complete")

        # Initialize model
        model = self._rrdbnet(
            num_in_ch=3,
            num_out_ch=3,
            num_feat=64,
            num_block=23,
            num_grow_ch=32,
            scale=4,
        )

        upsampler = self._realesrganer(
            scale=4,
            model_path=str(model_path),
            model=model,
            tile=256,
            tile_pad=10,
            pre_pad=0,
            half=False,
        )
        return upsampler

    def enhance_image(self, image_data: bytes) -> Tuple[BytesIO, int, int, int, int]:
        """
        Enhance image using AI upscaling (4x) with post-processing.

        Args:
            image_data: Raw image bytes

        Returns:
            Tuple of (enhanced_image_bytesio, orig_w, orig_h, new_w, new_h)
        """
        # Convert bytes to OpenCV image
        nparr = self._np.frombuffer(image_data, self._np.uint8)
        img = self._cv2.imdecode(nparr, self._cv2.IMREAD_UNCHANGED)

        if img is None:
            raise ValueError("Could not decode image data")

        orig_h, orig_w = img.shape[:2]

        # AI Enhancement (4x upscaling)
        output, _ = self.model.enhance(img, outscale=4)

        # Light automatic denoising
        output = self._cv2.bilateralFilter(output, 5, 50, 50)

        # Slight sharpening
        kernel = self._np.array(
            [[-0.1, -0.1, -0.1], [-0.1, 1.8, -0.1], [-0.1, -0.1, -0.1]]
        )
        output = self._cv2.filter2D(output, -1, kernel)

        # Convert to bytes
        _, buffer = self._cv2.imencode(".png", output)
        output_bytesio = BytesIO(buffer)

        new_h, new_w = output.shape[:2]
        return output_bytesio, orig_w, orig_h, new_w, new_h

    def enhance_and_resize(
        self,
        image_data: bytes,
        target_size: Optional[int] = None,
        scale_factor: Optional[float] = None,
        dimensions: Optional[Tuple[int, int]] = None,
    ) -> Tuple[BytesIO, int, int, int, int]:
        """
        Enhance image then resize to target dimensions using high-quality Lanczos resampling.

        Args:
            image_data: Raw image bytes
            target_size: Target size in pixels (square or max dimension)
            scale_factor: Scale factor (e.g., 0.25 for 4x downscale)
            dimensions: Exact dimensions as (width, height)

        Returns:
            Tuple of (processed_image_bytesio, orig_w, orig_h, final_w, final_h)
        """
        # First enhance the image
        enhanced_bytesio, orig_w, orig_h, _, _ = self.enhance_image(image_data)

        # Reset buffer position for reading
        enhanced_bytesio.seek(0)

        # Convert enhanced bytes to OpenCV image
        nparr = self._np.frombuffer(enhanced_bytesio.getvalue(), self._np.uint8)
        enhanced_img = self._cv2.imdecode(nparr, self._cv2.IMREAD_UNCHANGED)

        if enhanced_img is None:
            raise ValueError("Could not decode enhanced image data")

        # Use HighQualityResizer logic (from PyEnhImg resizer.py)
        orig_h, orig_w = enhanced_img.shape[:2]

        # Determine target dimensions
        if scale_factor is not None:
            new_w = int(orig_w * scale_factor)
            new_h = int(orig_h * scale_factor)
        elif target_size is not None:
            if isinstance(target_size, (int, float)):
                new_w = new_h = int(target_size)
            else:
                new_w, new_h = target_size
        elif dimensions is not None:
            new_w, new_h = dimensions
        else:
            raise ValueError(
                "Must provide either target_size, scale_factor, or dimensions"
            )

        # Use Lanczos for highest quality downsampling (via PIL)
        img_pil = Image.fromarray(
            self._cv2.cvtColor(enhanced_img, self._cv2.COLOR_BGR2RGB)
        )
        resized_pil = img_pil.resize((new_w, new_h), Image.Resampling.LANCZOS)
        resized = self._cv2.cvtColor(
            self._np.array(resized_pil), self._cv2.COLOR_RGB2BGR
        )

        # Optional: Apply slight sharpening after downscale
        kernel = self._np.array(
            [[-0.05, -0.05, -0.05], [-0.05, 1.4, -0.05], [-0.05, -0.05, -0.05]]
        )
        resized = self._cv2.filter2D(resized, -1, kernel)

        # Save to bytes
        _, buffer = self._cv2.imencode(".png", resized)
        output_bytesio = BytesIO(buffer)

        return output_bytesio, orig_w, orig_h, new_w, new_h
