# Copiloto de Regulação Clínica para o SUS (SISREG) 🏥🤖

**Impact Challenge – IA Médica | Google MedGemma**

---

## 📖 Visão Geral do Projeto

Este projeto propõe o desenvolvimento de um **Copiloto de Regulação Clínica** baseado em IA, voltado à qualificação de solicitações de regulação no SUS (SISREG), atuando **na ponta do cuidado**, antes da análise pelo regulador.

O objetivo principal é reduzir devoluções de solicitações por justificativa clínica inadequada ou incompleta, mitigando a "fila invisível" (quando o paciente nem consegue entrar na fila por problemas formais). A solução atua como um **auditor cognitivo e pedagógico**, auxiliando o profissional a produzir uma justificativa adequada aos critérios normativos oficiais, sem substituir o regulador nem automatizar decisões clínicas.

## ⚠️ O Problema e o Enquadramento

Sistemas estaduais e municipais de regulação (como SISREG) sofrem com a devolução estrutural de solicitações por inadequação textual ou falta de informações (*gates semânticos*). Isso resulta em retrabalho médico, atraso no cuidado e desperdício de capacidade regulatória.

O projeto atua estritamente sobre a **qualidade informacional da solicitação**, tratando um problema primariamente normativo, semântico e operacional – desvinculado de diagnóstico médico ou de decisão terapêutica.

## 💡 A Solução (O que é e o que não é)

Um sistema de IA focado na validação de qualidade:
✅ Analisa a justificativa clínica antes do envio definitivo ao SISREG  
✅ Compara o texto livre com **checklists normativos** derivados de protocolos públicos  
✅ Identifica **lacunas de informação**  
✅ Sugere **reescrita estruturada**, mantendo o médico no controle  

O sistema **NÃO**:
❌ Decide prioridade de fila  
❌ Aprova ou reprova solicitações de fato  
❌ Substitui o regulador humano  
❌ Realiza diagnósticos ou prescreve condutas  

---

## ⚙️ Fundamentação Técnica e Metodológica

### 1. Seleção do Modelo: MedGemma 4B

A escolha do **MedGemma 4B (Instruct / Text-only)** baseou-se no melhor equilíbrio entre capacidade semântica (compreensão de texto clínico estruturado), baixo risco de alucinação e viabilidade de execução com custo computacional reduzido (permitindo prototipagem ágil ou operação enxuta). Arquiteturalmente, prevê-se *upgrade* futuro para o MedGemma 27B conforme demandas por raciocínio mais complexo.

### 2. Arquitetura Híbrida: IA + Regras Determinísticas

O modelo de linguagem **não é a autoridade final**. O design acopla o LLM a um motor de regras estritas:

- **Papel do Modelo de Linguagem (MedGemma)**: Transforma o texto clínico livre em estrutura, extrai dados e sugere formatação.
- **Papel das Regras Determinísticas**: Toma decisões críticas validando a presença de dados obrigatórios no protocolo, calculando completude em vez de probabilidades abstratas.  
*Ex: "2 campos críticos ausentes" é explicável e auditável, ao contrário de "85% de chance de devolução".*

### 3. Estratégia de Dados Híbrida em Três Camadas

Dado o acesso escasso a logs reais do SUS por razões de LGPD, a estratégia adotada assegura o respeito à privacidade baseando-se em:

1. **Camada 1 (Dados reais observáveis)**: Relatórios e manuais, e casos de devoluções no Município do RJ como referencial analítico empírico.
2. **Camada 2 (Dados Normativos Nacionais)**: A verdadeira *ground truth* – Portarias e protocolos clínicos do MS que formam os checklists oficiais.
3. **Camada 3 (Dados Sintéticos)**: Simulações rigorosamente embasadas nos protocolos geradas para *fine-tuning* (LoRA) e *stress-testing*.

### 4. Especialidade Foco: Oftalmologia

A oftalmologia inaugura o MVP pelas altas taxas documentadas de devolução, pela existência de protocolos estruturados embasados em dados mensuráveis (acuidade visual, lateralidade, exames específicos) e pelo altíssimo volume nas filas de regulação no SUS.

---

## 🚀 Diferenciais

- **Agente Preventivo**: Atua **antes** do envio ao fluxo regulatório, resolvendo o problema na origem.
- **Natureza Pedagógica**: Converte o caráter *punitivo* da devolução clássica num *feedback instrucional* imediato de adequação.
- **Segurança e Transparência**: Preserva o humano no *loop*, foca em aderência a manuais, desvia do viés probabilístico e atua de maneira 100% amparada em regulamentos oficiais.
- **Modelo Leve e Edge-ready**: Baseado em *Small Language Models (SLMs)* orientados por diretrizes, permitindo escalabilidade local nos entes da federação.
