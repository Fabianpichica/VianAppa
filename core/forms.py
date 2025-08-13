from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import ParqueaderoPrivado, Opinion

class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(label='Contraseña', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Repetir contraseña', widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email']

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('Las contraseñas no coinciden')
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user

class LoginForm(AuthenticationForm):
    username = forms.CharField(label='Usuario o correo')
    password = forms.CharField(label='Contraseña', widget=forms.PasswordInput)

class ParqueaderoPrivadoForm(forms.ModelForm):
    password = forms.CharField(label='Contraseña', widget=forms.PasswordInput)
    class Meta:
        model = ParqueaderoPrivado
        fields = ['nombre_parqueadero', 'nit', 'direccion', 'ciudad', 'telefono', 'latitud', 'longitud', 'password', 'imagen']
    def clean_nit(self):
        nit = self.cleaned_data['nit']
        if User.objects.filter(username=nit).exists():
            raise forms.ValidationError('Ya existe un usuario con este NIT.')
        return nit

class ReservaForm(forms.Form):
    parqueadero_id = forms.IntegerField(widget=forms.HiddenInput())
    nombre_usuario = forms.CharField(label='Tu nombre', max_length=100)
    placa = forms.CharField(label='Placa del vehículo', max_length=20)
    TIPO_VEHICULO_CHOICES = [
        ('carro', 'Carro'),
        ('moto', 'Moto'),
        ('bicicleta', 'Bicicleta'),
    ]
    tipo_vehiculo = forms.ChoiceField(label='Tipo de vehículo', choices=TIPO_VEHICULO_CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))
    horas = forms.TimeField(label='Hora de reserva', widget=forms.TimeInput(format='%H:%M', attrs={'type': 'time', 'class': 'form-control'}))

class OpinionForm(forms.ModelForm):
    class Meta:
        model = Opinion
        fields = ['calificacion', 'comentario']
        widgets = {
            'calificacion': forms.Select(choices=[(i, f'{i} ★') for i in range(1, 6)], attrs={'class': 'form-select'}),
            'comentario': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Escribe tu opinión...'}),
        }
