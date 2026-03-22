from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Order, Review, UserProfile


# ── Cart ─────────────────────────────────────────────────────────────────────
class CartAddForm(forms.Form):
    quantity = forms.TypedChoiceField(
        choices=[(i, str(i)) for i in range(1, 21)],
        coerce=int,
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'}),
    )
    override = forms.BooleanField(
        required=False,
        initial=False,
        widget=forms.HiddenInput,
    )


# ── Checkout / Order ──────────────────────────────────────────────────────────
class OrderCreateForm(forms.ModelForm):
    class Meta:
        model  = Order
        fields = [
            'first_name', 'last_name', 'email', 'phone',
            'address', 'city', 'state', 'postal_code', 'country', 'note',
        ]
        widgets = {
            'first_name':  forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'}),
            'last_name':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'}),
            'email':       forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'phone':       forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone'}),
            'address':     forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Street address'}),
            'city':        forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
            'state':       forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State / Province'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Postal code'}),
            'country':     forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Country'}),
            'note':        forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                                  'placeholder': 'Any special instructions…'}),
        }


# ── Review ────────────────────────────────────────────────────────────────────
class ReviewForm(forms.ModelForm):
    class Meta:
        model  = Review
        fields = ['rating', 'title', 'body']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-select'}),
            'title':  forms.TextInput(attrs={'class': 'form-control',
                                             'placeholder': 'Summarise your review'}),
            'body':   forms.Textarea(attrs={'class': 'form-control', 'rows': 4,
                                            'placeholder': 'Tell others about your experience…'}),
        }


# ── Auth: Register ────────────────────────────────────────────────────────────
class RegisterForm(UserCreationForm):
    email      = forms.EmailField(required=True,
                                  widget=forms.EmailInput(attrs={'class': 'form-control'}))
    first_name = forms.CharField(max_length=100,
                                 widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name  = forms.CharField(max_length=100,
                                 widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if not field.widget.attrs.get('class'):
                field.widget.attrs['class'] = 'form-control'


# ── Profile Edit ──────────────────────────────────────────────────────────────
class UserEditForm(forms.ModelForm):
    class Meta:
        model  = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name':  forms.TextInput(attrs={'class': 'form-control'}),
            'email':      forms.EmailInput(attrs={'class': 'form-control'}),
        }


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model  = UserProfile
        fields = ['phone', 'address', 'city', 'avatar']
        widgets = {
            'phone':   forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'city':    forms.TextInput(attrs={'class': 'form-control'}),
        }