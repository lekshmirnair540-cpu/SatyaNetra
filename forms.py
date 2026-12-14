from django import forms

class PostForm(forms.Form):
    text = forms.CharField(max_length=1000)
    image = forms.ImageField()

    def clean_image(self):
        image = self.cleaned_data["image"]
        if image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Image must be under 5 MB.")
        return image
