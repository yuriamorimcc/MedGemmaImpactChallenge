# 05_checklist_rules_v1_1

## Consolidação v1.1

Base documental consolidada e scraping encerrado conforme decisão.

### Arquivos finais
- Checklist: `artifacts/checklists/checklist_v1.1.yaml`
- Rules engine: `scripts/rules_engine_v1_1.py` (snapshot da versão ativa)

### Ajustes aplicados
1. **Min length** elevado para 30 caracteres (`min_length`) para reduzir solicitações telegráficas.
2. Inclusão de `regulator_rejection_tokens` no YAML para apoiar análises de devolução/indeferimento (não bloqueante no gating atual).
3. **Correção de cálculo de completude** no rules engine:
   - passou a usar chaves canônicas para evitar dupla contagem entre critérios universais e requisitos por fila.
   - `required_total` agora é baseado em conjunto único de requisitos.

### Próximo estado
- Dataset N=300 já gerado e validado com schema sem erros.
