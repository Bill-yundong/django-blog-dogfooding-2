from django import forms
from .models import Category, Article, Tag, UserProfile
from django.template.defaultfilters import slugify


class UserProfileForm(forms.ModelForm):
    bio = forms.CharField(
        label="个人简介",
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': '介绍一下自己...'}),
        required=True,
        error_messages={
            'required': '个人简介不能为空，请填写您的个人介绍。',
        }
    )
    location = forms.CharField(
        label="所在地",
        widget=forms.TextInput(attrs={'placeholder': '例如：北京'}),
        required=True,
        error_messages={
            'required': '所在地不能为空，请填写您的所在地。',
        }
    )

    class Meta:
        model = UserProfile
        fields = ['avatar', 'bio', 'location', 'website', 'birth_date']

    def clean_bio(self):
        bio = self.cleaned_data.get('bio', '').strip()
        if not bio:
            raise forms.ValidationError('个人简介不能为空，请填写您的个人介绍。')
        return bio

    def clean_location(self):
        location = self.cleaned_data.get('location', '').strip()
        if not location:
            raise forms.ValidationError('所在地不能为空，请填写您的所在地。')
        return location


class ArticleForm(forms.ModelForm):
    tags = forms.CharField(label="Tags", max_length=300, required=False)

    class Meta:
        model = Article
        exclude = ('created_by', 'tags', 'created_on', 'updated_on')

    def __init__(self, *args, **kwargs):
        self.user_role = kwargs.pop('user_role', None)
        self.type = kwargs.pop('type', None)
        super(ArticleForm, self).__init__(*args, **kwargs)
        self.fields['content'].required = False

    def clean_status(self):
        if self.user_role == "Author":
            raise forms.ValidationError(
                "Admin and Publisher can change status only.")
        return self.cleaned_data.get("status")


class CategoryForm(forms.ModelForm):

    class Meta:
        model = Category
        exclude = ('slug', 'created_by')

    def clean_name(self):
        if not self.instance.id:
            if Category.objects.filter(
                    slug=slugify(self.cleaned_data['name'])).exists():
                raise forms.ValidationError(
                    'Category with this Name already exists.')
        else:
            if Category.objects.filter(
                    name__icontains=self.cleaned_data['name']).exclude(
                    id=self.instance.id):
                raise forms.ValidationError(
                    'Category with this Name already exists.')

        return self.cleaned_data['name']

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super(CategoryForm, self).__init__(*args, **kwargs)

        for field in iter(self.fields):
            if max(enumerate(iter(self.fields)))[0] != field:
                self.fields[field].widget.attrs.update({
                    'class': 'form-control',
                    "placeholder": "Please enter your Category " + field.capitalize()
                })
