from django import forms

from accounts.forms import BootstrapFormMixin

from .models import Post


class PostForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Post
        fields = ("title", "category", "excerpt", "content", "cover_image", "status")
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Give your story a great title", "maxlength": 200}),
            "excerpt": forms.Textarea(attrs={"rows": 2, "maxlength": 300, "placeholder": "Optional short summary (auto-generated if left empty)"}),
            "content": forms.Textarea(attrs={"rows": 16, "placeholder": "Write your article here…", "data-counter": "#word-count"}),
            "cover_image": forms.FileInput(attrs={"accept": "image/*", "data-preview": "#cover-preview"}),
            "status": forms.HiddenInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].empty_label = "Select a category"
        self.fields["category"].required = False

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if len(title) < 5:
            raise forms.ValidationError("Title must be at least 5 characters long.")
        return title

    def clean_content(self):
        content = self.cleaned_data["content"].strip()
        if len(content) < 20:
            raise forms.ValidationError("Article content must be at least 20 characters long.")
        return content
