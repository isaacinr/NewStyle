from datetime import timedelta

from django import forms
from django.db import models
from django.utils import timezone

from servicos.models import Barbeiro, Servico

from .models import Agendamento


class AgendamentoForm(forms.Form):
    barbeiro = forms.ModelChoiceField(
        queryset=Barbeiro.objects.filter(ativo=True).select_related('usuario'),
        label='Barbeiro disponível',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    servicos = forms.ModelMultipleChoiceField(
        queryset=Servico.objects.filter(ativo=True).order_by('nome'),
        label='Serviços',
        widget=forms.CheckboxSelectMultiple,
        error_messages={'required': 'Selecione pelo menos um serviço.'},
    )
    data_hora_inicio = forms.DateTimeField(
        label='Data e horário',
        input_formats=['%Y-%m-%dT%H:%M'],
        widget=forms.DateTimeInput(
            attrs={'class': 'form-control', 'type': 'datetime-local'},
            format='%Y-%m-%dT%H:%M',
        ),
    )
    observacao = forms.CharField(
        label='Observações (opcional)',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Conte algo que o barbeiro deve saber.',
        }),
    )

    def __init__(self, *args, instance=None, **kwargs):
        self.instance = instance
        super().__init__(*args, **kwargs)

        if instance is not None:
            self.fields['barbeiro'].queryset = Barbeiro.objects.filter(
                models.Q(ativo=True) | models.Q(pk=instance.barbeiro_id)
            ).select_related('usuario')
            self.fields['servicos'].queryset = Servico.objects.filter(
                models.Q(ativo=True) | models.Q(pk__in=instance.servicos.values('pk'))
            ).order_by('nome')
            self.initial.setdefault('barbeiro', instance.barbeiro_id)
            self.initial.setdefault('servicos', instance.servicos.all())
            self.initial.setdefault('data_hora_inicio', instance.data_hora_inicio)
            self.initial.setdefault('observacao', instance.observacao)

    def clean_data_hora_inicio(self):
        data_hora_inicio = self.cleaned_data['data_hora_inicio']
        if data_hora_inicio <= timezone.now():
            raise forms.ValidationError('Escolha uma data e horário futuros.')
        return data_hora_inicio

    def clean(self):
        cleaned_data = super().clean()
        barbeiro = cleaned_data.get('barbeiro')
        servicos = cleaned_data.get('servicos')
        inicio = cleaned_data.get('data_hora_inicio')

        if not (barbeiro and servicos and inicio):
            return cleaned_data

        duracao = sum(servico.duracao_min for servico in servicos)
        fim = inicio + timedelta(minutes=duracao)
        conflitos = Agendamento.objects.filter(
            barbeiro=barbeiro,
            status__in=['pendente', 'confirmado'],
            data_hora_inicio__lt=fim,
            data_hora_fim__gt=inicio,
        )
        if self.instance is not None:
            conflitos = conflitos.exclude(pk=self.instance.pk)
        if conflitos.exists():
            raise forms.ValidationError(
                'Esse barbeiro já possui um agendamento nesse intervalo.'
            )

        cleaned_data['data_hora_fim'] = fim
        cleaned_data['valor_total'] = sum(
            (servico.preco for servico in servicos)
        )
        cleaned_data['xp_gerado'] = sum(
            servico.xp_gerado for servico in servicos
        )
        return cleaned_data
