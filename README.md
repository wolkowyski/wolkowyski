<h1 align="center">Braian Wolkowyski</h1>

<p align="center">
  <b>Backend Developer · Information Systems Engineering student @ UTN FRRe</b><br>
  APIs, data pipelines, systems programming & applied AI — Resistencia, Chaco, Argentina 🇦🇷
</p>

<p align="center">
  <a href="https://wolkowyski.github.io/"><img src="https://img.shields.io/badge/Portfolio-2747A8?style=for-the-badge&logo=githubpages&logoColor=white" alt="Portfolio"></a>
  <a href="https://www.linkedin.com/in/wolkowyski/"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
  <a href="mailto:braianwolkowyski2005@gmail.com"><img src="https://img.shields.io/badge/Email-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email"></a>
</p>

---

### 👋 About me

I build backend systems — REST APIs, ingestion and scraping pipelines, LLM-powered workflows — and I like going down to the metal when a problem asks for it: NUMA topology, Bluetooth LE protocols, CPU scheduling.

- 🎓 3rd year of Information Systems Engineering at **UTN FRRe** — *Beca Manuel Belgrano* recipient
- ⚙️ **Backend AI Engineering Intern @ FlyRank AI** — completed the *AI Fluency* and *Backend AI Engineering* tracks: ingestion pipelines, LLM token-cost optimization, agentic workflows
- 🌱 Every course turns into a project, and every project ships with tests, docs and a way to run it
- 🔍 Interested in: low-latency API design, concurrency, parsers & automata, operating systems, relational modeling

> 🇦🇷 Native Spanish speaker — most of my university projects are documented in Spanish.

---

### 🚀 Featured projects

