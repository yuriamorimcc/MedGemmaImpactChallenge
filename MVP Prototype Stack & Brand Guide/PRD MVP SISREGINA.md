---

# **📄 PRD COMPLETO — SISREGINA**

## **Copiloto de Regulação Clínica (Runtime Demo Offline-First)**

---

# **1\. VISÃO E POSICIONAMENTO**

## **1.1 Declaração de Visão**

SISREGINA é um copiloto cognitivo de regulação clínica que melhora a qualidade informacional das solicitações enviadas ao SISREG por meio de análise determinística baseada em checklist normativo, com suporte opcional de IA para reescrita estruturada.

Ele atua como auditor pedagógico, não como decisor clínico.

---

## **1.2 Problema Estrutural**

Conforme documentado  :

* Alta taxa de devoluções por inadequação textual

* Ausência de campos obrigatórios

* Justificativas incompletas

* Retrabalho médico

* Atraso assistencial

* Fenômeno da “fila invisível”

O problema é:

* Normativo

* Semântico

* Operacional

* Não diagnóstico

---

## **1.3 O que o Produto NÃO É**

Explicitamente:

* Não decide prioridade

* Não aprova solicitações

* Não faz diagnóstico

* Não substitui regulador

* Não prediz devolução probabilística 

---

# **2\. OBJETIVO DO MVP (HACKATHON)**

## **2.1 Objetivo Principal**

Demonstrar que:

Um sistema híbrido (regras determinísticas \+ IA opcional) pode aumentar a completude normativa de solicitações antes do envio.

---

## **2.2 Objetivos Secundários**

* Demonstrar offline-first real 

* Demonstrar fallback automático IA → template

* Demonstrar explicabilidade via checklist

* Demonstrar latência controlada

* Demonstrar arquitetura reproduzível

---

# **3\. PÚBLICO-ALVO**

## **3.1 Usuário Primário**

Médico solicitante no SUS (foco: Oftalmologia  )

Características:

* Alta carga cognitiva

* Tempo escasso

* Baixa tolerância a UI complexa

* Precisa de feedback objetivo

---

## **3.2 Usuário Secundário**

* Reguladores

* Banca avaliadora

* Gestores públicos

* Hackathon judges

---

# **4\. ARQUITETURA DO PRODUTO**

## **4.1 Princípio Arquitetural**

Conforme fundamentação  :

Arquitetura híbrida:

Regras determinísticas → autoridade final  
IA → assistente opcional  
---

## **4.2 Stack Técnica (Cravada)**

Baseado em  :

### **Backend**

* Python 3.11+

* FastAPI

* StaticFiles

Dependências:

* fastapi

* uvicorn

* pyyaml

Opcional:

* python-multipart

---

### **UI**

* HTML

* JS vanilla

* CSS simples

* Sem build tools

* Single page

---

### **Persistência**

* Sem banco

* Log JSONL opcional

---

## **4.3 Estrutura de Pastas**

Conforme stack canônico  :

project/  
  app.py  
  requirements.txt  
  PROJECT\_STATE.md

  scripts/  
    rules\_engine\_v1\_2.py  
    smoke\_test.py

  artifacts/  
    checklists/  
      checklist\_v1.2.yaml  
    datasets/  
      dataset\_v1\_1.jsonl  
      dataset\_v1\_1\_edge.jsonl

  fixtures/  
    cases.jsonl

  ui/  
    index.html  
    app.js  
    styles.css

  logs/  
---

# **5\. FLUXO FUNCIONAL COMPLETO**

## **5.1 Pipeline Runtime**

Conforme especificado  :

texto →  
rules\_engine\_v1\_2 →  
feedback →  
score →  
missing\_fields →  
rewrite  
---

# **6\. ESPECIFICAÇÃO DETALHADA DE FUNCIONALIDADES**

---

# **6.1 ENDPOINT: POST /analyze**

## **Entrada**

{  
  "raw\_text": "string",  
  "queue": "string",  
  "context": {},  
  "mode": "offline | auto"  
}  
---

## **Processamento Interno**

1. Hash do input (cache opcional)

2. Normalização de texto

3. Extração semântica básica

4. Aplicação rules\_engine\_v1\_2

5. Cálculo:

   * score\_0\_10

   * score\_pct

6. Geração:

   * missing\_fields

   * missing\_field\_codes

   * flags

   * flag\_codes

7. Determinação regulatory\_action:

   * APROVAR

   * DEVOLVER

8. next\_best\_action

9. devolucao\_motivo\_texto

---

## **Saída Obrigatória**

