# 🛡️ AegisData-Core — Unified Enterprise AI Governance, Data Security & FinOps Umbrella Platform

[![CI Pipeline](https://github.com)](https://github.com)
![Python 3.11](https://shields.io)
![Docker Compose](https://shields.io)
![PostgreSQL 16](https://shields.io)
![Zero-Trust](https://shields.io)

🌐 **Language / Dil:** [🇬🇧 English](#-english-documentation) | [🇹🇷 Türkçe](#-türkçe-dokümantasyon)

🎥 **Live Architecture & Control Plane Walkthrough (75s Loom Demo):**
> **[▶ Watch the 75-Second Architecture & Unified Control Plane Demo on Loom](https://loom.com)**

---

## 🇬🇧 English Documentation

### 📌 Executive Overview

> **Core Value Proposition:** Instead of deploying and managing 6 separate data and AI automation tools across fragmented servers, **AegisData-Core** serves as a unified command center—running the entire suite on a single server with **65% lower infrastructure costs**, unified single-pane observability, and Zero-Trust defense against external threats.


**AegisData-Core** is a production-ready, multi-tenant **Enterprise Umbrella Architecture** that unifies **6 specialized SQL, Data Engineering, AI Security, and FinOps microservices** onto a single hardened server without modifying a single line of upstream repository code.

Instead of deploying 6 separate frontends, databases, and exposed ports—which wastes cloud RAM and expands the attack surface—**AegisData-Core** consolidates everything behind a **Zero-Trust Nginx Reverse Proxy**, an isolated internal Docker network (`aegis_internal`), schema-isolated **PostgreSQL 16** roles, shared **Redis 7** caching, and a single bilingual **Streamlit Control Plane**.

### 🏗️ End-to-End System Architecture

```mermaid
flowchart TB
    Client[🌐 Enterprise Client / AI Agent] -->|HTTP / WebSocket Port 80| GW[🛡️ Zero-Trust Nginx Gateway<br/>20 req/s Rate Limit + Security Headers]

    subgraph AegisInternal [🔒 aegis_internal Isolated Network - No Public Ports]
        GW -->|/| Portal[📊 Unified Control Plane<br/>Streamlit EN/TR Port 8501]

        GW -->|/api/autoheal/| S1[⚙️ AutoHeal Pipeline<br/>FastAPI :8000]
        GW -->|/api/schemaforge/| S2[🛠️ SchemaForge Agent<br/>FastAPI :8000]
        GW -->|/api/guardsql/| S3[🔒 GuardSQL Enterprise<br/>FastAPI :8000]
        GW -->|/api/agentgate/| S4[🚦 AgentGate MCP Tool<br/>FastAPI :8000]
        GW -->|/api/finops/| S5[💰 CloudToken FinOps<br/>FastAPI :8000]
        GW -->|/api/agent365/| S6[🛡️ Agent365 FinOps Shield<br/>FastAPI :8000]

        Portal & S1 & S2 & S3 & S4 & S5 & S6 --> Redis[(⚡ Redis 7 Cache<br/>Prefix Isolated)]
        Portal & S1 & S2 & S3 & S4 & S5 & S6 --> PG[(🗄️ PostgreSQL 16<br/>Multi-Tenant & Schema Isolated)]
    end
```

### 🧩 Integrated 6-Module Microservice Mesh

| # | Module | Repository | Gateway Route | Isolated DB Schema | Core Capability |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **AutoHeal Pipeline** | [Auto-Healing-Pipeline](https://github.com) | `/api/autoheal/` | `schema_autoheal` | Autonomous ETL self-healing with KVKK/GDPR PII redaction & Docker sandbox |
| **2** | **SchemaForge Agent** | [Shema-Forge](https://github.com) | `/api/schemaforge/` | `schema_schemaforge` | Legacy ERP schema profiling, PK/FK inference & semantic layer generator |
| **3** | **GuardSQL Enterprise** | [GuardSQL-Enterprise](https://github.com) | `/api/guardsql/` | `schema_guardsql` | AST-based AI-to-SQL firewall, column-level RBAC & hallucination blocker |
| **4** | **AgentGate MCP Tool** | [AgentGate-MCP-Tool](https://github.com) | `/api/agentgate/` | `schema_agentgate` | MCP security gateway, infinite loop circuit breaker & token guardrails |
| **5** | **CloudToken FinOps** | [CloudToken-FinOps-Optimizer](https://github.com) | `/api/finops/` | `schema_finops` | SQL AST cost rewriting & sub-15ms smart LLM model routing |
| **6** | **Agent365 FinOps** | [Agent-365-FinOps](https://github.com) | `/api/agent365/` | `schema_agent365` | Enterprise AI license inventory, zombie agent reclamation & auto-freeze |

### 🔒 Zero-Trust Security & FinOps Engineering Highlights

- **Single-Frontend RAM Optimization (~65% Savings):** Runs only lightweight FastAPI backends (`--workers 1`) inside `aegis_internal` and serves one unified Streamlit Control Plane, fitting the entire 6-product suite inside a single **2 vCPU / 4 GB RAM VPS**.
- **PostgreSQL Least-Privilege Isolation (`db/02_security_roles.sql`):** Each module authenticates with its own restricted PostgreSQL role (`role_autoheal`, `role_guardsql`, etc.) locked strictly to its own `schema_*` namespace.
- **Read-Only Container Hardening (`docker-compose.services.yml`):** Upstream repositories are mounted read-only (`:ro`) inside `read_only: true` containers with ephemeral `/tmp` `tmpfs` and `no-new-privileges:true`.

### 🚀 Quick Start & Git Submodule Setup
#### Option A: One-Click Automated Launcher (Auto-creates `.env` & Opens Browser)
- **Cross-Platform (Windows / macOS / Linux):**
  ```bash
  python scripts/launcher.py
  ```
- **Windows Standalone `.exe` Builder (Double-Click Execution):**
  ```powershell
  powershell -ExecutionPolicy Bypass -File scripts/build_exe.ps1
  # Double-click AegisData-Core.exe in the root folder
  ```

1. **Clone the umbrella repository and configure environment variables:**
   ```bash
   git clone https://github.com/lutfullahsa/AegisData-Core
   cd AegisData-Core
   cp .env.example .env
   ```

2. **Launch the Core Infrastructure & Unified Control Plane:**
   ```bash
   docker compose up -d --build
   ```
   - **Unified Control Plane (EN / TR):** `http://localhost`
   - **Gateway Health Endpoint:** `http://localhost/health`

3. **(Optional) Link & Launch All 6 Upstream Repositories via Git Submodules:**
   ```bash
   chmod +x scripts/link_submodules.sh
   ./scripts/link_submodules.sh
   docker compose -f docker-compose.yml -f docker-compose.services.yml up -d --build
   ```

4. **Run Automated Architecture & Security Verification Tests:**
   ```bash
   pip install -r requirements-dev.txt
   pytest -v
   ```
---

## 🇹🇷 Türkçe Dokümantasyon

### 📌 Yönetici Özeti

> **Temel Değer Önerisi:** 6 farklı veri ve yapay zeka otomasyon aracını ayrı ayrı kurup yönetmek yerine; hepsini tek sunucuda **%65 daha az sunucu maliyetiyle** çalıştıran, tek ekrandan izleyen ve dış saldırılara karşı zırhlayan ana komuta merkezi.


**AegisData-Core**, **6 ayrı SQL, Veri Mühendisliği, Yapay Zeka Güvenliği ve FinOps mikroservisini** mevcut depoların kaynak koduna tek bir satır bile dokunmadan tek bir güvenli sunucuda birleştiren, çok kiracılı (**Multi-Tenant**) kurumsal bir **Çatı Mimarisi (Umbrella Platform)** çözümüdür.

6 farklı arayüz, veritabanı ve dışa açık port çalıştırarak hem sunucu belleğini tüketmek hem de saldırı yüzeyini genişletmek yerine; tüm sistemi **Zero-Trust Nginx Ters Vekil Sunucusu (Reverse Proxy)**, dış dünyaya kapalı iç Docker ağı (`aegis_internal`), şema bazlı izole **PostgreSQL 16** rolleri, ortak **Redis 7** önbelleği ve tek bir çift dilli **Streamlit Kontrol Paneli** arkasında birleştirir.

### 🧩 Entegre Edilen 6 Modüllü Mikroservis Ağı

| # | Modül Adı | GitHub Deposu | Gateway Rotası | İzole DB Şeması | Temel Yetenek |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **AutoHeal Pipeline** | [Auto-Healing-Pipeline](https://github.com) | `/api/autoheal/` | `schema_autoheal` | KVKK/GDPR kişisel veri maskeleme ve izole Docker sandbox ile otonom ETL onarımı |
| **2** | **SchemaForge Agent** | [Shema-Forge](https://github.com) | `/api/schemaforge/` | `schema_schemaforge` | Dokümante edilmemiş ERP şema analizi, PK/FK çıkarımı ve semantik katman üretimi |
| **3** | **GuardSQL Enterprise** | [GuardSQL-Enterprise](https://github.com) | `/api/guardsql/` | `schema_guardsql` | AST tabanlı AI-to-SQL güvenlik duvarı, sütun seviyesi RBAC ve halüsinasyon engelleme |
| **4** | **AgentGate MCP Tool** | [AgentGate-MCP-Tool](https://github.com) | `/api/agentgate/` | `schema_agentgate` | MCP güvenlik ağ geçidi, sonsuz döngü devre kesici ve token bütçe koruyucu |
| **5** | **CloudToken FinOps** | [CloudToken-FinOps-Optimizer](https://github.com) | `/api/finops/` | `schema_finops` | SQL AST maliyet optimizasyonu ve 15 ms altı akıllı LLM model yönlendirici |
| **6** | **Agent365 FinOps** | [Agent-365-FinOps](https://github.com) | `/api/agent365/` | `schema_agent365` | Kurumsal AI lisans envanteri, atıl "zombi" ajan kurtarma ve otomatik bütçe dondurma |

### 🔒 Zero-Trust Siber Güvenlik ve FinOps Mühendislik Kazanımları

- **Tek Arayüz ile ~%65 RAM Tasarrufu:** Alt depolardaki 6 ayrı arayüz yerine `aegis_internal` ağında yalnızca hafif FastAPI sunucuları (`--workers 1`) çalıştırılır ve tüm yönetim tek bir kontrol panelinden sağlanır. Böylece tüm 6 ürün tek bir **2 vCPU / 4 GB RAM VPS** üzerinde sorunsuz çalışır.
- **PostgreSQL En Az Yetki İzolasyonu (`db/02_security_roles.sql`):** Her servis yalnızca kendi `schema_*` alanına yetkili özel bir veritabanı rolü (`role_autoheal`, `role_guardsql` vb.) ile bağlanır; hiçbir modül diğerinin verisine veya `core.tenants` tablosuna erişemez.
- **Salt-Okunur Konteyner Zırhı (`docker-compose.services.yml`):** Alt depolar konteynerlere salt-okunur (`:ro`) bağlanır; konteynerler `read_only: true`, geçici `/tmp` `tmpfs` ve `no-new-privileges:true` kurallarıyla çalışır.

### 🚀 Hızlı Kurulum ve Git Submodule Bağlantısı
#### Seçenek A: Tek Tıkla Otomatik Başlatıcı (`.env` Dosyasını Otomatik Oluşturur ve Tarayıcıyı Açar)
- **Tüm İşletim Sistemleri (Windows / macOS / Linux):**
  ```bash
  python scripts/launcher.py
  ```
- **Windows Bağımsız `.exe` Oluşturucu (Çift Tıklamayla Çalıştırma):**
  ```powershell
  powershell -ExecutionPolicy Bypass -File scripts/build_exe.ps1
  # Ana klasörde oluşan AegisData-Core.exe dosyasına çift tıklayın
  ```

1. **Çatı depoyu klonlayın ve ortam değişkenlerini oluşturun:**
   ```bash
   git clone https://github.com/lutfullahsa/AegisData-Core
   cd AegisData-Core
   cp .env.example .env
   ```

2. **Çekirdek Altyapıyı ve Birleşik Kontrol Panelini Başlatın:**
   ```bash
   docker compose up -d --build
   ```
   - **Birleşik Kontrol Paneli (EN / TR):** `http://localhost`
   - **Gateway Sağlık Kontrol Ucu:** `http://localhost/health`

3. **(İsteğe Bağlı) 6 Alt Depoyu Git Submodule Olarak Bağlayıp Çalıştırın:**
   ```bash
   chmod +x scripts/link_submodules.sh
   ./scripts/link_submodules.sh
   docker compose -f docker-compose.yml -f docker-compose.services.yml up -d --build
   ```

4. **Otomatik Mimari ve Güvenlik Doğrulama Testlerini Çalıştırın:**
   ```bash
   pip install -r requirements-dev.txt
   pytest -v
   ```

---

## 📄 License / Lisans

MIT License — Built for Enterprise AI Governance, Zero-Trust Data Security, and FinOps Automation.
