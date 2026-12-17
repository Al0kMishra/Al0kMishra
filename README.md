<a href="https://github.com/Al0kMishra">
  <img src="assets/banner.svg" width="100%" alt="Alok Mishra — AI/ML and Backend Engineer. B.Tech CSE (AI & ML), UPES, 2027. Former Project Intern, IBM." />
</a>

<p align="center">
  <a href="https://www.linkedin.com/in/alok-mishra-451058256"><img src="https://img.shields.io/badge/LinkedIn-Alok%20Mishra-0b1220?style=flat-square&labelColor=1c2840" alt="LinkedIn" /></a>
  <a href="mailto:alokmishratechrelated@gmail.com"><img src="https://img.shields.io/badge/Email-alokmishratechrelated%40gmail.com-0b1220?style=flat-square&labelColor=1c2840" alt="Email" /></a>
  <a href="https://practicedesk-assignment.duckdns.org"><img src="https://img.shields.io/badge/Live%20demo-Practice%20Desk-4c8dff?style=flat-square&labelColor=1c2840" alt="Practice Desk live demo" /></a>
</p>

## About

I'm a final-year Computer Science student at UPES, Dehradun (B.Tech, specialising in AI & ML, graduating 2027). Most of my work sits where machine learning meets backend engineering. I build retrieval systems that cite their evidence, document pipelines that flag uncertain values instead of guessing them, and APIs that ship with tests, failure handling and a real deployment.

As a **Project Intern at IBM** I worked on financial transaction fraud detection: data preprocessing, feature engineering, handling heavy class imbalance, model evaluation, and serving the model behind an API.

I try to measure before I claim. My RAG project reports results from an independent judge with bootstrap confidence intervals, including the runs where the improvement was not significant.

## Featured projects

### [Practice Desk](https://github.com/Al0kMishra/practice-desk) · Document intelligence for accounting firms

