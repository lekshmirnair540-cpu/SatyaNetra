import logging
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST
from .forms import PostForm
from .models import Prediction

def home(request):
    return render(request, "index.html")

@require_POST
def predict(request):
    form = PostForm(request.POST, request.FILES)
    if not form.is_valid():
        return JsonResponse({"error": "Enter the post text and choose a valid image under 5 MB."}, status=400)
    if not settings.MODEL_PATH.exists():
        return JsonResponse({"error": "Model missing: copy adaptive.pt into the model folder."}, status=503)
    try:
        from . import predictor
        result = predictor.predict(form.cleaned_data["text"], form.cleaned_data["image"])
    except Exception:
        logging.exception("Prediction failed")
        return JsonResponse({"error": "Prediction failed. Check the terminal for details."}, status=500)
    Prediction.objects.create(text=form.cleaned_data["text"], **result)
    return JsonResponse(result)

def history(request):
    return render(request, "history.html", {"items": Prediction.objects.all()[:50]})

def about(request):
    rows = [("Text only", 79.03, 78.93), ("Image only", 74.63, 74.10), ("Basic fusion", 81.04, 80.33),
            ("Fusion + consistency", 81.04, 80.17), ("Adaptive fusion (proposed)", 81.78, 81.27)]
    return render(request, "about.html", {"rows": rows})
