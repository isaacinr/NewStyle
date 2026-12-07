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


class EditarPerfilClienteForm(forms.Form):
    """Formulário para o próprio cliente autenticado editar seus dados pessoais."""

    nome = forms.CharField(
        label='Nome completo',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Seu nome completo',
        }),
    )
    email = forms.EmailField(
        label='E-mail',
        max_length=254,
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'seu@email.com',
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
    data_nascimento = forms.DateField(
        label='Data de nascimento (opcional)',
        required=False,
        input_formats=['%Y-%m-%d'],
        widget=forms.DateInput(
            format='%Y-%m-%d',
            attrs={
                'class': 'form-control',
                'type': 'date',
            },
        ),
    )
    formato_rosto = forms.ChoiceField(
        label='Formato de rosto (Visagismo)',
        required=False,
        choices=[('', 'Ainda não definido')] + list(Cliente.FORMATO_ROSTO_CHOICES),
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
    )
    curvatura_cabelo = forms.ChoiceField(
        label='Curvatura do cabelo (1 a 4C)',
        required=False,
        choices=[('', 'Ainda não definida')] + list(Cliente.CURVATURA_CHOICES),
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
    )
    foto = forms.ImageField(
        label='Foto de perfil (opcional)',
        required=False,
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control-file',
            'accept': 'image/*',
        }),
    )

    def __init__(self, *args, usuario=None, **kwargs):
        self.usuario = usuario
        if usuario is not None:
            cliente = Cliente.objects.filter(usuario=usuario).first()
            initial = kwargs.setdefault('initial', {})
            initial.setdefault('nome', usuario.nome)
            initial.setdefault('email', usuario.email)
            initial.setdefault('telefone', usuario.telefone or '')
            if cliente is not None:
                initial.setdefault('data_nascimento', cliente.data_nascimento)
                initial.setdefault('formato_rosto', cliente.formato_rosto or '')
                initial.setdefault('curvatura_cabelo', cliente.curvatura_cabelo or '')
                initial.setdefault('foto', cliente.foto or None)
        super().__init__(*args, **kwargs)

    def clean_nome(self):
        """Remove espaços extras e garante que o nome não esteja em branco."""
        nome = self.cleaned_data.get('nome', '').strip()
        if not nome:
            raise forms.ValidationError('Informe seu nome completo.')
        return nome

    def clean_email(self):
        """Normaliza o e-mail e valida unicidade excluindo o próprio usuário."""
        email = self.cleaned_data.get('email', '').strip().lower()
        qs = Usuario.objects.filter(email__iexact=email)
        if self.usuario is not None and self.usuario.pk is not None:
            qs = qs.exclude(pk=self.usuario.pk)
        if qs.exists():
            raise forms.ValidationError(
                'Já existe outra conta cadastrada com este e-mail.'
            )
        return email

    def clean_telefone(self):
        """Normaliza o telefone opcional."""
        telefone = self.cleaned_data.get('telefone', '').strip()
        return telefone or None

    def clean_formato_rosto(self):
        """Converte string vazia em None."""
        formato = self.cleaned_data.get('formato_rosto', '').strip()
        return formato or None

    def clean_curvatura_cabelo(self):
        """Converte string vazia em None."""
        curvatura = self.cleaned_data.get('curvatura_cabelo', '').strip()
        return curvatura or None

    def save(self):
        """Atualiza Usuario e Cliente (criando o Cliente se necessário) atomicamente."""
        with transaction.atomic():
            self.usuario.nome = self.cleaned_data['nome']
            self.usuario.email = self.cleaned_data['email']
            self.usuario.telefone = self.cleaned_data.get('telefone')
            self.usuario.save(update_fields=['nome', 'email', 'telefone'])

            cliente, _ = Cliente.objects.get_or_create(
                usuario=self.usuario,
                defaults={'saldo_xp': 0, 'nivel': 'bronze'},
            )
            cliente.data_nascimento = self.cleaned_data.get('data_nascimento')
            cliente.formato_rosto = self.cleaned_data.get('formato_rosto')
            cliente.curvatura_cabelo = self.cleaned_data.get('curvatura_cabelo')

            foto = self.cleaned_data.get('foto')
            if foto is False:
                cliente.foto = None
            elif foto is not None:
                cliente.foto = foto

            cliente.save()

        return self.usuario