[**Live demo**](https://practicedesk-assignment.duckdns.org) &nbsp;·&nbsp; [Source](https://github.com/Al0kMishra/practice-desk) &nbsp;·&nbsp; [System design](https://github.com/Al0kMishra/practice-desk/blob/main/HLD/HLD.md) &nbsp;·&nbsp; [Evaluation report](https://github.com/Al0kMishra/practice-desk/blob/main/docs/EVALUATION.md)

Accounting firms receive invoices, credit notes, GST registrations and long agreements, often as scans with handwriting. Keying them in by hand is slow, and tools that silently guess unreadable values create errors that are expensive to find later. Practice Desk is a multi-tenant web app that turns these documents into structured, page-anchored data and answers questions **only from cited evidence**.

- **Extraction that never guesses.** Consensus OCR (Tesseract + RapidOCR) with rotation and handwriting detection, tables rebuilt across pages, and totals reconciled against line items. Mismatches are reported and ambiguous text is marked `[unclear]` / `[illegible]`. Every value carries a page and bounding-box anchor.
- **Fault-tolerant processing.** Leased background jobs with heartbeats, bounded retries with backoff, idempotent stages, atomic index publishing, content-hash deduplication and fair scheduling across firms.
- **Evidence-cited Q&A.** Clause- and row-level retrieval over SQLite FTS5 (BM25 + re-ranking). Citations open the page with the source region highlighted, unsupported questions get an explicit "not found", and the answer cache is invalidated when the index changes.
- **Security by default.** Firm and client isolation enforced on every request, scrypt password hashing, hashed HttpOnly sessions, CSRF tokens and login rate limiting.

**Verified:** 18/18 live evaluation checks · 50/50 endpoint checks covering all 31 API operations · 30-test pytest suite · deployed on Oracle Cloud with Docker Compose and Caddy (HTTPS) · HLD and LLD design documents

`Python` `FastAPI` `React` `TypeScript` `SQLite FTS5` `Tesseract` `RapidOCR` `ONNX Runtime` `pdfplumber` `Docker` `Caddy`

<a href="https://github.com/Al0kMishra/practice-desk"><img src="https://raw.githubusercontent.com/Al0kMishra/practice-desk/main/docs/screenshots/06_citation_highlight_p13.png" width="100%" alt="Practice Desk: an answer's citation opens page 13 of a 24-page agreement with the source clause highlighted" /></a>

---

### [Self-Improving RAG for Scientific Research](https://github.com/Al0kMishra/self-improving-rag-for-scientific-research) · Retrieval that learns from its own evaluations

[Source](https://github.com/Al0kMishra/self-improving-rag-for-scientific-research) &nbsp;·&nbsp; [Audited experiment report](https://github.com/Al0kMishra/self-improving-rag-for-scientific-research/blob/main/evaluation/results/audited-run-v2/report.md)

Most RAG pipelines rank evidence the same way forever and rarely check whether their answers are grounded. This system answers AI/ML research questions from live arXiv papers, cites every claim to the exact chunk it came from, scores its own answers, and uses those scores together with user feedback to change how it ranks evidence. A baseline RAG runs alongside it so the effect can be measured.

- **Adaptive ranking.** Evidence is scored as α·semantic + β·recency + γ·feedback. The weights move with each self-evaluation and each 👍/👎, and every change is logged with its reason.
- **Learned ranker with a promotion gate.** A logistic ranker is trained with inverse-propensity weighting and query-grouped cross-validation. It replaces the incumbent only when the bootstrap lower bound on its nDCG gain is positive, and it can be rolled back.
- **Separated LLM roles.** A writer, a learning judge, and an independent audit judge whose scores never feed back into training. Anthropic and any OpenAI-compatible provider are supported, and held-out questions are excluded from every learning signal.
- **Ingestion.** arXiv API with an OpenAlex + arXiv OAI-PMH fallback, PyMuPDF parsing, and FastEmbed (ONNX) embeddings stored in ChromaDB.

**Verified:** on 11 held-out paraphrased questions scored by the independent audit judge, the overall score went from 0.784 to 0.814 and retrieval precision from 0.523 to 0.625. Both 95% bootstrap intervals include zero, and the report says so · 170+ automated tests · GitHub Actions CI (pytest, frontend build, conventional-commit checks)

`Python` `FastAPI` `SQLAlchemy` `ChromaDB` `FastEmbed` `PyMuPDF` `Anthropic API` `React` `Docker` `GitHub Actions`

---

### [MeetMind](https://github.com/Al0kMishra/MeetMind) · Live meeting intelligence

Action items and decisions get lost in meetings, and hand-written minutes are incomplete. MeetMind captures microphone audio and transcribes it as the meeting happens. It labels who said what, then extracts action items (with priority), decisions and open questions into a summary and a downloadable PDF report.

- Speech-to-text with **faster-whisper**, speaker diarization with **pyannote.audio**, and a merger that aligns transcript segments with speaker turns.
- Periodic LLM extraction through **Groq (Llama 3.3 70B)**, with OpenAI and Anthropic as swappable providers.
- FastAPI backend streaming live updates to the browser over **WebSockets**, plus SQLite meeting history with search and ReportLab PDF reports.

`Python` `faster-whisper` `pyannote.audio` `Groq` `FastAPI` `WebSockets` `SQLite` `ReportLab`

---

### [LLM Chat Gateway](https://github.com/Al0kMishra/lyftr-chatbot) · Key failover, caching and cost telemetry

A chatbot built on a single API key stops working as soon as that key is rate-limited, and repeated prompts waste money. This React + FastAPI app routes every request through LiteLLM with an ordered key pool and a response cache. Each reply shows its source, model, latency and token usage.

- Fails over on 429, quota, 5xx, auth or timeout errors without retrying a failing key. Returns 503 only when every key is exhausted.
- Writes chat history to SQLite (WAL) in a single transaction after a successful reply, so failed requests never leave partial history. Credentials are never logged or returned.
- A failure-injection header and UI switch make failover demonstrable. The backend container drops to a non-root user, the frontend image reads its API URL at runtime, and the pytest suite runs without network access.

`Python` `FastAPI` `LiteLLM` `React` `Vite` `SQLite` `Docker` `pytest`

---

### [Farmer Decision Support System](https://github.com/Al0kMishra/Farmer-Decision-Support-System) · Crop yield, risk and fertiliser recommendations

Crop and fertiliser decisions often rest on rules of thumb. This project predicts crop yield, classifies yield risk (high / medium / low) from crop, season, state, area, rainfall and inputs, and recommends a fertiliser by matching a soil's NPK deficit to fertiliser compositions with cosine similarity.

**Verified ([results.json](https://github.com/Al0kMishra/Farmer-Decision-Support-System/blob/main/Farmer-Decision-Support-System/outputs/results.json)):** yield R² 0.968 on log scale (3-fold CV 0.960 ± 0.003) · risk classifier 89.0% test accuracy vs 68.6% for a per-crop majority baseline (+20.4 points) · predictions made with ≥ 0.9 confidence (46% of the test set) are 98.3% accurate

`Python` `scikit-learn` `pandas` `NumPy` `Matplotlib`

---

**Also on GitHub**

- [DSA](https://github.com/Al0kMishra/DSA): 70+ LeetCode solutions in Java and data structures in C
- [Deep-Learning-Lab](https://github.com/Al0kMishra/Deep-Learning-Lab): CNNs, autoencoders and image segmentation in PyTorch and TensorFlow
- [MediCare](https://github.com/Al0kMishra/medicare-clinic): clinic management with FastAPI, SQLAlchemy and a live patient queue

## Experience

**IBM** · Project Intern &nbsp;<sub>2026 · 2 months</sub>  
Financial transaction fraud detection with machine learning: data preprocessing, feature engineering, class-imbalance handling, model evaluation and API-based model deployment.

**Satguru Superfoods** · Website Developer  
Developed the company website and managed its database, data analysis and records.

**Pregrad** · PR & Marketing Intern &nbsp;<sub>4 months</sub>  
Lead generation, communication and student outreach.

**University of Petroleum and Energy Studies (UPES), Dehradun**  
B.Tech, Computer Science and Engineering, specialisation in Artificial Intelligence & Machine Learning · expected 2027

## Technical skills

**Languages**  
![Python](https://img.shields.io/badge/Python-0b1220?style=flat-square&logo=python&logoColor=white) ![TypeScript](https://img.shields.io/badge/TypeScript-0b1220?style=flat-square&logo=typescript&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-0b1220?style=flat-square&logo=javascript&logoColor=white) ![Java](https://img.shields.io/badge/Java-0b1220?style=flat-square&logo=openjdk&logoColor=white) ![C](https://img.shields.io/badge/C-0b1220?style=flat-square&logo=c&logoColor=white) ![SQL](https://img.shields.io/badge/SQL-0b1220?style=flat-square&logo=sqlite&logoColor=white)

**AI & machine learning**  
![scikit-learn](https://img.shields.io/badge/scikit--learn-0b1220?style=flat-square&logo=scikitlearn&logoColor=white) ![PyTorch](https://img.shields.io/badge/PyTorch-0b1220?style=flat-square&logo=pytorch&logoColor=white) ![TensorFlow](https://img.shields.io/badge/TensorFlow-0b1220?style=flat-square&logo=tensorflow&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-0b1220?style=flat-square&logo=pandas&logoColor=white) ![NumPy](https://img.shields.io/badge/NumPy-0b1220?style=flat-square&logo=numpy&logoColor=white) ![OpenCV](https://img.shields.io/badge/OpenCV-0b1220?style=flat-square&logo=opencv&logoColor=white)  
Ensemble models, class imbalance, cross-validation and baselines, CNNs, transfer learning, autoencoders, learning-to-rank, OCR

**Generative AI & LLMs**  
![Anthropic](https://img.shields.io/badge/Anthropic%20API-0b1220?style=flat-square&logo=anthropic&logoColor=white) ![Hugging Face](https://img.shields.io/badge/Hugging%20Face-0b1220?style=flat-square&logo=huggingface&logoColor=white) ![ONNX](https://img.shields.io/badge/ONNX%20Runtime-0b1220?style=flat-square&logo=onnx&logoColor=white)  
RAG, ChromaDB, FastEmbed, LiteLLM, Groq, OpenAI-compatible APIs, LLM-as-judge evaluation, citation grounding, Whisper, pyannote

**Backend**  
![FastAPI](https://img.shields.io/badge/FastAPI-0b1220?style=flat-square&logo=fastapi&logoColor=white) ![Pydantic](https://img.shields.io/badge/Pydantic-0b1220?style=flat-square&logo=pydantic&logoColor=white) ![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-0b1220?style=flat-square&logo=sqlalchemy&logoColor=white)  
REST APIs, WebSockets, background job queues, multi-tenant authorisation, session auth and CSRF

**Frontend**  
![React](https://img.shields.io/badge/React-0b1220?style=flat-square&logo=react&logoColor=white) ![Vite](https://img.shields.io/badge/Vite-0b1220?style=flat-square&logo=vite&logoColor=white) ![HTML5](https://img.shields.io/badge/HTML5-0b1220?style=flat-square&logo=html5&logoColor=white) ![CSS](https://img.shields.io/badge/CSS-0b1220?style=flat-square&logo=css&logoColor=white)

**Databases**  
![SQLite](https://img.shields.io/badge/SQLite-0b1220?style=flat-square&logo=sqlite&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-0b1220?style=flat-square&logo=mysql&logoColor=white)  
SQLite FTS5 full-text search, ChromaDB vector store

**Cloud & DevOps**  
![Docker](https://img.shields.io/badge/Docker-0b1220?style=flat-square&logo=docker&logoColor=white) ![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-0b1220?style=flat-square&logo=githubactions&logoColor=white) ![Caddy](https://img.shields.io/badge/Caddy-0b1220?style=flat-square&logo=caddy&logoColor=white) ![Nginx](https://img.shields.io/badge/Nginx-0b1220?style=flat-square&logo=nginx&logoColor=white)  
Docker Compose, Oracle Cloud VM deployment, HTTPS reverse proxy

**Developer tools**  
![Git](https://img.shields.io/badge/Git-0b1220?style=flat-square&logo=git&logoColor=white) ![pytest](https://img.shields.io/badge/pytest-0b1220?style=flat-square&logo=pytest&logoColor=white) ![Linux](https://img.shields.io/badge/Linux-0b1220?style=flat-square&logo=linux&logoColor=white) ![Bash](https://img.shields.io/badge/Bash-0b1220?style=flat-square&logo=gnubash&logoColor=white) ![Jupyter](https://img.shields.io/badge/Jupyter-0b1220?style=flat-square&logo=jupyter&logoColor=white)

## Current focus

- **Document AI.** OCR consensus, layout-aware extraction and evidence-cited retrieval over messy real-world documents (Practice Desk).
- **Evaluating LLM systems rigorously.** Independent judges, held-out sets and confidence intervals rather than single headline numbers (Self-Improving RAG).
- **Reliable LLM infrastructure.** Provider failover, caching, and latency and cost telemetry for LLM-backed services.
- **Exploring next:** agentic workflows, meaning tool-using LLM agents built with the same evaluation discipline.

## GitHub analytics

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/generated/stats-dark.svg" />
    <img src="assets/generated/stats-light.svg" width="49%" alt="GitHub activity: contributions, commits, pull requests, streaks and public repositories" />
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/generated/languages-dark.svg" />
    <img src="assets/generated/languages-light.svg" width="49%" alt="Most-used languages across public repositories" />
  </picture>
</p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/generated/activity-dark.svg" />
  <img src="assets/generated/activity-light.svg" width="100%" alt="Contribution heatmap for the last year" />
</picture>

Rendered daily from the GitHub API by [a workflow in this repository](scripts/generate_stats.py), with no third-party widgets.

## Connect

<p>
  <a href="https://www.linkedin.com/in/alok-mishra-451058256"><img src="https://img.shields.io/badge/LinkedIn-0b1220?style=for-the-badge" alt="LinkedIn" /></a>
  <a href="mailto:alokmishratechrelated@gmail.com"><img src="https://img.shields.io/badge/Email-0b1220?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" /></a>
  <a href="https://github.com/Al0kMishra"><img src="https://img.shields.io/badge/GitHub-0b1220?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" /></a>
</p>

Open to internships and graduate roles in AI/ML engineering, backend and full-stack development. Off the keyboard: cricket and good coffee.
