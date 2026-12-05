"""Formulários do app de serviços."""

from django import forms
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import transaction

from usuarios.models import Usuario
from .models import Barbeiro, Especialidade, Servico


class ServicoForm(forms.ModelForm):
    """Formulário para criação e edição de serviços do catálogo."""

    class Meta:
        model = Servico
        fields = [
            'nome',
            'descricao',
            'preco',
            'duracao_min',
            'xp_gerado',
            'prompt_ia',
            'imagem_exemplo',
            'ativo',
        ]
        labels = {
            'nome': 'Nome do serviço',
            'descricao': 'Descrição',
            'preco': 'Preço (R$)',
            'duracao_min': 'Duração (minutos)',
            'xp_gerado': 'XP gerado',
            'prompt_ia': 'Prompt para Visagismo / IA (opcional)',
            'imagem_exemplo': 'Imagem de exemplo (opcional)',
            'ativo': 'Serviço ativo no catálogo público',
        }
        help_texts = {
            'duracao_min': 'Informe o tempo estimado do atendimento em minutos.',
            'xp_gerado': 'Quantidade de XP acumulada pelo cliente ao concluir o serviço.',
            'prompt_ia': 'Texto auxiliar utilizado pelo recurso de Visagismo & IA.',
        }
        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex.: Corte Degradê Navalhado',
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Descreva os detalhes do serviço oferecido...',
            }),
            'preco': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01',
                'placeholder': '0.00',
            }),
            'duracao_min': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Ex.: 45',
            }),
            'xp_gerado': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': 'Ex.: 10',
            }),
            'prompt_ia': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Prompt opcional para o provador virtual com IA...',
            }),
            'imagem_exemplo': forms.ClearableFileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*',
            }),
            'ativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def clean_preco(self):
        """Garante que o preço informado seja maior que zero."""
        preco = self.cleaned_data.get('preco')
        if preco is not None and preco <= 0:
            raise forms.ValidationError('O preço deve ser maior que zero.')
        return preco

    def clean_duracao_min(self):
        """Garante que a duração informada seja maior que zero minutos."""
        duracao_min = self.cleaned_data.get('duracao_min')
        if duracao_min is not None and duracao_min <= 0:
            raise forms.ValidationError('A duração deve ser maior que zero minutos.')
        return duracao_min

    def clean_xp_gerado(self):
        """Garante que o XP gerado seja maior ou igual a zero."""
        xp_gerado = self.cleaned_data.get('xp_gerado')
        if xp_gerado is not None and xp_gerado < 0:
            raise forms.ValidationError('O XP gerado não pode ser negativo.')
        return xp_gerado


class BarbeiroCreateForm(forms.Form):
    """Formulário para criação de um novo barbeiro e seu usuário vinculado."""

    nome = forms.CharField(
        label='Nome completo',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex.: Carlos Silva',
        }),
    )
    username = forms.CharField(
        label='Nome de usuário (login)',
        max_length=150,
        required=True,
        validators=[UnicodeUsernameValidator()],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex.: carlos.barber',
        }),
    )
    email = forms.EmailField(
        label='E-mail',
        max_length=254,
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'barbeiro@newstyle.com',
        }),
    )
    telefone = forms.CharField(
        label='Telefone (opcional)',
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '(00) 00000-0000',
        }),
    )
    password = forms.CharField(
        label='Senha',
        required=True,
        widget=forms.PasswordInput(
            render_value=False,
            attrs={
                'class': 'form-control',
                'placeholder': 'Crie uma senha segura',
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
                'placeholder': 'Repita a senha',
                'autocomplete': 'new-password',
            },
        ),
    )
    bio = forms.CharField(
        label='Biografia (opcional)',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Experiência, estilo de corte e diferenciais do profissional...',
        }),
    )
    foto = forms.ImageField(
        label='Foto do barbeiro (opcional)',
        required=False,
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control-file',
            'accept': 'image/*',
        }),
    )
    especialidades = forms.ModelMultipleChoiceField(
        label='Especialidades',
        queryset=Especialidade.objects.all().order_by('nome'),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    ativo = forms.BooleanField(
        label='Barbeiro ativo (visível no site e com acesso liberado)',
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        }),
    )

    def clean_nome(self):
        """Garante que o nome não seja composto apenas por espaços."""
        nome = self.cleaned_data.get('nome', '').strip()
        if not nome:
            raise forms.ValidationError('Informe o nome completo do barbeiro.')
        return nome

    def clean_username(self):
        """Valida unicidade do username sem diferenciar maiúsculas."""
        username = self.cleaned_data.get('username', '').strip()
        if Usuario.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('Este nome de usuário já está em uso.')
        return username

    def clean_email(self):
        """Normaliza o e-mail e valida unicidade sem diferenciar maiúsculas."""
        email = self.cleaned_data.get('email', '').strip().lower()
        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Já existe um usuário cadastrado com este e-mail.')
        return email

    def clean_telefone(self):
        """Normaliza o campo opcional de telefone."""
        telefone = self.cleaned_data.get('telefone', '').strip()
        return telefone or None

    def clean_password(self):
        """Valida a força da senha utilizando os validadores do Django."""
        password = self.cleaned_data.get('password')
        if password:
            usuario_temp = Usuario(
                username=self.cleaned_data.get('username', ''),
                email=self.cleaned_data.get('email', ''),
                nome=self.cleaned_data.get('nome', ''),
            )
            validate_password(password, user=usuario_temp)
        return password

    def clean(self):
        """Valida se a senha e a confirmação são idênticas."""
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            self.add_error('password_confirm', 'As senhas informadas não coincidem.')
        return cleaned_data

    def save(self):
        """Cria Usuario (perfil='barbeiro'), Barbeiro e especialidades em transação atômica."""
        ativo = bool(self.cleaned_data.get('ativo'))
        with transaction.atomic():
            usuario = Usuario(
                username=self.cleaned_data['username'],
                email=self.cleaned_data['email'],
                nome=self.cleaned_data['nome'],
                telefone=self.cleaned_data.get('telefone'),
                perfil='barbeiro',
                is_staff=False,
                is_superuser=False,
                is_active=ativo,
            )
            usuario.set_password(self.cleaned_data['password'])
            usuario.save()

            barbeiro = Barbeiro.objects.create(
                usuario=usuario,
                bio=self.cleaned_data.get('bio', '').strip() or None,
                foto=self.cleaned_data.get('foto'),
                ativo=ativo,
            )
            barbeiro.especialidades.set(self.cleaned_data.get('especialidades', []))

        return barbeiro


