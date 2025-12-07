from django import forms
from .models import UserProfile, Review

# === Refund form (para request_refund.html si lo usás) ===
class RefundForm(forms.Form):
    ref_code = forms.CharField(label="Código de referencia")
    message = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        label="Mensaje"
    )
    email = forms.EmailField(label="Correo electrónico")


# === User Profile Form ===
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['avatar', 'bio']
        widgets = {
            'bio': forms.Textarea(attrs={
                'rows': 4,
                'maxlength': 500,
                'placeholder': 'Cuéntanos sobre ti...'
            }),
        }
        labels = {
            'avatar': 'Foto de perfil',
            'bio': 'Biografía',
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control',
                'placeholder': 'Escribe tu reseña aquí...'
            }),
            'rating': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
class CouponForm(forms.Form):
    code = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Código de cupón',
        'aria-label': 'Recipient\'s username',
        'aria-describedby': 'basic-addon2'
    }))