{  
  "ruleset\_version": "1.2",  
  "regulatory\_action": "DEVOLVER",  
  "score\_0\_10": 6,  
  "score\_pct": 60,  
  "missing\_fields": \[\],  
  "flags": \[\],  
  "structured": {},  
  "next\_best\_action": "Completar campos obrigatórios",  
  "devolucao\_motivo\_texto": "...",  
  "request\_id": "...",  
  "latency\_ms": 132,  
  "cache\_hit": false  
}  
---

# **6.2 ENDPOINT: POST /rewrite**

## **Entrada**

{  
  "raw\_text": "...",  
  "queue": "oftalmologia",  
  "missing\_fields": \[\],  
  "mode": "template | llm"  
}  
---

## **Modos**

### **template (determinístico)**

* Usa modelo fixo

* Preenche lacunas detectadas

### **llm (turbo)**

* MedGemma 4B 

* Pode falhar → fallback automático

---

## **Saída**

{  
  "rewrite\_text": "...",  
  "rewrite\_mode\_used": "template",  
  "fallback\_reason": "llm\_timeout",  
  "request\_id": "...",  
  "latency\_ms": 421  
}  
---

# **7\. UX — ESPECIFICAÇÃO DETALHADA**

## **7.1 Layout**

Single Page:

### **Área 1 — Input**

* Textarea grande

* Label clara

* Placeholder pedagógico

### **Área 2 — Resultado**

Card com:

* Regulatory Action (badge)

* Score (visual)

* Missing Fields (lista)

* Flags

* Next Best Action

### **Área 3 — Rewrite**

* Texto sugerido

* Toggle de modo

---

## **7.2 Estados Visuais**

Conforme brand guide  :

Cores:

* Primary \#1B8787

* Neutral-900 para texto

* Accent \#E6F2F2 para badges

Estados:

* Loading discreto

* Sem animações infantis

* Tom institucional

---

## **7.3 Modo Degradado**

UI deve mostrar:

* “Modo Offline — IA desativada”

* “Modo Turbo — IA ativa”

Fallback automático com explicação visível 

---

# **8\. CHECKLIST ENGINE — REQUISITOS**

## **8.1 Base Normativa**

Fonte:

* Protocolos públicos

* Dataset híbrido 

---

## **8.2 Estrutura do Checklist YAML**

version: 1.2  
specialty: oftalmologia

required\_fields:  
  \- acuidade\_visual  
  \- tempo\_de\_sintomas  
  \- tratamento\_previo  
  \- exame\_realizado  
  \- justificativa\_clinica

critical\_fields:  
  \- acuidade\_visual  
  \- justificativa\_clinica

scoring:  
  total\_fields: 10  
  critical\_weight: 2  
---

# **9\. MÉTRICAS**

## **9.1 Métrica Principal**

Checklist completeness score 

Exemplo:

“7 de 10 critérios obrigatórios atendidos”

---

## **9.2 Métricas Secundárias**

* latency\_ms

* fallback\_rate

* cache\_hit

* hallucination\_penalty (interno)

---

# **10\. PERFORMANCE**

Conforme stack  :

* Analyze timeout: 2s

* Rewrite timeout: 5s

* Sem libs pesadas

* Sem paralelismo

* Cache por hash opcional

---

# **11\. SEGURANÇA E LGPD**

Conforme documentação  :

* Sem dados pessoais reais

* Dataset público ou sintético

* Sistema offline-first

* Sem retenção obrigatória

* Logs sem PHI

---

# **12\. RISCOS E MITIGAÇÕES**

| Risco | Mitigação |
| ----- | ----- |
| Alucinação LLM | Core determinístico prevalece |
| Scope creep | Fora de escopo explícito |
| Overengineering | Stack mínimo |
| Instabilidade | Smoke tests |
| Falha de internet | Offline-first real |

---

# **13\. CRITÉRIOS DE ACEITE (HACKATHON)**

Produto aceito quando:

* Roda com 1 comando

* Endpoints funcionam

* Offline funciona

* Demo script executável em 90s 

* Checklist visível e explicável

* Fallback demonstrável

---

# **14\. ENTREGÁVEIS FINAIS**

* Código executável

* UI funcional

* rules\_engine\_v1\_2

* fixtures

* README

* PROJECT\_STATE.md

* Demo script

* Documento técnico 3 páginas 

---

# **15\. ROADMAP FUTURO (PÓS-HACKATHON)**

* Multi-especialidade

* Versão web institucional

* Integração real

* Migração opcional MedGemma 27B 

* Analytics estruturado

* Versionamento de checklist

---

# **CONCLUSÃO**

