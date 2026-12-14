
# SatyaNetra: Multimodal Misinformation Detection

Classifies a social media post as REAL or FAKE using its text and image.

**Method:** TinyBERT + ResNet50 with text-image consistency and reliability-aware adaptive fusion.
**Dataset:** Fakeddit (a sample was used).

| Model | Accuracy | Macro F1 |
|---|---|---|
| Text only | 79.03 | 78.93 |
| Image only | 74.63 | 74.10 |
| Basic fusion | 81.04 | 80.33 |
| Fusion + consistency | 81.04 | 80.17 |
| Adaptive fusion (proposed) | 81.78 | 81.27 |

![Comparison](comparison.png)

## How to run
Open `SatyaNetra.ipynb` in Google Colab with a T4 GPU and run the cells in order.

**Developed by:** Lekshmi R Nair (24UBC245)
## Web Application (Django)
1. Put the trained `adaptive.pt` file in a folder named `model`.
2. Run:

       pip install -r requirements.txt
       python manage.py migrate
       python manage.py runserver

3. Open http://127.0.0.1:8000

The trained model is not included in this repository because of its size.
