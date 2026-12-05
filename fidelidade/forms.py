from django import forms

from .models import Recompensa


class RecompensaForm(forms.ModelForm):
    class Meta:
        model = Recompensa
        fields = ['nome', 'descricao', 'custo_xp', 'imagem', 'ativo']
        labels = {
            'nome': 'Nome da recompensa',
            'descricao': 'Descrição',
            'custo_xp': 'Custo em XP',
            'imagem': 'Imagem (opcional)',
            'ativo': 'Disponível no clube de fidelidade',
        }
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'custo_xp': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'step': '1',
            }),
            'imagem': forms.ClearableFileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*',
            }),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_custo_xp(self):
        custo_xp = self.cleaned_data['custo_xp']
        if custo_xp <= 0:
            raise forms.ValidationError('O custo deve ser maior que zero XP.')
        return custo_xp