| Project | What it does | Stack |
|---|---|---|
| [**Monitor NUMA**](https://github.com/wolkowyski/numa-monitor) | Live RAM and CPU per NUMA node for Windows and Linux, including the memory-only nodes Task Manager hides. Answers *"is the NUMA option in my BIOS actually working?"*, with history charts, topology, CSV recording and a bilingual UI. **[⬇ Releases](https://github.com/wolkowyski/numa-monitor/releases/latest)** | Rust · egui · Win32 / Linux sysfs |
| [**OpenRGB · BLEDOM driver**](https://github.com/wolkowyski/OpenRGB_Custom) | OpenRGB fork with a native Bluetooth LE driver for ELK-BLEDOM LED strips: reverse-engineered protocol, built-in effects with speed control, auto-reconnect. Also fixes EVGA RTX 30 ARGB headers resetting to 1 LED. Tested on real hardware. **[⬇ Windows build](https://github.com/wolkowyski/OpenRGB_Custom/releases/latest)** | C++ · Qt 6 · WinRT BLE |
| [**Idempotency & Concurrency Demo**](https://github.com/wolkowyski/demo-idempotencia-concurrencia) | `Idempotency-Key` header (IETF draft) with request replay, plus pessimistic locking to prevent double bookings under concurrent requests. Verified against PostgreSQL in CI, with a visual request timeline. | Java 21 · Spring Boot · PostgreSQL · Docker |
| [**CompetitorWatch API**](https://github.com/wolkowyski/competitor-watch-api) | Competitor catalog ingestion & pricing API: signed, expiring JWTs, polite paginated scraping, disk cache and idempotent upserts into SQLite. 60 products in seconds, ~40 ms from cache. *FlyRank capstone.* | FastAPI · SQLite · PyJWT · pytest |
| [**KernelFlow**](https://github.com/wolkowyski/KernelFlow-SO-Grupo15) | OS simulator: MVT memory with Best-Fit and preemptive SRTF scheduling, checked step by step against a second reference simulator over 800 random batches. Linux & Windows builds. | Python · unittest |

---

### 🎓 University projects (UTN FRRe)

| Year | Course | Project | Highlights |
|---|---|---|---|
| 2026 | Desarrollo de Software | [Idempotency & Concurrency Demo](https://github.com/wolkowyski/demo-idempotencia-concurrencia) · [terminal version](https://github.com/wolkowyski/tp-investigacion-grupo2-ds) | Research assignment (topics 9 & 10): the same five cases as a Spring Boot API and as a step-by-step Python demo with real threads |
| 2026 | Desarrollo de Software | [Team TPI](https://github.com/FRRe-DS/2026-02-TPI) | Mobility platform built by the whole course; module M3 applies the idempotency and locking from the research demo |
| 2026 | Sistemas Operativos | [KernelFlow](https://github.com/wolkowyski/KernelFlow-SO-Grupo15) | MVT + Best-Fit + SRTF simulator, team of 7 |
| 2025 | Sintaxis y Semántica de los Lenguajes | [JSON lexer & parser](https://github.com/wolkowyski/TPI-SSL-2025) | PLY lexer, LALR parser, semantic validation and HTML translation, with a Tkinter GUI. Team lead |
| 2024 | Paradigmas de Programación | [La Conquista](https://github.com/wolkowyski/la-conquista-pharo) | Turn-based trivia & territory game in Pharo (Smalltalk), Morphic UI |
| 2023–2026 | Algoritmos y Estructuras de Datos | [Course archive](https://github.com/wolkowyski/algoritmos-y-estructuras-de-datos) · [Linked lists, step by step](https://github.com/wolkowyski/listas-enlazadas-paso-a-paso) | The full exercise guide solved, exams and labs in Pascal and C; an interactive linked-list visualizer. **[▶ Live demo](https://wolkowyski.github.io/listas-enlazadas-paso-a-paso/)** |

### 🧰 Other projects

| Project | What it does | Stack |
|---|---|---|
| [**Inventario Electromisiones**](https://github.com/wolkowyski/inventario-electromisiones) | PrestaShop catalog extractor with a Tkinter GUI, concurrent fetching, change tracking between runs and PDF/CSV export. | Python · Tkinter · BeautifulSoup |

---

### 🛠️ Tech stack

<p align="left">
  <a href="https://skillicons.dev">
    <img src="https://skillicons.dev/icons?i=python,fastapi,django,java,spring,rust,cpp,c,qt,js,html,css,postgres,sqlite,mysql,docker,githubactions,linux,bash,git&theme=dark" alt="Tech stack" />
  </a>
</p>

| | |
|---|---|
| **Languages** | Python, Java, Rust, C++, C, SQL, JavaScript, Bash · academic: Pascal, Smalltalk (Pharo) |
| **Backend** | FastAPI, Django, Spring Boot, REST, JWT, Pydantic, Flyway |
| **Data** | PostgreSQL, SQLite, MySQL, relational modeling, locking & isolation levels |
| **Systems & desktop** | Rust + egui, Qt 6, Tkinter, Bluetooth LE (WinRT GATT), Win32 / Linux sysfs |
| **Languages & compilers** | Lexers and LALR parsers with PLY, automata |
| **Testing & CI** | pytest, unittest, Node test scripts, bash + curl integration tests, GitHub Actions |
| **Infra & tools** | Linux, Docker Compose, Git, GitHub CLI, PyInstaller |
| **Applied AI** | MCP (Model Context Protocol), RAG, token/context-window optimization |
| **Frontend basics** | HTML, CSS (Flexbox, Grid), vanilla JS, SVG animation |

---

### 📜 Education & certifications

| | | |
|---|---|---|
| **Information Systems Engineering** (in progress, 3rd year) | UTN — Facultad Regional Resistencia | 2024 – present |
| **Backend AI Engineering** & **AI Fluency** tracks | FlyRank AI | 2026 |
| **Web Development** — Python, Django, SQL, OOP, functional programming (200 h) | Informatorio · Gobierno del Chaco | 2025 |
| **Introduction to Programming** — HTML, CSS, Git & GitHub (56 h) | Informatorio · Gobierno del Chaco | 2025 |
| **Yo puedo programar** (16 h) | Junior Achievement Argentina × Microsoft | 2023 |

---

<p align="center">
  <i>Open to backend opportunities — feel free to reach out.</i>
</p>