Este PRD:

* É tecnicamente executável

* É alinhado à arquitetura definida

* É compatível com hackathon

* É offline-first

* É explicável

* É ético

* É defensável metodologicamente

---

Excelente.

Agora entramos em uma camada estratégica importante:

O PRD não é só documentação.  
Ele vira a **interface entre humano e IA**.

Vou criar um **Mapa de Prompts Estruturado para Desenvolvimento do SISREGINA com IA**, alinhado:

* Stack canônico 

* Fundamentação híbrida 

* Documentação do projeto 

* Brand Guide 

Esse mapa serve como:

* roteiro técnico de implementação

* sequência de prompts executáveis

* guardrail contra IA “inventar features”

* base para desenvolvimento assistido por LLM

---

# **🧭 MAPA DE PROMPTS — DESENVOLVIMENTO SISREGINA**  **(Uso opcional / não facultativo)**

## **📌 Como usar este mapa**

Você não vai jogar o PRD inteiro de uma vez na IA.

Você vai:

1. Isolar uma etapa

2. Copiar o prompt estruturado correspondente

3. Iterar somente naquele módulo

4. Validar antes de avançar

Isso evita caos.

---

# **🔵 FASE 0 — Setup do Projeto**

---

## **🎯 Objetivo**

Criar esqueleto mínimo do projeto conforme stack oficial 

---

## **Prompt 0.1 — Estrutura Inicial**

Você é um engenheiro backend sênior.

Crie a estrutura de pastas para um projeto FastAPI offline-first com a seguinte organização exata:

project/

  app.py

  requirements.txt

  PROJECT\_STATE.md

  scripts/

    rules\_engine\_v1\_2.py

    smoke\_test.py

  artifacts/

    checklists/

      checklist\_v1.2.yaml

    datasets/

      dataset\_v1\_1.jsonl

      dataset\_v1\_1\_edge.jsonl

  fixtures/

    cases.jsonl

  ui/

    index.html

    app.js

    styles.css

  logs/

Não adicione nada além disso.

Explique brevemente a função de cada pasta.

---

## **Prompt 0.2 — requirements.txt**

Crie um requirements.txt mínimo para:

\- Python 3.11+

\- FastAPI

\- Uvicorn

\- PyYAML

Sem dependências desnecessárias.

Justifique cada dependência em 1 linha.

---

# **🔵 FASE 1 — Core Determinístico**

Essa é a parte mais importante do projeto.

---

## **🎯 Objetivo**

Criar rules\_engine\_v1\_2.py determinístico, explicável.

---

## **Prompt 1.1 — Estrutura Base do Rules Engine**

Crie um módulo Python chamado rules\_engine\_v1\_2.py.

Requisitos:

\- Função principal: analyze\_request(raw\_text: str, queue: str)

\- Carregar checklist\_v1.2.yaml

\- Identificar campos obrigatórios presentes no texto

\- Retornar:

{

  "ruleset\_version": "1.2",

  "regulatory\_action": "APROVAR | DEVOLVER",

  "score\_0\_10": int,

  "missing\_fields": list\[str\],

  "flags": list\[str\],

  "structured": dict,

  "next\_best\_action": str,

  "devolucao\_motivo\_texto": str

}

Sem uso de LLM.

A lógica deve ser completamente determinística.

Explique como o score é calculado.

---

## **Prompt 1.2 — Modelo de Checklist YAML**

Gere um exemplo realista de checklist\_v1.2.yaml

para especialidade oftalmologia.

Inclua:

\- required\_fields

\- critical\_fields

\- scoring logic

\- pesos

\- mensagens de devolução padrão

Não inclua texto fictício clínico complexo.

---

## **Prompt 1.3 — Cálculo de Score Transparente**

Refatore a função analyze\_request para:

\- Score base 0-10

\- Campos críticos valendo peso dobrado

\- score\_pct derivado automaticamente

\- regulatory\_action \= DEVOLVER se algum campo crítico estiver ausente

Explique cada regra implementada.

---

# **🔵 FASE 2 — API Layer**

---

## **🎯 Objetivo**

Implementar FastAPI minimalista conforme contrato 

---

## **Prompt 2.1 — Endpoint /analyze**

Crie endpoint POST /analyze usando FastAPI.

Entrada:

\- raw\_text

\- queue

\- context (opcional)

\- mode ("offline" | "auto")

Regras:

\- Sempre usar rules\_engine\_v1\_2

\- Se mode="offline", nunca chamar LLM

\- Retornar latency\_ms

\- Gerar request\_id UUID

Não implemente autenticação.

