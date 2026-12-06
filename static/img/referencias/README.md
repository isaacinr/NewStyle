# Referências Visuais de Cortes — NewStyle

Coloque nesta pasta todas as imagens reais de cortes que deseja importar automaticamente para o catálogo de visagismo (`ReferenciaCorte`) ao executar:

```bash
python manage.py popular_banco
```

## Convenção de Nome de Arquivo

```text
<formato_rosto>_<curvatura>_<nome-do-corte>.(jpg|jpeg|png|webp)
```

### Valores válidos para `<formato_rosto>`
- `oval`
- `quadrado`
- `redondo`
- `triangular`
- `diamante`

### Valores válidos para `<curvatura>`
- `1` (Tipo 1 — Liso)
- `2a`, `2b`, `2c` (Ondulado)
- `3a`, `3b`, `3c` (Cacheado)
- `4a`, `4b`, `4c` (Crespo)

*(A comparação de formato e curvatura não diferencia maiúsculas de minúsculas.)*

## Exemplos
- `oval_1_corte-social-classico.jpg`
- `quadrado_2b_undercut-texturizado.jpg`
- `redondo_3b_taper-fade-cacheado.jpg`
- `triangular_4a_fade-nudred.jpg`
- `diamante_4c_low-fade-esponja.jpg`
