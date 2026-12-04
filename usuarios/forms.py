"""Formulários do app de usuários."""

from django import forms
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from .models import Cliente, Usuario


def gerar_username_unico(email):
    """Gera um username único a partir do e-mail informado.

    Utiliza o e-mail completo em minúsculas (respeitando o limite de 150
    caracteres do campo ``username``) e acrescenta sufixo numérico caso já
    exista algum usuário com o mesmo valor.
    """
    base = email.strip().lower()[:150]
    candidato = base
    contador = 2
    while Usuario.objects.filter(username__iexact=candidato).exists():
        sufixo = str(contador)
        candidato = f'{base[:150 - len(sufixo)]}{sufixo}'
        contador += 1
    return candidato


class CadastroClienteForm(forms.Form):
    """Formulário de cadastro de novos clientes da barbearia."""

    nome = forms.CharField(
        label='Nome completo',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Seu nome completo',
            'autocomplete': 'name',
        }),
    )
    email = forms.EmailField(
        label='E-mail',
        max_length=254,
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'seu@email.com',
            'autocomplete': 'email',
        }),
    )
    telefone = forms.CharField(
        label='Telefone (opcional)',
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '(00) 00000-0000',
            'autocomplete': 'tel',
        }),
    )
    password = forms.CharField(
        label='Senha',
        required=True,
        widget=forms.PasswordInput(
            render_value=False,
            attrs={
                'class': 'form-control',
                'placeholder': 'Crie uma senha',
                'autocomplete': 'new-password',
            },
        ),
    )
    password_confirm = forms.CharField(
        label='Confirmar senha',
        required=True,
        widget=forms.PasswordInput(
            render_value=False,
            attrs={
                'class': 'form-control',
                'placeholder': 'Repita sua senha',
                'autocomplete': 'new-password',
            },
        ),
    )

    def clean_nome(self):
        """Remove espaços extras e garante que o nome não esteja em branco."""
        nome = self.cleaned_data.get('nome', '').strip()
        if not nome:
            raise forms.ValidationError('Informe seu nome completo.')
        return nome

    def clean_email(self):
        """Normaliza o e-mail e valida unicidade sem diferenciar maiúsculas."""
        email = self.cleaned_data.get('email', '').strip().lower()
        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'Já existe uma conta cadastrada com este e-mail.'
            )
        return email

    def clean_telefone(self):
        """Normaliza o campo opcional de telefone."""
        telefone = self.cleaned_data.get('telefone', '').strip()
        return telefone or None

    def clean_password(self):
        """Valida a força da senha utilizando os validadores configurados no Django."""
        password = self.cleaned_data.get('password')
        if password:
            email = self.cleaned_data.get('email', '')
            nome = self.cleaned_data.get('nome', '')
            usuario_temp = Usuario(username=email, email=email, nome=nome)
            validate_password(password, user=usuario_temp)
        return password

    def clean(self):
        """Valida se a senha e a confirmação de senha são iguais."""
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')

        if password and password_confirm and password != password_confirm:
            self.add_error(
                'password_confirm',
                'As senhas informadas não coincidem.',
            )
        return cleaned_data

    def save(self):
        """Cria o Usuario (perfil='cliente') e o Cliente vinculado de forma atômica."""
        nome = self.cleaned_data['nome']
        email = self.cleaned_data['email']
        telefone = self.cleaned_data.get('telefone')
        password = self.cleaned_data['password']

        with transaction.atomic():
            usuario = Usuario(
                username=gerar_username_unico(email),
                email=email,
                nome=nome,
                telefone=telefone,
                perfil='cliente',
                is_staff=False,
                is_superuser=False,
                is_active=True,
            )
            usuario.set_password(password)
            usuario.save()

            Cliente.objects.create(
                usuario=usuario,
                saldo_xp=0,
                nivel='bronze',
            )

        return usuario
