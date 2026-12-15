import io
from pathlib import Path
from unittest.mock import patch
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from .models import Prediction

class SiteTests(TestCase):
    def image(self):
        b = io.BytesIO()
        Image.new("RGB", (32, 32)).save(b, "PNG")
        return SimpleUploadedFile("a.png", b.getvalue(), "image/png")

    def test_pages(self):
        for url in ("/", "/detector/", "/history/", "/about/", "/contact/"):
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_missing_input(self):
        self.assertEqual(self.client.post("/predict/", {}).status_code, 400)

    @override_settings(MODEL_PATH=Path(__file__))
    def test_prediction_saved(self):
        fake = dict(label="REAL", confidence=.7, consistency=.5, text_weight=.5, image_weight=.5)
        with patch("detector.predictor.predict", return_value=fake):
            r = self.client.post("/predict/", {"text": "hi", "image": self.image()})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Prediction.objects.count(), 1)
