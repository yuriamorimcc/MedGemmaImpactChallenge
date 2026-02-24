# 00_state_of_inputs.md

Atualizado em: 2026-02-21 18:40

## Objetivo desta fase
Catalogar insumos existentes e consolidar a fonte de verdade operacional para iniciar Camadas 1/2.

## Inventário de insumos locais
- Catálogo completo gerado em: `artifacts/reports/01_inputs_catalog.csv`
- Documentos markdown ingeridos de: `inputs/docs_raw/`
- Quantidade de documentos `.md` analisados: 9

### Documentos detectados
- `Apresentação.md`
- `Checklist Oftalmologico + Schema V1.md`
- `Fundamentação tecnica.md`
- `JSON Schema + Mapa de regras.md`
- `Plano checklist + Schema.md`
- `Plano de ação.md`
- `generate_dataset.py.md`
- `rules_engine.py.md`
- `validate_dataset.py.md`

## Decisões consolidadas (fonte de verdade)
- Estratégia de dados híbrida em 3 camadas (real observável + normativo nacional + sintético supervisionado).
- Sistema não decide clinicamente; atua como auditor cognitivo/pedagógico com humano no loop.
- Schema alvo congelado: schema_v1.json com blocos id/locale/context/input/targets/extracted/rules_eval/labels/gold.
- labels.regulatory_action funciona em duas fases: label offline e output runtime (recalculado).

## Checklist/Regra clínica-normativa (resumo V1)
- Checklist universal: min_length, AV quantitativa, lateralidade, tempo de evolução.
- Condicionais principais: glaucoma->PIO; DM/HAS->fundoscopia; pediatria<3 anos->reflexo vermelho.

## Lacunas e pendências identificadas
- inputs/sources ainda vazio: levantamento de fontes públicas (Camadas 1/2) ainda não iniciado nesta fase.
- scripts baseline existem, mas ainda não foram executados end-to-end nesta fase (isso começa na Fase 2/3).

## Saída da Fase 1
- Estado dos insumos consolidado.
- Fonte de verdade para execução preservada nos docs de `inputs/docs_raw/`.
- Estrutura pronta para iniciar levantamento de fontes públicas (Camadas 1 e 2) na sequência.

## Próximo passo recomendado
Iniciar Fase 2 com coleta estruturada de fontes públicas e construção de `inputs/sources/sources_index.csv`.
