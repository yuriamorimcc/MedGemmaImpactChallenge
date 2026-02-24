# SISREGINA V2 — Demo Hardening Guide

This document ensures the demo feels robust, intelligent, and reliable even under LLM variability and hackathon constraints.

Goal:

Prevent the demo from feeling fragile, slow, confusing, or unimpressive.

This is NOT about cheating — it is about ensuring correct perception of value.

---

# 1. LATENCY HANDLING

## Problem

LLM responses are not instantaneous.

Silence = perceived failure.

## Required UX

### Loading State

When Turbo is ON:

Show immediately:

• Spinner
• Message: "AI analyzing clinical justification…"
• Subtext: "MedGemma is extracting and improving structure."

Optional:

Display elapsed time.

---

## Timeout Strategy

Timeout ~10s.

If timeout:

Show:

"AI took too long — using deterministic fallback."

Never show errors.

---

# 2. FALLBACK UX

Fallback must feel intentional, not failure.

Show:

Badge:

Fallback Mode

Tooltip:

"AI unavailable — system continues with rules-based assistance."

This reframes fallback as resilience.

---

# 3. TEMPLATE VS TURBO PERCEPTION

User must FEEL improvement.

## Required

Turbo rewrite must:

• Be shorter OR
• More structured OR
• Cleaner language OR
• Better placeholders

Never same as template.

---

## UX Reinforcement

Add label:

"AI Enhanced Rewrite"

---

# 4. DEMO CASES

Without demo cases:

User doesn't know what to type.

## Required

Button:

Load Demo Case

Label:

"For demonstration only."

---

# 5. QUEUE EXPLANATION

Jurors do not know SISREG.

Add tooltip:

Queue = specialist triage category.

---

# 6. ERROR AVOIDANCE

Never expose:

• stack traces
• JSON parsing errors
• Ollama errors

All errors → fallback.

---

# 7. VISUAL CONFIDENCE SIGNALS

Add:

• Decision badge prominent
• Deterministic score stable
• AI label visible but not dominant

AI assists decision, not replaces.

---

# 8. RESPONSE QUALITY CONTROL

If LLM output is:

• Empty
• Too short
• Obviously wrong

Auto fallback.

User never sees broken output.

---

# 9. DEMO SCRIPT ALIGNMENT

Demo must show:

1. Incomplete text → Pending
2. Turbo rewrite improves clarity
3. Missing fields clear
4. Copy → paste → Approved

This shows value loop.

---

# 10. DEBUG STRATEGY (DEV ONLY)

Add console logs:

• latency
• fallback reason
• repair applied

Not shown to user.

---

# 11. UX MASKING STRATEGIES (ETHICAL)

Not deception — clarity.

Use:

• Loading explanation
• Fallback explanation
• Demo data
• Structured outputs
• Stable decisions

Avoid:

Fake speed
Fake decisions
Fake AI claims

---

# 12. DEFINITION OF DEMO READY

Demo ready when:

✓ No silent waits  
✓ No visible crashes  
✓ Turbo visibly helps  
✓ Fallback invisible friction  
✓ User knows what to do  
✓ Decision loop clear  

---

# END
