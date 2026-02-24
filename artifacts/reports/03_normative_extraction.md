# 03_normative_extraction.md

Atualizado em: 2026-02-21 18:52

## Escopo desta entrega
- Extração de variáveis/critérios normativos a partir dos 4 PDFs core (sem scraping externo ainda).
- Geração de mapa de evidências rastreável (arquivo/página/trecho).

## Arquivos gerados
- `artifacts/reports/03_normative_map_raw.csv`

## Resumo quantitativo por campo/fila
- `acuidade_visual` | fila `ALL` | ocorrências: 9 | fontes: Mapeamento de Dados para IA Médica SUS.pdf, MedGemma SISREG_ Seleção de Modelo.pdf, Regulação Oftalmológica SUS_ Base Normativa.pdf
- `cdm` | fila `ALL` | ocorrências: 5 | fontes: Regulação Oftalmológica SUS_ Base Normativa.pdf
- `lateralidade` | fila `ALL` | ocorrências: 25 | fontes: Mapeamento de Dados para IA Médica SUS.pdf, MedGemma SISREG_ Seleção de Modelo.pdf, Pesquisa Regulação SUS_ Fontes Públicas.pdf, Regulação Oftalmológica SUS_ Base Normativa.pdf
- `tempo_evolucao` | fila `ALL` | ocorrências: 2 | fontes: Regulação Oftalmológica SUS_ Base Normativa.pdf
- `impacto_funcional` | fila `CATARATA` | ocorrências: 1 | fontes: Regulação Oftalmológica SUS_ Base Normativa.pdf
- `refracao_mencao` | fila `CATARATA` | ocorrências: 11 | fontes: Mapeamento de Dados para IA Médica SUS.pdf, Pesquisa Regulação SUS_ Fontes Públicas.pdf, Regulação Oftalmológica SUS_ Base Normativa.pdf
- `refratariedade_nao_melhora` | fila `CATARATA` | ocorrências: 3 | fontes: Regulação Oftalmológica SUS_ Base Normativa.pdf
- `metamorfopsia` | fila `DMRI` | ocorrências: 2 | fontes: Regulação Oftalmológica SUS_ Base Normativa.pdf
- `fundoscopia_disco_optico` | fila `GLAUCOMA` | ocorrências: 4 | fontes: Mapeamento de Dados para IA Médica SUS.pdf, Regulação Oftalmológica SUS_ Base Normativa.pdf
- `pio_mmHg` | fila `GLAUCOMA` | ocorrências: 21 | fontes: Mapeamento de Dados para IA Médica SUS.pdf, MedGemma SISREG_ Seleção de Modelo.pdf, Pesquisa Regulação SUS_ Fontes Públicas.pdf, Regulação Oftalmológica SUS_ Base Normativa.pdf
- `terapia_atual_colirios` | fila `GLAUCOMA` | ocorrências: 4 | fontes: MedGemma SISREG_ Seleção de Modelo.pdf, Regulação Oftalmológica SUS_ Base Normativa.pdf
- `fundoscopia` | fila `RETINA_DM` | ocorrências: 12 | fontes: Mapeamento de Dados para IA Médica SUS.pdf, Pesquisa Regulação SUS_ Fontes Públicas.pdf, Regulação Oftalmológica SUS_ Base Normativa.pdf
- `status_diabetes` | fila `RETINA_DM` | ocorrências: 6 | fontes: Mapeamento de Dados para IA Médica SUS.pdf, MedGemma SISREG_ Seleção de Modelo.pdf, Regulação Oftalmológica SUS_ Base Normativa.pdf

## Síntese normativa operacional (V1 confirmada)
- Universal (todas as filas): AV quantitativa, lateralidade, tempo de evolução.
- Condicional: glaucoma/pressão -> PIO numérica (mmHg).
- Condicional: DM/HAS -> fundoscopia/fundo de olho/mapeamento.
- Condicional: pediatria <3 anos -> teste do olhinho/reflexo vermelho.
- Específicos de fila: catarata (refratação/refratariedade/impacto funcional), glaucoma (disco óptico + terapia), retina DM (status diabetes + fundo), DMRI (metamorfopsia).

## Limite desta etapa
- Ainda não inclui scraping de novas fontes públicas externas; isso entra na fase seguinte (Camadas 1/2 online).