-- Her mikroservis için En Az Yetki İlkesi (Least Privilege) Rol İzolasyonu
-- Hiçbir servis diğerinin şemasını veya core.tenants tablosunu göremez.

DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'role_autoheal') THEN
        CREATE ROLE role_autoheal LOGIN PASSWORD 'autoheal_isolated_pass_2026';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'role_schemaforge') THEN
        CREATE ROLE role_schemaforge LOGIN PASSWORD 'schemaforge_isolated_pass_2026';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'role_guardsql') THEN
        CREATE ROLE role_guardsql LOGIN PASSWORD 'guardsql_isolated_pass_2026';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'role_agentgate') THEN
        CREATE ROLE role_agentgate LOGIN PASSWORD 'agentgate_isolated_pass_2026';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'role_finops') THEN
        CREATE ROLE role_finops LOGIN PASSWORD 'finops_isolated_pass_2026';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'role_agent365') THEN
        CREATE ROLE role_agent365 LOGIN PASSWORD 'agent365_isolated_pass_2026';
    END IF;
END
$$;

-- Sadece kendi izole şemalarında tam yetki
GRANT USAGE, CREATE ON SCHEMA schema_autoheal TO role_autoheal;
GRANT USAGE, CREATE ON SCHEMA schema_schemaforge TO role_schemaforge;
GRANT USAGE, CREATE ON SCHEMA schema_guardsql TO role_guardsql;
GRANT USAGE, CREATE ON SCHEMA schema_agentgate TO role_agentgate;
GRANT USAGE, CREATE ON SCHEMA schema_finops TO role_finops;
GRANT USAGE, CREATE ON SCHEMA schema_agent365 TO role_agent365;

-- Merkezi denetim günlüğüne sadece yazma (INSERT) izni (Okuma/Silme yasak)
GRANT USAGE ON SCHEMA core TO role_autoheal, role_schemaforge, role_guardsql, role_agentgate, role_finops, role_agent365;
GRANT INSERT ON TABLE core.audit_logs TO role_autoheal, role_schemaforge, role_guardsql, role_agentgate, role_finops, role_agent365;
GRANT USAGE, SELECT ON SEQUENCE core.audit_logs_log_id_seq TO role_autoheal, role_schemaforge, role_guardsql, role_agentgate, role_finops, role_agent365;
