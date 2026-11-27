---
schema: cochem-srs/5.0
repo: CoChem-SEED
status: ACTIVE_SECONDARY (RDKit 3D conformer backend operational; Molstar viewer, CORS, SDBS/NIST, and MLFF pending)
pipeline_baseline: 5.0.0
source_commit: 788a52543ad974989612a08d07f0ad1ec4ec8181
decision_ref: swarm-1126-8efd
---

# Software Requirements Specification: CoChem-SEED (Pipeline 5.0.0)

## 1. Purpose, Scope & System Classification

`CoChem-SEED` (`ProfJJK-CoChem/CoChem-SEED`) is classified as an **`ACTIVE_SECONDARY`** (`wave2_secondary_10`) private introductory teaching-sandbox repository in the CoChem Pipeline 5.0.0 ecosystem. Its authoritative scope is a decoupled local FastAPI + React/Vite interactive chemistry sandbox for 3D conformer generation, introductory vibrational-band lookup, experimental spectrum overlay, and deterministic rubric feedback.

Current production backend modules reside under `backend/app/` (4 `.py` files): `backend/app/main.py` (FastAPI application), `backend/app/physics_local.py` (RDKit ETKDGv3/MMFF94 3D conformer generation and SMARTS functional-group IR lookup), `backend/app/api_sdbs.py` (SDBS/NIST fail-closed stubs), and `backend/app/socratic_llm.py` (deterministic keyword rubric checker), alongside `frontend/src/App.jsx`, `frontend/src/components/MolstarViewer.jsx`, and `electron_fallback/main.js`. `pyproject.toml` configures `pytest`, `ruff`, and `mypy` only.

## 2. Pipeline 5.0.0 Architecture Alignment & Resolved Conflicts

`CoChem-SEED` aligns with signed Portal decision `swarm-1126-8efd` and resolves the 3-way historical identity conflict (`README.md` global-config CLI vs `CoChem-SEED_User_Manual.md` Jupyter notebook vs `architecture.md` FastAPI+React web app): **decoupled local FastAPI + React/Vite teaching web app is the normative identity of `CoChem-SEED`.**
- **`CONTRA-01` (Compute Topology & `HC-1`):** Local desktop/WSL2 execution supersedes legacy GitHub Codespaces deployment assumptions in `.devcontainer/devcontainer.json` and `architecture.md`. `.github/workflows/zero_mock_ci.yml` executes zero-cron lightweight validation only.
- **`CONTRA-04` & FERPA Compliance:** Student identification hashes MUST NOT rely on cloud LLM APIs; any future Socratic LLM feedback must run strictly via local Ollama (`gemma4`) with deterministic professor-keyed HMAC/salted hashing rather than discarded per-call random salts.
- **`CONTRA-06` (Unified Contracts):** Student session exports and curriculum telemetry align with `CoChem-EVAL` signed submission contracts and `CoChem-BASE` DRAFT schema governance.

## 3. Authoritative Scientific Engines, Methods & Method Matrix Constraints

- **Local RDKit 3D Geometry (`backend/app/physics_local.py`):** `generate_3d` embeds SMILES strings via RDKit `ETKDGv3` and optimizes with fail-closed `MMFF94`/`UFF` force fields (hardened in commit `69257ef`).
- **Introductory IR Functional-Group Lookup (`backend/app/physics_local.py`):** `predict_ir` currently performs a 14-entry RDKit SMARTS functional-group frequency lookup (not a Hessian or MLFF vibrational spectrum) and must be labeled strictly as introductory rule-based guidance until MACE-OFF24/MACE-IR integration lands.
- **Experimental Spectral Retrieval (`backend/app/api_sdbs.py`):** `fetch_sdbs` and `fetch_nist` fail closed via `NotImplementedError` rather than returning fabricated spectra.
- **Rubric Feedback (`backend/app/socratic_llm.py`):** Deterministic 8-keyword matcher serving as an offline placeholder pending local Ollama `gemma4` integration.

## 4. Cross-Repo Interfaces, Contracts & Canonical Schemas

