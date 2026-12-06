# Stage 17.2 — Career Guidance Product Specification (`STAGE_17_2_CAREER_GUIDANCE_PRODUCT_SPEC.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17.2 — Career Guidance & Personalized University Recommendation Architecture  
**Date:** 2026-12-05  

---

## 1. Product Purpose

Career Guidance transforms UniGuide Pakistan from a passive directory into a **structured, deterministic, evidence-based academic decision assistant** for Pakistani students (primarily Intermediate / HSSC / A-Level / DAE students).

It is **not** an open-ended chatbot, an admission-probability predictor, or a university ranking generator. Every recommendation must be:
- Grounded in real institutional, campus, program offering, eligibility rule, and admission cycle records.
- Reproducible for the same student profile and dataset snapshot.
- Transparent about met, unmet, and unverified requirements.

---

## 2. Core User Outcomes

Students using Career Guidance can:
1. Enter their qualification, subject group, marks (or awaiting-result status), desired degree, location/sector preferences, and optional entry-test details.
2. Receive **up to 3** suitable university/program recommendations (or 1–2 if fewer are evidence-supported, or 0 with an honest explanation).
3. See **"Why this university matches your profile"** and **"What you should verify before applying"** on every card.
4. Launch directly into the **3-University Comparison Matrix** (`/compare?institutions=...`), **University Profile**, **Program Details**, or **Admissions**.

---

## 3. Non-Goals & Guardrails

- **No admission guarantees:** Minimum eligibility allows application; final admission depends on competitive merit lists.
- **No fabricated recommendations:** Never invent offerings, campuses, subject rules, or cutoffs.
- **No silent draft exposure:** Production mode strictly uses `published_*` views; `development` preview mode clearly labels draft/unverified data.
- **No mandatory account:** Students explore Career Guidance anonymously without registration or permanent storage of academic records.
