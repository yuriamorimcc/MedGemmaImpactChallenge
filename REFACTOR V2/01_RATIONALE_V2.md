# SISREGINA — V2 Rationale

## Objective
Document the reasoning behind V2 adjustments ensuring alignment between product narrative, UX, architecture, and MedGemma integration.

## Core Principle
Rules define compliance.
MedGemma enables interpretation.

## Why LLM Is Central
Without MedGemma:
Rules detect literal presence.

With MedGemma:
System interprets clinical language and normalizes into structured regulatory format.

## Decision‑First UX
Healthcare flows revolve around decision outcomes, not diagnostics.

## Rewrite Must Be Full Restructure
Restructured output demonstrates systemic value rather than cosmetic assistance.

## Turbo Default ON
Hackathon requires visible MedGemma usage.
Offline is fallback resilience.

## Repair Pass Importance
LLM output is unreliable JSON.
Repair ensures:
- schema stability
- consistent keys
- pipeline safety

## Local Model Rationale
Local inference shows:
- privacy
- edge viability
- independence from cloud

Tunnel only exposes demo endpoint.

## Three‑Page UX Logic
Page 1 → Trust
Page 2 → Value
Page 3 → Vision
