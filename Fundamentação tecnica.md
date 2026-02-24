## **Fundamentação Técnica e Metodológica**

### **Seleção de Modelo, Arquitetura e Estratégia de Dados**

---

## **1\. Seleção do Modelo de IA (Família MedGemma)**

### **1.1 Critérios de seleção**

A escolha do modelo de linguagem para o Copiloto SISREG foi orientada por critérios técnicos, clínicos e operacionais, considerando explicitamente as restrições de prazo e infraestrutura do hackathon. Os critérios adotados foram:

* capacidade de compreensão e geração de texto clínico estruturado

* aderência a instruções normativas e checklists

* baixo risco de alucinação em tarefas não diagnósticas

* viabilidade de execução em infraestrutura acessível

* compatibilidade com fine-tuning eficiente (LoRA / QLoRA)

* alinhamento com os requisitos do MedGemma Impact Challenge

---

### **1.2 Avaliação das variantes MedGemma**

A análise comparativa das variantes disponíveis da família MedGemma indicou dois perfis principais:

#### **MedGemma 4B (Instruct / Text-only)**

* adequado para tarefas de extração, validação e reescrita de texto clínico

* custo computacional reduzido e baixa latência

* viável para prototipagem em Kaggle/Colab

* menor risco operacional no contexto do MVP

#### **MedGemma 27B (Text-only)**

* desempenho superior em raciocínio clínico complexo

* maior robustez para instruções longas e ambíguas

* custo computacional e complexidade significativamente maiores

---

### **1.3 Decisão adotada**

Para o MVP do hackathon, foi adotado o **MedGemma 4B**, por apresentar o melhor equilíbrio entre capacidade semântica, custo, latência e viabilidade de execução.

O projeto mantém, de forma explícita, a possibilidade de migração futura para o MedGemma 27B, caso métricas de aderência ao checklist ou estabilidade textual indiquem necessidade.

---

## **2\. Enquadramento do Problema: Regulação ≠ Diagnóstico**

### **2.1 Natureza do problema abordado**

O Copiloto SISREG não atua sobre diagnóstico médico, decisão terapêutica ou priorização clínica.

Seu foco exclusivo é a **qualidade informacional da solicitação de regulação**.

O problema abordado é predominantemente:

* normativo

* semântico

* operacional

Refere-se à ausência, imprecisão ou má estruturação de informações que já são conhecidas pelo profissional solicitante, mas não são adequadamente registradas no momento do encaminhamento.

---

### **2.2 Implicações para o uso de IA**

Esse enquadramento permite:

* redução significativa de riscos éticos e clínicos

* limitação clara da atuação do modelo

* manutenção do humano no controle

* maior aceitabilidade institucional e regulatória

---

## **3\. Arquitetura Híbrida: IA \+ Regras Determinísticas**

### **3.1 Princípio arquitetural**

A solução adota uma arquitetura híbrida, na qual o modelo de linguagem **não é a autoridade final**.

Decisões críticas são tomadas por regras explícitas derivadas de protocolos oficiais.

---

### **3.2 Papel do modelo de linguagem**

O MedGemma é utilizado para:

* transformar texto clínico livre em estrutura organizada

* identificar menções explícitas ou implícitas a campos relevantes

* sugerir reescritas mais completas e alinhadas ao protocolo

---

### **3.3 Papel das regras determinísticas**

A lógica baseada em regras é responsável por:

* validar presença/ausência de campos obrigatórios

* calcular índices de completude

* gerar alertas objetivos e explicáveis

* justificar bloqueios ou recomendações de ajuste

### Essa separação aumenta transparência, reduz alucinação e facilita auditoria.  **3.4 Opção deliberada por métricas de completude em vez de predição de devolução**

Embora seja tecnicamente possível treinar modelos para estimar a probabilidade de devolução de uma solicitação de regulação, esta abordagem não foi adotada neste projeto.

A decisão é deliberada e fundamentada em três fatores:

	1\.	Ausência de base estatística pública confiável

