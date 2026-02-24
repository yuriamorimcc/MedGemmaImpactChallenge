# SISREGINA — HERO GLOBAL PERSISTENTE (ESPECIFICAÇÃO FINAL)

## Objetivo

O Hero Global Persistente funciona como a âncora visual e conceitual do SISREGINA em todas as abas (Intro, Demo e Roadmap). Ele apresenta claramente o que é o produto e qual valor entrega, eliminando a necessidade de heróis específicos por aba.

Deve:

- Comunicar identidade do produto
- Explicar o valor principal
- Reforçar IA + regulação + completude
- Permanecer consistente em todas as telas
- Reduzir redundância visual
- Criar sensação de produto real e coeso

---

## Copy Final

### 🇧🇷 Português

**Título**
SISREGINA

**Subtítulo**
Copiloto para Regulação Clínica

**Proposta de valor**
Assistência por IA para preparar encaminhamentos clínicos estruturados e reduzir devoluções evitáveis validando a completude regulatória no ponto de cuidado.

---

### 🇺🇸 English

**Title**
SISREGINA

**Subtitle**
Clinical Regulation Copilot

**Value Proposition**
AI-assisted preparation of structured clinical referrals that reduces avoidable returns by validating regulatory completeness at the point of care.

---

## Estrutura Visual

Ordem dos elementos:

1. Logo SISREGINA
2. Título
3. Subtítulo
4. Proposta de valor

Todos centralizados dentro do container Hero.

---

## Design

### Container

- Centralizado
- Padding vertical generoso
- Largura máxima controlada para leitura
- Separação clara do conteúdo abaixo

---

### Logo

- Elemento visual dominante
- Tamanho sugerido: 72–96px
- Centralizado acima do título

---

### Tipografia

#### Título
- Peso: Bold
- Maior tamanho tipográfico da página
- Cor principal do texto

#### Subtítulo
- Peso: Medium
- Menor que o título
- Cor secundária

#### Proposta de valor
- Peso: Regular
- Máx largura: 640–720px
- Cor secundária suave

---

## Espaçamento

- Logo → Título: pequeno
- Título → Subtítulo: médio
- Subtítulo → Proposta: pequeno
- Hero → Conteúdo abaixo: grande

---

## O que NÃO incluir no Hero

Não incluir:

- Botões
- Métricas
- Cards
- Checklists
- Explicações longas
- Disclaimer
- Detalhes técnicos de IA (ex: MedGemma)
- Conteúdo de abas

Esses elementos pertencem ao conteúdo específico das abas.

---

## Relação com as Abas

### Intro
Hero apresenta o produto → abas apresentam contexto.

### Demo
Hero contextualiza a ferramenta → interface demonstra funcionamento.

### Roadmap
Hero mantém identidade → roadmap apresenta evolução.

---

## Impacto Esperado

- Consistência visual
- Clareza de proposta
- Redução de redundância
- Sensação de produto real
- Navegação mais limpa
- Narrativa progressiva
- Melhor percepção de maturidade do produto

---

## Decisão Arquitetural

SISREGINA utilizará um único Hero persistente para todas as abas.

Não haverá Hero específico na aba Solution.

As abas conterão apenas conteúdo contextual, funcional ou explicativo.
