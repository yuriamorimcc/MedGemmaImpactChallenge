# QA Report — Dataset SISREG Oftalmologia (V1)

- JSONL: `artifacts/datasets/dataset_v1_1.jsonl`
- Schema: `artifacts/schema/schema_v1.json`
- Rows: **300**

## 1) JSON Schema Validation

- ✅ Sem erros de schema.


## 2) Distribuições

### Ações regulatórias

- APROVAR: 98
- DEVOLVER_PENDENCIA: 202

### Filas

- CATARATA: 125
- GLAUCOMA: 77
- RETINA_DM: 65
- DMRI: 13
- PEDIATRIA: 20

### Score de completude (bins)

- 0.9-1.0: 98
- 0.7-0.9: 110
- 0.3-0.5: 20
- 0.5-0.7: 62
- 0.0-0.3: 10

### Missing fields (Top 20)

- lateralidade: 98
- acuidade_visual: 81
- teste_olhinho_reflexo_vermelho: 71
- refractoriness_no_improvement: 59
- tempo_evolucao: 46
- fundoscopia: 32
- pio_mmHg: 28
- refraction_mentioned: 15
- functional_impact: 13
- current_therapy: 10
- metamorphopsia_or_equivalent: 2

## 3) Sanity Checks

- Contradições (action vs missing_fields): **0**
- Mismatch de triggers: **0**
- Mismatch texto vs extracted: **143**

### Contradições (amostras)

- (nenhum)

### Mismatch de triggers (amostras)

- (nenhum)

### Mismatch texto vs extracted (amostras)

- oph_v1_000008: texto tem tempo mas extracted.tempo_evolucao vazio
- oph_v1_000010: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000011: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000013: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000013: texto tem tempo mas extracted.tempo_evolucao vazio
- oph_v1_000016: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000017: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000018: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000019: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000019: texto tem tempo mas extracted.tempo_evolucao vazio
- oph_v1_000021: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000025: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000026: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000026: texto tem tempo mas extracted.tempo_evolucao vazio
- oph_v1_000029: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000032: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000035: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000035: texto tem tempo mas extracted.tempo_evolucao vazio
- oph_v1_000038: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000038: texto tem tempo mas extracted.tempo_evolucao vazio
- oph_v1_000040: texto tem PIO mas extracted.pio_mmHg vazio
- oph_v1_000041: texto tem tempo mas extracted.tempo_evolucao vazio
- oph_v1_000043: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000046: texto tem AV mas extracted.acuidade_visual vazio
- oph_v1_000057: texto tem AV mas extracted.acuidade_visual vazio