Os registros históricos completos de solicitações e devoluções do SISREG não são publicamente acessíveis, o que inviabiliza a construção de modelos preditivos robustos e auditáveis.

	2\.	Natureza normativa do problema

A devolução de solicitações ocorre majoritariamente por ausência de informações exigidas em protocolo, e não por padrões probabilísticos complexos. Nesse contexto, métricas de aderência objetiva ao checklist são mais adequadas do que estimativas estatísticas opacas.

	3\.	Evitar falsas precisões e vieses

Apresentar uma “probabilidade de devolução” poderia induzir interpretações equivocadas, atribuindo ao modelo um grau de certeza que não pode ser sustentado eticamente nem metodologicamente.

Em lugar disso, o sistema adota métricas transparentes de completude normativa, como:

	•	“7 de 10 critérios obrigatórios atendidos”

	•	“2 campos críticos ausentes”

Essa abordagem:

	•	é explicável

	•	é auditável

	•	respeita o papel do médico

	•	reduz risco de viés

	•	e atua de forma pedagógica, não punitiva

---

## **4\. Justificativa Metodológica do Dataset**

### **4.1 Ausência de dados operacionais públicos**

Os registros textuais reais de solicitações do SISREG não estão disponíveis publicamente em formato reutilizável, por razões legais e de governança de dados.

Essa limitação é estrutural e nacional.

---

### **4.2 Fonte de verdade normativa**

Para o problema abordado, a fonte de verdade não é o comportamento médio observado nos logs, mas sim:

* protocolos clínicos oficiais

* manuais de regulação

* critérios formais de aceite e devolução

Esses documentos definem objetivamente o que constitui uma solicitação válida.

---

### **4.3 Estratégia adotada**

O dataset é construído a partir de:

* dados normativos públicos (ground truth)

* fragmentos observáveis citados em relatórios e auditorias

* dados sintéticos supervisionados, gerados a partir de checklists reais

Essa abordagem é metodologicamente defensável, compatível com a LGPD e suficiente para tarefas de validação normativa.

---

## **5\. Especialidade Foco: Oftalmologia**

### **5.1 Justificativa da escolha**

Oftalmologia foi selecionada como especialidade inicial do MVP por apresentar:

* altas taxas documentadas de devolução de solicitações

* protocolos bem definidos e amplamente disponíveis

* dependência de informações objetivas e mensuráveis

* grande volume de atendimentos regulados no SUS

---

### **5.2 Conteúdo Descritivo Mínimo (CDM)**

Análises indicam que a maioria das devoluções decorre da ausência do Conteúdo Descritivo Mínimo, como:

* acuidade visual

* lateralidade

* exames prévios

* tempo de evolução

* impacto funcional

O Copiloto SISREG atua diretamente na prevenção dessas falhas.

---

## **6\. Visão de Produto e Evolução**

### **6.1 MVP (Hackathon)**

O MVP contempla:

* entrada principal por texto clínico

* checklist de completude em tempo real

* bloqueio pedagógico de submissões incompletas

* geração de justificativa estruturada

---

### **6.2 Evoluções futuras (fora do escopo do MVP)**

Possíveis extensões incluem:

* integração com transcrição de áudio da consulta

* pré-preenchimento automático com confirmação humana

* métricas históricas de melhoria por profissional

* gamificação leve como treinamento aplicado de protocolo

Essas evoluções reforçam o caráter de apoio cognitivo sem alterar o papel do sistema.

---

## **7\. Considerações Finais**

Este documento consolida as decisões técnicas e metodológicas que fundamentam o projeto, garantindo:

* alinhamento com os requisitos do desafio

* rigor ético e regulatório

* viabilidade de execução no prazo do hackathon

* clareza sobre limites e responsabilidades do sistema

Ele deve ser lido como **documento complementar** ao Documento A (escopo e execução), fortalecendo a defesa técnica e a narrativa institucional do projeto.

