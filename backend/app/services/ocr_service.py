from __future__ import annotations

from pathlib import Path

from PIL import Image

try:
    import pytesseract
except Exception:  # pragma: no cover - safe fallback if OCR is not installed correctly
    pytesseract = None


class OCRService:
    def extract_text(self, image_path: str | None) -> str | None:
        if not image_path or pytesseract is None:
            return None
        path = Path(image_path)
        if not path.exists():
            return None
        image = Image.open(path)
        return pytesseract.image_to_string(image, lang="eng+hin").strip()
