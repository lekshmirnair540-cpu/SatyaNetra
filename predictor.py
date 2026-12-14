"""Same architecture as AdaptiveModel in the Colab notebook."""
from functools import lru_cache
import torch
import torch.nn as nn
import torch.nn.functional as F
from django.conf import settings
from PIL import Image
from torchvision import transforms
from torchvision.models import resnet50
from transformers import BertModel, BertTokenizerFast

NAME = "huawei-noah/TinyBERT_General_4L_312D"
transform = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])

def projection(size):
    return nn.Sequential(nn.Linear(size, 256), nn.ReLU(), nn.Dropout(0.3))

def reliability():
    return nn.Sequential(nn.Linear(257, 64), nn.ReLU(), nn.Linear(64, 1), nn.Sigmoid())

class AdaptiveModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.text_model = BertModel.from_pretrained(NAME)
        self.image_model = resnet50()
        self.image_model.fc = nn.Identity()
        self.text_proj = projection(self.text_model.config.hidden_size)
        self.image_proj = projection(2048)
        self.classifier = nn.Linear(257, 2)
        self.text_head = nn.Linear(256, 2)
        self.image_head = nn.Linear(256, 2)
        self.text_rel, self.image_rel = reliability(), reliability()

    def forward(self, ids, mask, image):
        t = self.text_proj(self.text_model(input_ids=ids, attention_mask=mask).last_hidden_state[:, 0])
        v = self.image_proj(self.image_model(image))
        s = F.cosine_similarity(t, v)[:, None]
        r = torch.cat([self.text_rel(torch.cat([t, s], 1)), self.image_rel(torch.cat([v, s], 1))], 1)
        w = r / r.sum(1, keepdim=True).clamp_min(1e-6)
        return self.classifier(torch.cat([w[:, :1] * t + w[:, 1:] * v, s], 1)), s, w

@lru_cache(maxsize=1)
def load():
    model = AdaptiveModel()
    model.load_state_dict(torch.load(settings.MODEL_PATH, map_location="cpu"))
    return model.eval(), BertTokenizerFast.from_pretrained(NAME)

def predict(text, image_file):
    model, tokenizer = load()
    tok = tokenizer(text, padding="max_length", truncation=True, max_length=64, return_tensors="pt")
    image_file.seek(0)
    image = transform(Image.open(image_file).convert("RGB"))[None]
    with torch.no_grad():
        logits, s, w = model(tok["input_ids"], tok["attention_mask"], image)
    probs = logits.softmax(1)[0]
    label = int(probs.argmax())
    return {"label": "REAL" if label else "FAKE", "confidence": float(probs[label]),
            "consistency": float(s[0, 0]), "text_weight": float(w[0, 0]), "image_weight": float(w[0, 1])}