class AdminUsuarioClienteForm(forms.Form):
    """Formulário administrativo para criar e editar usuários e perfis de clientes."""

    nome = forms.CharField(
        label='Nome completo',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nome completo do usuário',
        }),
    )
    email = forms.EmailField(
        label='E-mail',
        max_length=254,
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'usuario@email.com',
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
    perfil = forms.ChoiceField(
        label='Perfil de acesso',
        required=True,
        choices=Usuario.PERFIL_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
    )
    is_active = forms.BooleanField(
        label='Conta ativa',
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        }),
    )
    password = forms.CharField(
        label='Senha',
        required=True,
        widget=forms.PasswordInput(
            render_value=False,
            attrs={
                'class': 'form-control',
                'placeholder': 'Defina uma senha',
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
    data_nascimento = forms.DateField(
        label='Data de nascimento (opcional)',
        required=False,
        input_formats=['%Y-%m-%d'],
        widget=forms.DateInput(
            format='%Y-%m-%d',
            attrs={
                'class': 'form-control',
                'type': 'date',
            },
        ),
    )
    saldo_xp = forms.IntegerField(
        label='Saldo de XP',
        required=False,
        initial=0,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '0',
            'placeholder': '0',
        }),
    )
    nivel = forms.ChoiceField(
        label='Nível de fidelidade',
        required=False,
        choices=Cliente.NIVEL_CHOICES,
        initial='bronze',
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
    )
    formato_rosto = forms.ChoiceField(
        label='Formato de rosto (Visagismo)',
        required=False,
        choices=[('', 'Não informado')] + list(Cliente.FORMATO_ROSTO_CHOICES),
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
    )
    curvatura_cabelo = forms.ChoiceField(
        label='Curvatura do cabelo (1 a 4C)',
        required=False,
        choices=[('', 'Não informada')] + list(Cliente.CURVATURA_CHOICES),
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
    )
    foto = forms.ImageField(
        label='Foto de perfil (opcional)',
        required=False,
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control-file',
            'accept': 'image/*',
        }),
    )

    def __init__(self, *args, instance=None, **kwargs):
        self.instance = instance
        if instance is not None:
            cliente = Cliente.objects.filter(usuario=instance).first()
            initial = kwargs.setdefault('initial', {})
            initial.setdefault('nome', instance.nome)
            initial.setdefault('email', instance.email)
            initial.setdefault('telefone', instance.telefone or '')
            initial.setdefault('perfil', instance.perfil)
            initial.setdefault('is_active', instance.is_active)
            if cliente is not None:
                initial.setdefault('data_nascimento', cliente.data_nascimento)
                initial.setdefault('saldo_xp', cliente.saldo_xp)
                initial.setdefault('nivel', cliente.nivel)
                initial.setdefault('formato_rosto', cliente.formato_rosto or '')
                initial.setdefault('curvatura_cabelo', cliente.curvatura_cabelo or '')
                initial.setdefault('foto', cliente.foto or None)

        super().__init__(*args, **kwargs)

        if self.instance is not None:
            self.fields['password'].required = False
            self.fields['password_confirm'].required = False
            self.fields['password'].widget.attrs['placeholder'] = 'Deixe em branco para manter a senha atual'
            self.fields['password_confirm'].widget.attrs['placeholder'] = 'Repita apenas se alterar a senha'

    def clean_nome(self):
        """Remove espaços extras e garante que o nome não esteja em branco."""
        nome = self.cleaned_data.get('nome', '').strip()
        if not nome:
            raise forms.ValidationError('Informe o nome completo.')
        return nome

    def clean_email(self):
        """Normaliza o e-mail e valida unicidade sem diferenciar maiúsculas."""
        email = self.cleaned_data.get('email', '').strip().lower()
        qs = Usuario.objects.filter(email__iexact=email)
        if self.instance is not None and self.instance.pk is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(
                'Já existe uma conta cadastrada com este e-mail.'
            )
        return email

    def clean_telefone(self):
        """Normaliza o telefone opcional."""
        telefone = self.cleaned_data.get('telefone', '').strip()
        return telefone or None

    def clean_saldo_xp(self):
        """Garante que o saldo de XP seja maior ou igual a zero."""
        saldo_xp = self.cleaned_data.get('saldo_xp')
        if saldo_xp is None:
            return 0
        if saldo_xp < 0:
            raise forms.ValidationError('O saldo de XP não pode ser negativo.')
        return saldo_xp

    def clean_formato_rosto(self):
        """Converte string vazia em None."""
        formato = self.cleaned_data.get('formato_rosto', '').strip()
        return formato or None

    def clean_curvatura_cabelo(self):
        """Converte string vazia em None."""
        curvatura = self.cleaned_data.get('curvatura_cabelo', '').strip()
        return curvatura or None

    def clean_password(self):
        """Valida a senha com os validadores do Django quando informada."""
        password = self.cleaned_data.get('password')
        if password:
            email = self.cleaned_data.get('email', '')
            nome = self.cleaned_data.get('nome', '')
            usuario_temp = self.instance or Usuario(username=email, email=email, nome=nome)
            validate_password(password, user=usuario_temp)
        return password

    def clean(self):
        """Valida obrigatoriedade na criação e correspondência entre senhas."""
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')

        if self.instance is None and not password:
            self.add_error('password', 'Informe uma senha para o novo usuário.')

        if (password or password_confirm) and password != password_confirm:
            self.add_error(
                'password_confirm',
                'As senhas informadas não coincidem.',
            )
        return cleaned_data

    def save(self):
        """Cria ou atualiza Usuario e Cliente vinculado de forma atômica."""
        nome = self.cleaned_data['nome']
        email = self.cleaned_data['email']
        telefone = self.cleaned_data.get('telefone')
        perfil = self.cleaned_data['perfil']
        is_active = bool(self.cleaned_data.get('is_active'))
        password = self.cleaned_data.get('password')

        with transaction.atomic():
            if self.instance is None:
                usuario = Usuario(
                    username=gerar_username_unico(email),
                    email=email,
                    nome=nome,
                    telefone=telefone,
                    perfil=perfil,
                    is_active=is_active,
                    is_staff=(perfil == 'admin'),
                    is_superuser=False,
                )
            else:
                usuario = self.instance
                usuario.nome = nome
                usuario.email = email
                usuario.telefone = telefone
                usuario.perfil = perfil
                usuario.is_active = is_active
                usuario.is_staff = (perfil == 'admin')

            if password:
                usuario.set_password(password)

            usuario.save()

            cliente_existente = Cliente.objects.filter(usuario=usuario).first()
            if perfil == 'cliente' or cliente_existente is not None:
                cliente = cliente_existente or Cliente(usuario=usuario)
                cliente.data_nascimento = self.cleaned_data.get('data_nascimento')
                cliente.saldo_xp = self.cleaned_data.get('saldo_xp', 0)
                cliente.nivel = self.cleaned_data.get('nivel') or 'bronze'
                cliente.formato_rosto = self.cleaned_data.get('formato_rosto')
                cliente.curvatura_cabelo = self.cleaned_data.get('curvatura_cabelo')

                foto = self.cleaned_data.get('foto')
                if foto is False:
                    cliente.foto = None
                elif foto is not None:
                    cliente.foto = foto

                cliente.save()

        return usuario