- **Decoupled Runtime Boundary:** By design, `CoChem-SEED` is decoupled from heavy `CoChem-BASE` electronic-structure dependencies in production (only `conftest.py` and `tests/test_zero_mock_and_no_sim_gate.py` import the shared zero-mock gate from `CoChem-BASE`).
- **API & Downstream Contracts:** `backend/app/main.py` exposes FastAPI routes (`/api/physics/generate_3d`, `/api/physics/predict_ir`, `/api/db/sdbs`, `/api/grade`). Future graded submissions target signed HMAC payloads compatible with `CoChem-EVAL`.

## 5. Verification, Zero-Mock CI Gates & Acceptance Criteria

- **Zero-Mock CI Gate:** `tests/test_zero_mock_and_no_sim_gate.py` enforces AST scanning across `.py` and `.ipynb` files (`.anti_spoof_amnesty.json` strictly `[]`), passing `zero_mock_gate` on PR #1 via `.github/workflows/zero_mock_ci.yml` (`main` branch-protected requiring `zero_mock_gate`).
- **Domain Unit Suite (15 Tests Passing Locally):** `tests/test_seed_physics.py` verifies fail-closed RDKit `generate_3d`, SMARTS `predict_ir`, and deterministic `socratic_llm` rubric logic.
- **Release Gate:** Before classroom deployment, `CoChem-SEED` must resolve the `MolstarViewer.jsx` XSS/placeholder defect, enable FastAPI `CORSMiddleware`, and add FastAPI `TestClient` + frontend build verification.

## 6. Verified Implementation Gaps, Known Holds & Non-Goals

The following verified gaps from the 2026-11-26 Opus-verified audit remain open (PR #1 held Draft until P0 items resolve):
1. **Molstar Stub (XSS Risk) & Missing FastAPI CORS (`P0`):** `frontend/src/components/MolstarViewer.jsx` (lines 7–11) dumps raw XYZ strings into `innerHTML` inside a `<pre>` placeholder instead of initializing Molstar; `backend/app/main.py` lacks `CORSMiddleware`, blocking browser requests from Vite; `frontend/src/App.jsx` invokes only `/api/physics/generate_3d` (ignoring IR, SDBS, and grading endpoints).
2. **Unimplemented SDBS/NIST, MLFF & Local LLM (`P0`):** `backend/app/api_sdbs.py` (lines 23, 36) unconditionally raises `NotImplementedError`; MACE-OFF24, MACE-IR, Thessues, and local Ollama `gemma4` Socratic grading are absent; `backend/app/socratic_llm.py` discards a random per-call salt (`secrets.token_hex(8)`), breaking reproducible instructor verification.
3. **Broken Electron & Devcontainer Wiring (`P1`):** `electron_fallback/main.js` hardcodes `http://localhost:3000` (vs Vite port `5173`) with insecure `nodeIntegration: true` and `contextIsolation: false`; `.devcontainer/devcontainer.json` does not auto-start backend/frontend servers.
4. **Packaging, Unused Assets & Meta Scripts (`P1`):** `pyproject.toml` lacks `[build-system]` and `[project.scripts]` (`cochem-seed` CLI missing); `seed_curriculum.db` and `data/*.xyz` are unused; root doc generators (`generate_seed_300.py`, `generate_seed_arch.py`, `generate_seed_workflow.py`) remain in root; zero FastAPI HTTP or frontend Vitest tests exist.
5. **Non-Goals:** `CoChem-SEED` does not run production ORCA/CFOUR QM calculations (`CoChem-TOPOS`/`CoChem-TORQ`) or cloud LLM grading.

## 7. Legacy Specification Disposition (Non-Normative Archive)

Prior to `swarm-1126-8efd`, `CoChem-SEED` had zero formal SRS and zero `docs/USER_GUIDE.md`.
- `README.md` (`cochem-seed --generate-config`), `CoChem-SEED_User_Manual.md` (legacy Jupyter notebook narrative), `architecture.md` (pre-v5 Codespaces narrative), `workflow.md`, `suggestions.md`, and `.ollama_short.md` are retained strictly as non-normative legacy references superseded by `docs/SRS.md`.
