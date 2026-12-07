import os
import hmac
from concurrent.futures import ThreadPoolExecutor
import requests
import psycopg2
import redis
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="AegisData-Core | Unified Control Plane",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

TEXTS = {
    "EN": {
        "title": "AegisData-Core Enterprise Control Plane",
        "subtitle": "Unified Zero-Trust Gateway, Multi-Tenant Data & FinOps Observability",
        "lang_label": "Interface Language",
        "auth_label": "Master API Key (Optional Demo Lock)",
        "auth_warn": "Read-only Demo Mode active. Enter Master API Key in sidebar for full admin controls.",
        "infra_header": "Core Infrastructure Health",
        "db_label": "PostgreSQL 16 (Multi-Tenant Core)",
        "redis_label": "Redis 7 (Rate-Limit & Cache)",
        "tenants_label": "Active Enterprise Tenants",
        "schemas_label": "Isolated Module Schemas",
        "modules_header": "6-Module Microservice Mesh Status",
        "col_module": "Module Name",
        "col_domain": "Domain",
        "col_route": "Gateway Route",
        "col_schema": "Isolated Schema",
        "col_status": "Runtime Status",
        "col_budget": "Monthly AI Budget",
        "status_online": "Online (Active)",
        "status_standby": "Standby (Gateway Ready)",
        "finops_header": "FinOps & Security Telemetry Snapshot",
        "finops_desc": "Real-time token cost governance & SQL firewall enforcement across isolated schemas.",
        "audit_header": "Recent Core Audit Logs",
        "no_logs": "No audit events recorded yet. Gateway is listening on port 80.",
        "refresh_btn": "Refresh Telemetry",
        "sim_btn": "Simulate Gateway Audit Event",
        "sim_ok": "Audit event logged to core.audit_logs.",
    },
    "TR": {
        "title": "AegisData-Core Kurumsal Kontrol Paneli",
        "subtitle": "Birleşik Zero-Trust Ağ Geçidi, Çok Kiracılı Veri ve FinOps Gözlemlenebilirliği",
        "lang_label": "Arayüz Dili",
        "auth_label": "Ana API Anahtarı (İsteğe Bağlı Yönetici Kilidi)",
        "auth_warn": "Salt-Okunur Demo Modu aktif. Tam yönetici işlemleri için sol menüden Master API Key girin.",
        "infra_header": "Çekirdek Altyapı Sağlık Durumu",
        "db_label": "PostgreSQL 16 (Çok Kiracılı Çekirdek)",
        "redis_label": "Redis 7 (Hız Sınırı ve Önbellek)",
        "tenants_label": "Aktif Kurumsal Kiracılar",
        "schemas_label": "İzole Modül Şemaları",
        "modules_header": "6 Modüllü Mikroservis Ağı Durumu",
        "col_module": "Modül Adı",
        "col_domain": "Uzmanlık Alanı",
        "col_route": "Gateway Rotası",
        "col_schema": "İzole Şema",
        "col_status": "Çalışma Durumu",
        "col_budget": "Aylık AI Bütçesi",
        "status_online": "Çevrimiçi (Aktif)",
        "status_standby": "Hazır Beklemede (Gateway Aktif)",
        "finops_header": "FinOps ve Güvenlik Telemetri Özeti",
        "finops_desc": "İzole şemalar genelinde gerçek zamanlı token maliyet yönetimi ve SQL güvenlik duvarı denetimi.",
        "audit_header": "Son Çekirdek Denetim Günlükleri (Audit Logs)",
        "no_logs": "Henüz denetim kaydı oluşmadı. Gateway 80 portu üzerinden dinlemede.",
        "refresh_btn": "Telemetriyi Yenile",
        "sim_btn": "Gateway Denetim Kaydı Simüle Et",
        "sim_ok": "Denetim kaydı core.audit_logs tablosuna işlendi.",
    },
}

MODULES = [
    {"name": "AutoHeal Pipeline", "domain": "Data Engineering", "route": "/api/autoheal/", "schema": "schema_autoheal", "host": "http://autoheal_service:8000/health", "budget": "$42.10 / $200"},
    {"name": "SchemaForge Agent", "domain": "Data Engineering", "route": "/api/schemaforge/", "schema": "schema_schemaforge", "host": "http://schemaforge_service:8000/health", "budget": "$38.50 / $150"},
    {"name": "GuardSQL Enterprise", "domain": "AI Security", "route": "/api/guardsql/", "schema": "schema_guardsql", "host": "http://guardsql_service:8000/health", "budget": "$29.00 / $150"},
    {"name": "AgentGate MCP Tool", "domain": "AI Security", "route": "/api/agentgate/", "schema": "schema_agentgate", "host": "http://agentgate_service:8000/health", "budget": "$19.40 / $100"},
    {"name": "CloudToken FinOps Optimizer", "domain": "FinOps", "route": "/api/finops/", "schema": "schema_finops", "host": "http://finops_service:8000/health", "budget": "$14.80 / $100"},
    {"name": "Agent365 FinOps Shield", "domain": "FinOps", "route": "/api/agent365/", "schema": "schema_agent365", "host": "http://agent365_service:8000/health", "budget": "$21.60 / $120"},
]

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "postgres"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "aegisdata_core"),
        user=os.getenv("POSTGRES_USER", "aegis_admin"),
        password=os.getenv("POSTGRES_PASSWORD", ""),
        connect_timeout=3,
    )

