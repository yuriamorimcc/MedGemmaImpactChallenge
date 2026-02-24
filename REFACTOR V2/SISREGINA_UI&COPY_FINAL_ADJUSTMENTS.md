# SISREGINA — FINAL UI REFACTOR (V2.1)

This document is the FINAL canonical specification for UI adjustments.
No copy invention. No structural reinterpretation.

---

# 1. HEADER

Keep global navigation:

Intro | Demo | Roadmap

Do NOT convert to tabs.

Right side layout order:

Language Toggle  
AI Mode Badge + Info icon

Spacing must prevent overlap on desktop widths.

The Blue tone used for the gradient must be changed for #00aedc

---

# 2. AI MODE BADGE (REPLACES TURBO)

Português:
AI ativo  
IA indisponível — fallback ativo

English:
AI mode active  
AI unavailable — fallback active

Never use “Turbo”.

---

# 3. AI INFO TOOLTIP

Triggered by info icon next to AI badge.

### EN

Title:
AI Mode

Body:
Uses MedGemma, a medical language model optimized to run locally on consumer devices.

AI mode assists rewriting clinical justifications while preserving regulatory completeness.

If AI becomes unavailable, SISREGINA automatically switches to a deterministic rules engine, ensuring safe and reliable operation without blocking workflow.

No patient data leaves the device.

---

### PT-BR

Title:
Modo IA

Body:
Utiliza o MedGemma, um modelo de linguagem médica otimizado para rodar localmente em dispositivos de consumo.

O modo IA auxilia na reescrita de justificativas clínicas preservando a completude regulatória.

Se a IA não estiver disponível, o SISREGINA alterna automaticamente para um mecanismo determinístico baseado em regras, garantindo operação segura sem interromper o fluxo.

Nenhum dado do paciente sai do dispositivo.

---

# 4. INTRO STRUCTURE

Intro uses LOCAL tabs only inside Intro page.

EN:
Problem | Specialty | Solution

PT:
Problema | Especialidade | Solução

Tabs swap content inside same card.
No page scroll.
No horizontal scroll.

Hero appears ONLY in Solution tab.

Hero includes:
Logo emphasis
Title
Bullets
Trust Statement
CTAs

Hero must NOT appear in Problem or Specialty.

---

# 4. INTRO COPY

## 4.1 PROBLEM

### EN

Brazil’s public health system coordinates specialist access through SISREG.

A significant portion of referrals are returned not because of lack of capacity — but because clinical justification is incomplete.

Public studies indicate that more than 60% of returned referrals are associated with missing mandatory clinical information.

This creates an invisible backlog:
not a shortage of appointments — but a loop of correction and delay.

Consequences:

• longer waiting times  
• unnecessary administrative workload  
• avoidable disease progression  

SISREGINA acts before referrals reach the queue — validating regulatory completeness at the point of care.

---

### PT-BR

O Sistema Único de Saúde organiza o acesso à atenção especializada por meio do SISREG.

Uma parcela significativa dos encaminhamentos é devolvida não por falta de vaga — mas por insuficiência de justificativa clínica.

Estudos públicos indicam que mais de 60% das devoluções estão associadas à ausência de informações clínicas obrigatórias.

Isso cria uma fila invisível:
não é escassez — é retrabalho.

Consequências:

• aumento do tempo de espera  
• sobrecarga administrativa  
• progressão evitável de doenças  

O SISREGINA atua antes da fila — validando a completude regulatória no ponto de cuidado.

---

## 4.2 SPECIALTY

### EN

The pilot focuses on Ophthalmology — a high-volume specialty with clearly structured regulatory criteria such as visual acuity, intraocular pressure, and laterality.

Its structured nature makes it ideal for validating AI-assisted regulatory completeness before expanding to additional specialties.

---

### PT-BR

O piloto começa pela Oftalmologia — especialidade de alto volume e critérios regulatórios altamente estruturáveis, como acuidade visual, pressão intraocular e lateralidade.

Essa estrutura permite validar a assistência regulatória por IA antes da expansão para outras especialidades.

---

## 4.3 SOLUTION HERO

### EN TITLE

SISREGINA — Smart Intake System for REGulation and Intelligent Navigation Assistant

Bullets:

• Improves referral quality for specialist triage  
• Combines AI rewrite support with deterministic checklist safety  
• Supports clear and auditable clinical communication  

Trust Statement:

Clinical authority remains with healthcare professionals.  
SISREGINA supports regulatory quality — it does not replace medical judgment.

CTAs:

Start demo  
View roadmap

---