class BarbeiroEditForm(forms.ModelForm):
    """Formulário para edição de um barbeiro existente e dos dados básicos do usuário."""

    nome = forms.CharField(
        label='Nome completo',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex.: Carlos Silva',
        }),
    )
    email = forms.EmailField(
        label='E-mail',
        max_length=254,
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'barbeiro@newstyle.com',
        }),
    )
    telefone = forms.CharField(
        label='Telefone (opcional)',
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '(00) 00000-0000',
        }),
    )
    especialidades = forms.ModelMultipleChoiceField(
        label='Especialidades',
        queryset=Especialidade.objects.all().order_by('nome'),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Barbeiro
        fields = ['bio', 'foto', 'especialidades', 'ativo']
        labels = {
            'bio': 'Biografia (opcional)',
            'foto': 'Foto do barbeiro (opcional)',
            'ativo': 'Barbeiro ativo (visível no site e com acesso liberado)',
        }
        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Experiência, estilo de corte e diferenciais do profissional...',
            }),
            'foto': forms.ClearableFileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*',
            }),
            'ativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def __init__(self, *args, **kwargs):
        """Inicializa os campos do usuário vinculado ao barbeiro."""
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['nome'].initial = self.instance.usuario.nome
            self.fields['email'].initial = self.instance.usuario.email
            self.fields['telefone'].initial = self.instance.usuario.telefone or ''
            self.fields['especialidades'].initial = self.instance.especialidades.all()

    def clean_nome(self):
        """Garante que o nome não esteja em branco."""
        nome = self.cleaned_data.get('nome', '').strip()
        if not nome:
            raise forms.ValidationError('Informe o nome completo do barbeiro.')
        return nome

    def clean_email(self):
        """Normaliza o e-mail e garante unicidade ignorando o próprio usuário."""
        email = self.cleaned_data.get('email', '').strip().lower()
        qs = Usuario.objects.filter(email__iexact=email)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.usuario_id)
        if qs.exists():
            raise forms.ValidationError('Já existe outro usuário cadastrado com este e-mail.')
        return email

    def clean_telefone(self):
        """Normaliza o campo opcional de telefone."""
        telefone = self.cleaned_data.get('telefone', '').strip()
        return telefone or None

    def save(self, commit=True):
        """Salva Barbeiro, especialidades e sincroniza Usuario.is_active em transação atômica."""
        with transaction.atomic():
            barbeiro = super().save(commit=False)
            barbeiro.bio = (barbeiro.bio or '').strip() or None

            usuario = barbeiro.usuario
            usuario.nome = self.cleaned_data['nome']
            usuario.email = self.cleaned_data['email']
            usuario.telefone = self.cleaned_data.get('telefone')
            usuario.is_active = barbeiro.ativo

            if commit:
                usuario.save(update_fields=['nome', 'email', 'telefone', 'is_active'])
                barbeiro.save()
                barbeiro.especialidades.set(self.cleaned_data.get('especialidades', []))

        return barbeiro
