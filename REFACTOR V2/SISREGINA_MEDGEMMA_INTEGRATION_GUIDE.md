# SISREGINA V2 — MedGemma Integration Guide (Unified)

This document consolidates **all necessary guidance** for integrating MedGemma (via Ollama local runtime) into SISREGINA V2.

It includes:

- Integration rationale
- Rewrite prompt specification
- Expected response format
- Repair pass behavior
- Minimal logging metrics
- Definition of done (LLM integration)
- Integration validation checklist

This document is intended to remove ambiguity and allow deterministic implementation.

---

# 1. Integration Rationale

MedGemma is not used as the decision engine.

Decision authority remains deterministic (rules + checklist).

MedGemma enhances:

• Structured extraction (future step)  
• Rewrite quality  
• Clinical language normalization  
• Reduction of rejection risk  
• Demonstration of AI value in workflow  

Default mode:

→ Turbo ON (LLM enabled)  
→ Deterministic fallback if LLM unavailable  

This ensures:

• AI is visible  
• System is resilient  
• Edge narrative preserved  

---

# 2. LLM Integration Scope (Phase 1)

### FIRST TARGET

Integrate MedGemma into:

→ `/rewrite` endpoint

NOT `/analyze` yet.

Reason:

Rewrite is simpler and high impact visually.

---

# 3. Ollama Runtime Configuration

Base URL:
http://127.0.0.1:11434

Model alias:
medgemma-1_5-4b-it

Timeout:
~10 seconds

Fallback trigger:

• timeout
• runtime error
• invalid response
• parsing failure

---

# 4. Rewrite Prompt Specification

## Goal

Transform clinician input into a more complete and structured referral justification WITHOUT inventing data.

The model must:

• Preserve clinician authority
• Never hallucinate missing values
• Insert placeholders instead
• Improve clarity and organization
• Respect queue context

---

## Prompt Template

SYSTEM:

You are a clinical assistant helping improve referral justification text for specialist triage.

Rules:

- Do NOT invent clinical facts.
- Do NOT create values not present.
- If information is missing, leave placeholders in brackets.
- Keep tone clinical and concise.
- Maintain responsibility with clinician.
- Output only improved justification text.

USER:

Queue: {queue}

Original text:
{text}

Missing required fields:
{missing_fields}

Rewrite the justification so it becomes clearer, structured, and aligned with triage requirements without inventing data.

---

# 5. Expected Model Output

Plain text only.

NO markdown.
NO JSON.

Example:

Patient with suspected glaucoma presenting progressive visual worsening in [laterality]. Visual acuity [value] measured [time]. Intraocular pressure [value]. Referral justified due to progression and functional impact.

---

# 6. Repair Pass Behavior

Repair pass MUST:

### A. Guarantee output safety

• Non-empty text
• No hallucinated numeric values
• No fabricated measurements

### B. Normalize placeholders

Acceptable placeholders:

[missing]
[not provided]
[laterality]
[value]

Reject:

Fake numbers or fake exams.

### C. Fallback Condition

If repair fails:

→ revert to template rewrite

---

# 7. Logging Requirements (Minimal)

Each rewrite call logs:

request_id
latency_ms
llm_used (true/false)
fallback_reason (if any)

Optional:

token_estimate
repair_applied (true/false)

No heavy observability required.

---

# 8. Definition of Done — LLM Integration

LLM integration is considered DONE when:

✓ `/rewrite` calls MedGemma  
✓ Response returns improved structured text  
✓ Fallback works  
✓ Timeout handled  
✓ UI unaffected  
✓ Repair applied  
✓ Logs captured  

NOT required:

✘ perfect medical rewrite  
✘ analyze extraction  
✘ multimodal  
✘ fine tuning  

---

# 9. Integration Validation Checklist

## Functional

- Rewrite changes wording meaningfully
- No hallucinated numbers
- Placeholders preserved
- Fallback works when Ollama stopped

## Technical

- Timeout respected
- No crashes
- Repair catches malformed output

## UX

- Copy button still works
- Rewrite clearly better than template
- Decision engine unchanged

---

# 10. Future Extension (Not Now)

Later:

LLM → structured extraction → feeds rules.

NOT part of V2 deadline.

---

# END
