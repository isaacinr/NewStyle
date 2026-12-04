"""Formulários do app de serviços."""

from django import forms

from .models import Servico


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