### PT TITLE

SISREGINA — Copiloto para Regulação Clínica

Bullets:

• Melhora a qualidade do encaminhamento para triagem especializada  
• Combina apoio de reescrita por IA com segurança determinística  
• Suporta comunicação clínica clara e auditável  

Trust Statement:

A autoridade clínica permanece com o profissional de saúde.  
O SISREGINA apoia a qualidade regulatória — não substitui decisão médica.

UI Guideline for Trust Statement:
Must appear between bullets and CTA buttons.
Subtle visual distinction.
No alert colors.
No label “disclaimer”.

CTAs:

Iniciar demonstração  
Ver roadmap


---

# 4.5 DESIGN NOTES (FOR INTRO TABS)

Trust Statement must:

• be visually distinct but subtle  
• include a small icon (shield/check/medical cross)  
• not use alert colors  
• not be labeled as disclaimer  
• sit between bullets and CTAs

Maintain premium spacing.
Avoid clutter.

---

# 5. DEMO PAGE

## 5.1 Page Title

EN:
Clinical Referral Preparation

PT:
Preparação do Encaminhamento Clínico

Replace current “Fluxo de Demonstração”.

---

## 5.2 Demo Mode Placement

Place Demo Mode menu to the RIGHT of “Rewrite Style” selector.

Layout:
Rewrite Style | Demo Mode

Demo Mode contains 3 vertical buttons.

Add dice icon (random style) next to Demo Mode title.

---

## 5.3 Do NOT change

• Reset button (already correct)  
• Copy icon button (already correct)  
• Button order (Analyze → Generate rewrite → Reset)  

---

# 6. ROADMAP PAGE — 6 FINAL CARDS

Each card must use a semantically aligned icon.

Icons must visually correspond to feature meaning.
No generic symbols.

---

## 6.1 Structured Extraction

Icon:
Document with structured lines

EN:
Faster and more consistent triage preparation from free‑text referrals.

Technical note:
Schema-safe repair layer ensures stable key normalization before rule validation.

PT:
Preparação de triagem mais rápida e consistente a partir de texto livre.

Nota técnica:
Camada de reparo semântico garante normalização estável antes da validação por regras.

---

## 6.2 Multimodal Expansion

Icon:
Waveform + image symbol

EN:
Richer clinical evidence through audio capture and multimodal inputs.

Technical note:
Future integration of consultation audio transcription to pre‑fill regulatory fields while preserving clinician review authority.

PT:
Evidência clínica ampliada por captura de áudio e entradas multimodais.

Nota técnica:
Integração futura de transcrição de consulta para pré-preenchimento regulatório com validação pelo profissional.

---

## 6.3 SISREG Integration Path

Icon:
Network / connected nodes

EN:
Seamless integration with existing regulatory infrastructure.

Technical note:
API‑gateway ready architecture compatible with municipal SISREG deployments.

PT:
Integração fluida com a infraestrutura regulatória existente.

Nota técnica:
Arquitetura preparada para integração via API com implantações municipais do SISREG.

---

## 6.4 Quality Monitoring

Icon:
Analytics / chart symbol

EN:
Transparent operational monitoring for regulatory reliability.

Technical note:
Telemetry loop tracks latency, request_id and fallback events for auditing.

PT:
Monitoramento transparente para confiabilidade regulatória.

Nota técnica:
Loop de telemetria registra latência, request_id e eventos de fallback para auditoria.

---

## 6.5 Continuous Learning Layer

Icon:
Brain with circular arrows

EN:
Professional development through feedback and regulatory pattern reinforcement.

Technical note:
Gamified compliance signals and longitudinal performance feedback encourage structured referral improvement.

PT:
Aprendizado contínuo do profissional por meio de reforço regulatório.

Nota técnica:
Sinais gamificados de conformidade e feedback longitudinal estimulam melhoria estruturada dos encaminhamentos.

---

## 6.6 Multi‑Specialty Expansion

Icon:
Layered stack or grid

EN:
Scalable expansion to additional clinical specialties using the same regulatory validation core.

Technical note:
Checklist-driven architecture allows rapid onboarding of new specialty rule sets.

PT:
Expansão escalável para novas especialidades clínicas com o mesmo núcleo regulatório.

Nota técnica:
Arquitetura baseada em checklist permite rápida incorporação de novos conjuntos de regras.


---

# 8. NON‑NEGOTIABLES

Do NOT:

• reintroduce Turbo  
• change global navigation  
• move Hero outside Solution  
• create scroll-heavy layouts  
• invent new copy  
• modify backend contracts  

