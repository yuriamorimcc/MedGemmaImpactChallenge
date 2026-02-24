# 04_public_sources_scraping.md

Atualizado em: 2026-02-21 19:00

## Estratégia aplicada
- Descoberta por web_search (fontes oficiais prioritárias).
- Download local da documentação pública relevante (PDF/HTML).
- Extração de texto para indexação e mineração normativa.

## Resultado de coleta
- Sucesso: **7**
- Falhas: **2**
- Índice: `inputs/sources/web/sources_index_web.csv`

- WEB_01 | ok | https://rondonia.ro.gov.br/wp-content/uploads/2023/12/PROTOCOLO-DE-ACESSO-A-REDE-DE-OFTALMOLOGIA.pdf
- WEB_02 | ok | https://www.gov.br/saude/pt-br/acesso-a-informacao/gestao-do-sus/programacao-regulacao-controle-e-financiamento-da-mac/regulacao/arquivos/sisregiii-geral-2018.pdf
- WEB_03 | error | https://www.saude.df.gov.br/documents/37101/87400/Protocolo+de+Regula%C3%A7%C3%A3o+de+Consulta+Oftalmol%C3%B3gica.pdf/7e740259-26a6-d299-8fec-66361d7ed0ea?t=1648647148272
  - erro: HTTPSConnectionPool(host='www.saude.df.gov.br', port=443): Read timed out. (read timeout=45)
- WEB_04 | error | https://atencaoprimaria.rs.gov.br/upload/arquivos/201712/13112328-protocolos-ses-oftalmologia-adulto.pdf
  - erro: ('Connection aborted.', ConnectionResetError(104, 'Connection reset by peer'))
- WEB_05 | ok | https://www.gov.br/conitec/pt-br/midias/protocolos/20211220_portal_retinopatia_diabetica.pdf
- WEB_06 | ok | https://bvsms.saude.gov.br/bvs/publicacoes/protocolos_acesso_ambulatorial_consulta_especializada.pdf
- WEB_07 | ok | https://saude.prefeitura.rio/wp-content/uploads/sites/47/2024/08/SISREG_SUBGERAL.pdf
- WEB_08 | ok | https://www.saude.sc.gov.br/edocman/areas-de-atuacao/regulacao-sur/manuais/manual%20sisreg_administrador_ambulatorial-28-06.pdf
- WEB_09 | ok | https://www.gov.br/saude/pt-br/composicao/saes/agora-tem-especialistas/publicacoes/protocolo-de-encaminhamento-as-ofertas-de-cuidados-integrados-em-oftalmologia.pdf

## Cobertura de marcadores normativos (presença por documento coletado)
- `acuidade_visual`: 5/7 documentos
- `lateralidade`: 7/7 documentos
- `tempo_evolucao`: 6/7 documentos
- `pio`: 3/7 documentos
- `fundoscopia`: 3/7 documentos
- `reflexo_vermelho`: 2/7 documentos
- `cdm`: 0/7 documentos

## Artefatos gerados
- PDFs/TXTs: `inputs/sources/web/`
- Índice web: `inputs/sources/web/sources_index_web.csv`