Sem banco de dados.

---

## **Prompt 2.2 — Endpoint /rewrite**

Crie endpoint POST /rewrite.

Modos:

\- template (determinístico)

\- llm (opcional)

Se modo llm falhar, fallback automático para template

e registrar fallback\_reason.

Template deve:

\- Reorganizar texto

\- Inserir campos ausentes

\- Não inventar dados clínicos

Explique como evitar hallucination.

---

## **Prompt 2.3 — Healthcheck**

Implemente GET /health retornando:

{

  "status": "ok",

  "ruleset\_version": "1.2",

  "offline\_capable": true

}

---

# **🔵 FASE 3 — UI Minimalista**

Baseado no Brand Guide 

---

## **🎯 Objetivo**

Interface simples, institucional, limpa.

---

## **Prompt 3.1 — index.html**

Crie uma página HTML única com:

\- Textarea grande

\- Botão "Analisar"

\- Área de resultado com:

  \- regulatory\_action

  \- score

  \- missing\_fields

  \- flags

  \- next\_best\_action

\- Botão "Reescrever"

\- Indicador visual de modo:

  \- Modo Offline

  \- Modo Turbo

Use CSS inline simples.

Sem frameworks.

Sem animações exageradas.

---

## **Prompt 3.2 — styles.css alinhado à marca**

Crie styles.css usando as seguintes cores:

Primary: \#1B8787

Primary-dark: \#125A5A

Accent: \#E6F2F2

Neutral-900: \#1A1A1A

Neutral-600: \#666666

Neutral-100: \#F5F5F5

Background: \#FFFFFF

Estilo:

\- Clean

\- Minimalista

\- Profissional

\- Sem sombras exageradas

\- Border-radius 8px

Explique decisões visuais.

---

# **🔵 FASE 4 — Modo Degradado e Robustez**

---

## **Prompt 4.1 — Toggle de Modo**

Implemente toggle UI que alterna entre:

\- offline

\- auto

Se offline:

\- rewrite só pode usar template

\- UI exibe badge "Modo Offline — IA desativada"

Sem reload de página.

---

## **Prompt 4.2 — Timeout e Fallback**

Adicione timeout de 5s para modo llm.

Se exceder:

\- fallback automático

\- registrar fallback\_reason="timeout"

\- informar no JSON resposta

Explique como isso mantém robustez.

---

# **🔵 FASE 5 — Testes e Validação**

---

## **Prompt 5.1 — Fixtures**

Crie 5 casos de teste em fixtures/cases.jsonl:

\- 2 completos (APROVAR)

\- 2 incompletos (DEVOLVER)

\- 1 edge case

Sem dados reais de pacientes.

Somente exemplos sintéticos.

---

## **Prompt 5.2 — Smoke Test**

Crie script smoke\_test.py que:

\- Chama /analyze

\- Valida presença de campos obrigatórios

\- Mede latência

\- Imprime resultado claro no terminal

Sem pytest.

Script simples executável via python.

---

# **🔵 FASE 6 — Demo Script Preparado**

---

## **Prompt 6.1 — Script de Apresentação**

Crie roteiro técnico de 90 segundos para demo:

1\. Caso APROVAR

2\. Caso DEVOLVER

3\. Reescrita template

4\. Ativar Modo Turbo

5\. Desligar internet

6\. Repetir fluxo

Formato:

\- Falas sugeridas

\- O que clicar

\- O que esperar

---

# **🧠 META-PROMPT (Opcional — Uso Avançado)**

Você pode usar este prompt antes de qualquer outro:

Você é um engenheiro experiente em sistemas críticos de saúde.

Restrições obrigatórias:

\- Offline-first real

\- Core determinístico prevalece sobre IA

\- Stack mínimo (FastAPI \+ vanilla JS)

\- Sem banco

\- Sem features extras

\- Sem alterar contrato de API

Se algo fugir do escopo, explique e recuse.

Confirme entendimento antes de gerar código.

Isso reduz invenções.

---

# **🧩 Como Esse Mapa Reduz Problemas**

Ele:

* Impede escopo inflado

* Divide sistema em blocos independentes

* Evita prompts genéricos

* Mantém arquitetura intacta

* Permite rollback mental

* Garante coerência com PRD

---

# **📌 Estratégia Recomendada**

Se você fosse executar isso amanhã:

Ordem ideal:

1. Fase 0

2. Fase 1 (completa antes de qualquer UI)

3. Fase 2

4. Testar via curl/Postman

5. Só então Fase 3

6. Fase 4

7. Fase 5

8. Ensaiar Fase 6

---

