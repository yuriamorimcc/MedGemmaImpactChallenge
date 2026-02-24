# **DOCUMENTAÇÃO FINAL DO PROJETO**

## **Copiloto de Regulação Clínica para o SUS (SISREG)**

### **Impact Challenge – IA Médica | Google MedGemma**

---

## **1\. Visão Geral do Projeto**

Este projeto propõe o desenvolvimento de um **Copiloto de Regulação Clínica** baseado em IA, voltado à **qualificação de solicitações de regulação no SUS (SISREG)**, atuando **na ponta do cuidado**, antes da análise pelo regulador.

O sistema tem como objetivo **reduzir devoluções de solicitações por justificativa clínica inadequada ou incompleta**, mitigando o fenômeno conhecido como **“fila invisível”**, no qual o paciente não chega a entrar efetivamente na fila assistencial por falhas formais de preenchimento.

A solução não substitui o regulador nem automatiza decisões clínicas: ela **atua como auditor cognitivo e pedagógico**, auxiliando o profissional solicitante a produzir uma justificativa adequada aos critérios normativos existentes.

---

## **2\. Contexto e Problema**

### **2.1 O problema da regulação no SUS**

A análise combinada de dois relatórios de pesquisa profunda demonstrou que:

* A devolução de solicitações por inadequação textual ou ausência de informações é **estrutural no SISREG**, não um fenômeno isolado do Município do Rio de Janeiro.

* Sistemas estaduais e municipais (SISREG, CROSS, SUSfácil, GSUS etc.) implementam **gates semânticos** (soft ou hard) que barram solicitações mal justificadas.

* O Rio de Janeiro se destaca não por ser exceção do problema, mas por ser **exceção na transparência**, tornando o churn observável publicamente.

O resultado sistêmico é:

* retrabalho médico

* atraso no cuidado

* desperdício de capacidade regulatória

* opacidade para o paciente e para a gestão

---

## **3\. Proposta de Solução**

### **3.1 O que é o Copiloto SISREG**

Um sistema de IA que:

* analisa a justificativa clínica antes do envio ao SISREG

* compara o texto com **checklists normativos** derivados de protocolos públicos

* identifica **lacunas de informação**

* sugere **reescrita estruturada**, mantendo o humano no controle

### **3.2 O que o sistema NÃO faz**

* não decide prioridade

* não aprova nem reprova solicitações

* não substitui o regulador

* não realiza diagnóstico

* não prescreve condutas

---

## **4\. Escopo Geográfico e Metodológico**

### **4.1 Estratégia de escopo**

* **Escopo do dataset:** Nacional

* **Escopo da demonstração:** Município do Rio de Janeiro

Justificativa:

* O problema é nacional, mas os dados textuais reais são majoritariamente **invisíveis ao público** por razões legais.

* O Rio fornece uma **amostra observável**, usada como base empírica.

* Protocolos e manuais nacionais garantem **generalização**.

---

## **5\. Estratégia de Dados (Decisão Central)**

### **5.1 Dataset híbrido em três camadas**

#### **Camada 1 — Dados reais observáveis (Rio de Janeiro)**

* Relatórios públicos

* Manuais de regulação

* Exemplos de devolução textual

* Uso: validação qualitativa, calibração semântica e demo

#### **Camada 2 — Dados normativos nacionais**

* Protocolos clínicos do Ministério da Saúde

* Manuais estaduais de regulação

* Auditorias de TCU e TCEs

* Uso: definição de checklists e critérios de supervisão

#### **Camada 3 — Dados sintéticos supervisionados**

* Casos simulados com base estrita nos protocolos

* Pares: justificativa incompleta → justificativa adequada

* Rótulos: itens faltantes, critérios atendidos

* Uso: fine-tuning leve (LoRA) e stress-testing

Essa estratégia:

* respeita a LGPD

* evita dependência de dados sensíveis

* é tecnicamente defensável

* é adequada ao contexto de hackathon

---

## **6\. Arquitetura Técnica (Hackathon-ready)**

### **6.1 Infraestrutura**

* **VPS: KVM 2 (2 vCPU / 8 GB RAM / 100 GB NVMe)**  
  Função: orquestração, engenharia de dados (scraping, geração de dataset)  e coordenação do pipeline,  QA, documentação

* **Kaggle GPU (Plano A)**

   Função: fine-tuning LoRA

* **Máquina local (MacBook Pro)**

   Função: protótipo, inferência para demo, gravação de vídeo

### **6.2 Orquestração**

* OpenClaw rodando no VPS

* Execução serial de agentes (sem paralelismo)

* Jobs idempotentes, com checkpoints em disco

* Forte controle de custos de API

---

## **7\. Pipeline de Execução**

### **Fase 1 — Levantamento e extração de dados**

* Scraping de protocolos e manuais públicos

* Extração estrutural (PDF → JSON)

* Construção de checklists normativos

### **Fase 2 — Construção do dataset**

* Integração de dados reais observáveis

* Geração de dados sintéticos supervisionados

* QA automático \+ amostragem humana

### **Fase 3 — Fine-tuning (opcional, mas desejável)**

* LoRA em modelo pequeno/médio

* Métrica principal: completude semântica

* Stop rule clara se não houver ganho significativo

### **Fase 4 — Protótipo**

* Input: texto livre do caso

* Output:

  * justificativa estruturada

  * checklist de itens atendidos/faltantes

* Toggle baseline vs tuned (se aplicável)

### **Fase 5 — Avaliação e documentação**

* Comparação antes/depois

* Exemplos qualitativos

* Documento técnico (3 páginas)

### **Fase 6 — Vídeo**

* Demonstração funcional

* Evidência do problema

* Evidência de impacto

* Discussão ética

---

## **8\. Métricas de Avaliação**

* **Checklist completeness score**

   % de critérios obrigatórios presentes

* **Hallucination penalty**

   Inclusão de informações não suportadas pelo input

* **Tempo médio de correção**

* **Qualidade textual (avaliação humana)**

---

## **9\. Ética, LGPD e Governança**

* Uso exclusivo de dados públicos ou sintéticos

* Nenhum dado pessoal identificável

* Sistema offline/local-first sempre que possível

* Humano no loop em todas as decisões

* Transparência sobre limitações

---

## **10\. Diferenciais do Projeto**

* Atua **antes** da regulação, não depois

* Converte um sistema punitivo em pedagógico

* Reduz filas invisíveis sem criar demanda artificial

* Alinhado a modelos pequenos e edge

* Altamente replicável nacionalmente

* Caso de uso específico do Sul Global, pouco explorado globalmente

---

## **11\. Riscos e Mitigações**

| Risco | Mitigação |
| ----- | ----- |
| Dataset limitado | Estratégia híbrida |
| Fine-tuning não entregar ganho | Baseline \+ checklist |
| Infra limitada | Execução serial e enxuta |
| Viés local | Protocolos nacionais |
| Escopo inflado | Stop rules claras |

---

## **12\. Entregáveis do Hackathon**

1. Protótipo funcional

2. Dataset documentado

3. Notebook de treino/avaliação

4. Documento técnico (PDF)

5. Vídeo de 3 minutos

---

## **13\. Conclusão**

Este projeto demonstra como **modelos pequenos, bem orientados por dados normativos e aplicados na ponta do cuidado**, podem gerar impacto sistêmico real no SUS, sem substituir profissionais ou violar princípios éticos.

O Copiloto SISREG propõe uma **infraestrutura cognitiva local**, capaz de reduzir fricção administrativa, melhorar acesso ao cuidado e tornar visível um problema estrutural historicamente invisível.

