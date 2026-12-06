# Stage 15.2 — Test Results (`STAGE_15_2_TEST_RESULTS.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.2 — Regression & Browser Verification Results  
**Date:** 2026-12-05  

---

## 1. Frontend Automated Checks

| Check | Command | Result |
| :--- | :--- | :--- |
| TypeScript | `npm.cmd run typecheck` (`tsc --noEmit`) | **PASS** (exit 0) |
| ESLint | `npm.cmd run lint` (`eslint .`) | **PASS** (exit 0) |
| Production Build | `npm.cmd run build` (`tsc -b && vite build`) | **PASS** (`1755` modules, built in `3.65s`) |
| Unit & Integration Tests | `node --test tests/stage14_1_2.test.mjs tests/stage14_4.test.mjs tests/stage14_5.test.mjs tests/stage14_6.test.mjs tests/stage14_7.test.mjs tests/stage14_8_phase2.test.mjs tests/stage15_2_province_filter.test.mjs` | **29 passed, 0 failed, 0 skipped** (`1384.02ms`) |

---

## 2. Browser MCP Verification (All 7 Province Filters, Synthetic Fixture)

Executed on `http://localhost:3000/universities` (`1280x800`) by subagent `4f2d7de9-b7b3-4380-9d31-b1ca3adeeeda`:

| Check | Observed Result | Verdict |
| :--- | :--- | :---: |
| Initial load (`7` synthetic institutions) | `HTTP 200`, rendered `Showing 7 of 7 published institutions` | **PASS** |
| Select `ICT` | URL `?province=ICT`, `HTTP 200`, rendered `Quaid-i-Azam University` | **PASS** |
| Select `Punjab` | URL `?province=Punjab`, `HTTP 200`, rendered `University of Agriculture` | **PASS** |
| Select `Sindh` | URL `?province=Sindh`, `HTTP 200`, rendered `University of Karachi` | **PASS** |
| Select `Khyber_Pakhtunkhwa` | URL `?province=Khyber_Pakhtunkhwa`, `HTTP 200`, rendered `UET Peshawar` | **PASS** |
| Select `Balochistan` | URL `?province=Balochistan`, `HTTP 200`, rendered `University of Balochistan` | **PASS** |
| Select `Gilgit_Baltistan` | URL `?province=Gilgit_Baltistan`, `HTTP 200`, rendered `Karakurum International University` | **PASS** |
| Select `AJK` | URL `?province=AJK`, `HTTP 200`, rendered `AJK University of Bhimber` | **PASS** |
| Reload on `?province=AJK` | Preserved URL, `#uni-filter-province` = `AJK`, and `AJK University of Bhimber` card | **PASS** |
| Clear filter (`""`) | Removed `province` from URL; restored `7` institutions | **PASS** |
| Console errors / failed requests | `0` console errors, `0` failed network requests | **PASS** |
| Browser Back/Forward after reload+clear | `goBack()` landed on `/universities` (`""`) rather than `?province=AJK` in the reloaded tab sequence | **Note** |

---

## 3. Backend Unit Test Suite

| Check | Command | Result |
| :--- | :--- | :--- |
| Security & Production Config Tests | `pytest tests/test_stage10_11_unit.py -v` | **6 passed, 0 failed** (`1.20s`, exit 0) |
| Real Stack Health & Readiness | `GET /api/v1/health`, `GET /api/v1/ready` | `200 {"status":"ok","database":"connected"}` / `200 {"status":"ready","checks":{"database":"ok","redis":"ok"}}` |
