-- 1. Merkezi Çok Kiracılı (Multi-Tenant) Çekirdek Şema
CREATE SCHEMA IF NOT EXISTS core;

CREATE TABLE IF NOT EXISTS core.tenants (
    tenant_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_name VARCHAR(255) NOT NULL,
    api_key_hash VARCHAR(64) UNIQUE NOT NULL,
    plan_tier VARCHAR(50) DEFAULT 'free', -- free, pro, enterprise
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Her Modül İçin İzole Veritabanı Şemaları (Tablo Çakışmasını Önler)
CREATE SCHEMA IF NOT EXISTS schema_autoheal;
CREATE SCHEMA IF NOT EXISTS schema_schemaforge;
CREATE SCHEMA IF NOT EXISTS schema_guardsql;
CREATE SCHEMA IF NOT EXISTS schema_agentgate;
CREATE SCHEMA IF NOT EXISTS schema_finops;
CREATE SCHEMA IF NOT EXISTS schema_agent365;

-- 3. Merkezi Güvenlik ve Denetim Günlüğü (Audit Log)
CREATE TABLE IF NOT EXISTS core.audit_logs (
    log_id BIGSERIAL PRIMARY KEY,
    tenant_id UUID REFERENCES core.tenants(tenant_id) ON DELETE SET NULL,
    service_name VARCHAR(100) NOT NULL,
    endpoint VARCHAR(255) NOT NULL,
    status_code INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Performans İndeksleri (Yüksek trafik ve portal raporlaması için)
CREATE INDEX IF NOT EXISTS idx_audit_logs_tenant_created 
    ON core.audit_logs (tenant_id, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_audit_logs_service 
    ON core.audit_logs (service_name);

-- 4. Müşteri Demosu ve İlk Kurulum İçin Varsayılan Kiracı (Idempotent)
INSERT INTO core.tenants (company_name, api_key_hash, plan_tier, is_active)
VALUES (
    'AegisData Demo Enterprise',
    'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
    'enterprise',
    TRUE
)
ON CONFLICT (api_key_hash) DO NOTHING;
