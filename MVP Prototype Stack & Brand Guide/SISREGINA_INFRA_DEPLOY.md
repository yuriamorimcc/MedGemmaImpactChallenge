# SISREGINA — Infraestrutura de Deploy (Arquitetura Oficial do MVP)

## Visão Geral
Este documento descreve a arquitetura oficial de execução do protótipo SISREGINA para fins de demonstração, avaliação e submissão em hackathon.

A arquitetura foi desenhada para:
- ser estável para avaliadores
- demonstrar uso ativo de modelo MedGemma
- manter narrativa de edge/offline-capable
- minimizar risco operacional

---

## Arquitetura de Runtime

### Servidor principal (Deploy)
**Ambiente:** VPS KVM2  
**Função:** hospedar aplicação web

Stack:
- FastAPI backend
- UI estática (HTML + JS)
- rules_engine determinístico
- armazenamento local JSONL (logs opcionais)

A VPS **não executa o modelo localmente**.  
Ela apenas coordena requisições e interface.

---

### Motor de IA (LLM Runtime)

**Modo oficial do demo:**  
Modelo MedGemma via endpoint/API remoto.

Função:
- rewrite clínico
- extração estruturada
- detecção linguística (ambiguidade, inconsistência etc.)

Configuração:
- ativo por padrão
- timeout configurado
- retries limitados

Fallback:
Se endpoint falhar → sistema ativa automaticamente modo determinístico.

---

### Modo Resiliente (Fallback)

Se o modelo ficar indisponível:

Sistema continua funcionando com:
- rules_engine
- checklist YAML
- templates estruturados

Isso garante:
- funcionamento offline
- estabilidade da demo
- argumento técnico de robustez

---

## Arquitetura Conceitual

Fluxo principal:

entrada texto médico  
→ analyze (LLM + rules)  
→ score + missing_fields  
→ rewrite assistido (LLM ou template)  

---

## Motivo da Arquitetura Escolhida

Rodar MedGemma localmente na VPS não é viável porque:
- VPS não possui GPU
- 8GB RAM é insuficiente para inferência estável 4B
- latência ficaria impraticável

Logo:

**Endpoint remoto = escolha técnica consciente, não limitação.**

---

## Prova de Capacidade Edge

O projeto demonstra capacidade edge não rodando o LLM localmente, mas sim por:

- footprint baixo
- ausência de banco
- zero dependência de cloud para core
- regras explicáveis
- execução em hardware comum

---

## Papel do Fine-Tuning (Opcional — P&D)

Caso experimentos apresentem bons resultados, será incluído:

Notebook Kaggle demonstrando:
- dataset usado
- procedimento de fine-tuning
- métricas comparativas
- análise qualitativa

Importante:
Esse componente é **prova de capacidade técnica**, não dependência do sistema.

Runtime oficial continua usando modelo base.

---

## Decisão Arquitetural Final (Fonte Única de Verdade)

Deploy do app:
VPS KVM2

LLM runtime:
MedGemma via endpoint remoto (ativo por padrão)

Fallback:
Template + rules se falha de endpoint

Fine-tuning:
Notebook separado (opcional)

---

## Benefícios da Arquitetura

- demo estável para jurados
- infraestrutura barata
- baixo risco técnico
- narrativa coerente
- extensível para produção
- replicável em ambiente hospitalar

---

## Resumo Executivo

O sistema não depende de infraestrutura pesada para funcionar.  
O modelo é um acelerador de qualidade, não um ponto único de falha.

Essa escolha demonstra engenharia responsável, foco clínico e viabilidade real de implantação.

---

**Status:** Arquitetura congelada para submissão.
