# SISREGINA — Design System V2 (Updated with Tailwind Layer)

## Purpose
This document consolidates the visual and interaction guidelines for SISREGINA V2, incorporating a Tailwind CDN styling layer to accelerate premium UI delivery without altering the edge‑friendly architecture.

The goal is:

• Premium perception  
• Zero build complexity  
• Deterministic rendering  
• Fast implementation  
• Easy rollback  
• Offline compatibility later (optional CSS freeze)

---

# 1. DESIGN PRINCIPLES

## 1.1 Decision First
The UI exists to support clinical decision clarity.

Hierarchy:

1. Decision status
2. Missing items
3. Recommended rewrite
4. Original text

Never invert this hierarchy.

---

## 1.2 Copilot, Not Replacement

The system:
• Never auto‑submits
• Never overwrites original input
• Always keeps clinician in control

Rewrite appears separately with copy action.

---

## 1.3 Edge-Friendly Premium

Premium does NOT require heavy frameworks.

Premium =

• spacing
• typography
• color harmony
• feedback clarity
• motion restraint

Tailwind helps enforce consistency fast.

---

# 2. COLOR SYSTEM

## 2.1 Brand Gradient

Inspired by SISREG palette + SISREGINA identity.

Primary gradient:

Teal → Blue

Suggested tokens:

--brand-start: #2DD4BF
--brand-mid: #22C1C3
--brand-end: #2563EB

Tailwind usage:

bg-gradient-to-r from-teal-400 via-cyan-400 to-blue-600

Use sparingly:

• header accent
• decision badge glow
• CTA hover
• focus rings

NOT:

✘ full backgrounds

---

## 2.2 Decision Colors

### Approved
Green:
bg-emerald-500

### Pending
Amber:
bg-amber-500

### Rejected
Red:
bg-red-500

---

# 3. TYPOGRAPHY

System fonts only.

Tailwind:

font-sans

Hierarchy:

### Title
text-xl font-semibold

### Section
text-lg font-medium

### Body
text-sm text-gray-700

### Helper
text-xs text-gray-500

---

# 4. LAYOUT

Two-column desktop:

Left:
Input + queue + actions

Right:
Decision + feedback + rewrite

Tailwind grid:

grid grid-cols-2 gap-6

Mobile:

stack vertically.

---

# 5. COMPONENTS

## 5.1 Card

<div class="bg-white rounded-xl shadow-sm border border-gray-200 p-4"></div>

---

## 5.2 Decision Badge

<div class="inline-flex items-center px-4 py-2 rounded-full text-white bg-emerald-500 font-semibold shadow"></div>

---

## 5.3 Buttons

Primary:

<button class="px-4 py-2 rounded-lg bg-gradient-to-r from-teal-400 to-blue-600 text-white font-medium shadow hover:opacity-90 transition"></button>

Secondary:

<button class="px-4 py-2 rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-50 transition"></button>

Danger:

<button class="px-4 py-2 rounded-lg bg-red-500 text-white"></button>

---

## 5.4 Inputs

<textarea class="w-full border border-gray-300 rounded-lg p-3 focus:ring-2 focus:ring-teal-400 outline-none"></textarea>

---

# 6. MICROINTERACTIONS

## Required

### Copy Feedback
Small toast:

"Copied to clipboard"

### Loading

Subtle spinner:

animate-spin border-t-transparent

### Disabled Buttons

opacity-50 cursor-not-allowed

---

# 7. THREE PAGE FLOW

## Page 1 — Onboarding

Minimal explanation + Start button.

Visual:

Gradient header bar.

---

## Page 2 — Core

Two-column decision interface.

Decision badge always visible.

---

## Page 3 — Roadmap

Cards with:

• Multimodal
• Listening
• SISREG Integration

Tone: Evolution, not missing features.

---

# 8. TAILWIND CDN INTEGRATION

Add to <head>:

<script src="https://cdn.tailwindcss.com"></script>

Optional tokens:

<style>
:root {
  --brand-start:#2DD4BF;
  --brand-mid:#22C1C3;
  --brand-end:#2563EB;
}
</style>

No build step required.

---

# 9. PERFORMANCE

Tailwind CDN is acceptable because:

• small UI
• hackathon scope
• easy removal later

Optional improvement later:

Freeze CSS.

---

# 10. DO NOT

✘ Overanimate  
✘ Dark mode now  
✘ Heavy shadows  
✘ Full gradient backgrounds  
✘ Replace decision hierarchy

---

# 11. SUCCESS CRITERIA

UI must feel:

• Clean
• Medical
• Calm
• Reliable
• Modern
• Lightweight

If it looks like admin software → fail.

If it looks like health AI tool → success.

---

# 12. PRIORITY ORDER

Apply styling in this order:

1. Layout spacing
2. Decision badge prominence
3. Buttons
4. Cards
5. Gradient accents
6. Typography tuning
7. Microinteractions

---

END