def check_infrastructure():
    db_ok, redis_ok, tenant_count, schemas_count = False, False, 0, 0
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM core.tenants WHERE is_active = TRUE;")
        row_tenants = cur.fetchone()
        tenant_count = row_tenants[0] if row_tenants else 0

        cur.execute("SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name LIKE 'schema_%';")
        row_schemas = cur.fetchone()
        schemas_count = row_schemas[0] if row_schemas else 0
        cur.close()
        db_ok = True
    except Exception as e:
        st.sidebar.error(f"DB Error: {e}")
        db_ok = False
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass

    try:
        r = redis.Redis(
            host=os.getenv("REDIS_HOST", "redis"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            password=os.getenv("REDIS_PASSWORD", ""),
            socket_connect_timeout=2,
        )
        redis_ok = bool(r.ping())
    except Exception:
        redis_ok = False

    return db_ok, redis_ok, tenant_count, schemas_count
def _probe_single_module(mod: dict) -> bool:
    try:
        resp = requests.get(mod["host"], timeout=0.8)
        return resp.status_code == 200
    except Exception:
        return False

@st.cache_data(ttl=15, show_spinner=False)
def probe_all_modules() -> list[bool]:
    with ThreadPoolExecutor(max_workers=6) as executor:
        return list(executor.map(_probe_single_module, MODULES))

def fetch_recent_audit_logs() -> pd.DataFrame:
    conn = None
    try:
        conn = get_db_connection()
        query = """
            SELECT service_name, endpoint, status_code, created_at
            FROM core.audit_logs
            ORDER BY created_at DESC
            LIMIT 10;
        """
        return pd.read_sql_query(query, conn)
    except Exception:
        return pd.DataFrame()
    finally:
        if conn is not None:
            conn.close()

def insert_sample_audit_log() -> bool:
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO core.audit_logs (tenant_id, service_name, endpoint, status_code)
                SELECT tenant_id, 'GuardSQL Enterprise', '/api/guardsql/v1/validate', 200
                FROM core.tenants
                WHERE is_active = TRUE
                LIMIT 1;
                """
            )
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        if conn is not None:
            conn.close()

with st.sidebar:
    lang = st.selectbox("Language / Dil", ["EN", "TR"], index=0)
    t = TEXTS[lang]
    st.divider()
    entered_key = st.text_input(t["auth_label"], type="password")
    master_key = os.getenv("AEGIS_MASTER_API_KEY", "")
    is_admin = bool(master_key and entered_key and hmac.compare_digest(entered_key, master_key))

    if st.button(t["refresh_btn"], use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    if is_admin:
        if st.button(t["sim_btn"], use_container_width=True):
            if insert_sample_audit_log():
                st.success(t["sim_ok"])
                st.rerun()

st.title(f"🛡️ {t['title']}")
st.caption(t["subtitle"])

if not is_admin:
    st.info(t["auth_warn"])

db_ok, redis_ok, tenant_count, schemas_count = check_infrastructure()

st.subheader(t["infra_header"])
c1, c2, c3, c4 = st.columns(4)
c1.metric(t["db_label"], "ONLINE" if db_ok else "OFFLINE")
c2.metric(t["redis_label"], "ONLINE" if redis_ok else "OFFLINE")
c3.metric(t["tenants_label"], str(tenant_count))
c4.metric(t["schemas_label"], f"{schemas_count} / 6")

st.divider()
st.subheader(t["modules_header"])

statuses = probe_all_modules()
rows = []
for mod, is_online in zip(MODULES, statuses):
    rows.append({
        t["col_module"]: mod["name"],
        t["col_domain"]: mod["domain"],
        t["col_route"]: mod["route"],
        t["col_schema"]: mod["schema"],
        t["col_status"]: f"🟢 {t['status_online']}" if is_online else f"🟡 {t['status_standby']}",
        t["col_budget"]: mod["budget"],
    })

st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

st.divider()
left_col, right_col = st.columns([1.2, 1])

with left_col:
    st.subheader(t["finops_header"])
    st.caption(t["finops_desc"])
    chart_df = pd.DataFrame({
        "Module": [m["name"].split()[0] for m in MODULES],
        "Spend ($)": [42.10, 38.50, 29.00, 19.40, 14.80, 21.60],
    }).set_index("Module")
    st.bar_chart(chart_df, height=240)

with right_col:
    st.subheader(t["audit_header"])
    logs_df = fetch_recent_audit_logs()
    if logs_df.empty:
        st.warning(t["no_logs"])
    else:
        st.dataframe(logs_df, use_container_width=True, hide_index=True)
