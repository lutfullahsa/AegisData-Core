from pathlib import Path
import yaml

ROOT_DIR = Path(__file__).resolve().parent.parent


def test_required_project_files_exist():
    expected_files = [
        ".env.example",
        ".gitignore",
        "docker-compose.yml",
        "db/init_schemas.sql",
        "gateway/nginx.conf",
        "portal/Dockerfile",
        "portal/requirements.txt",
        "portal/app.py",
    ]
    for rel_path in expected_files:
        assert (ROOT_DIR / rel_path).is_file(), f"Missing core file: {rel_path}"


def test_database_isolated_schemas_defined():
    sql_content = (ROOT_DIR / "db/init_schemas.sql").read_text(encoding="utf-8")
    expected_schemas = [
        "core",
        "schema_autoheal",
        "schema_schemaforge",
        "schema_guardsql",
        "schema_agentgate",
        "schema_finops",
        "schema_agent365",
    ]
    for schema in expected_schemas:
        assert f"CREATE SCHEMA IF NOT EXISTS {schema};" in sql_content


def test_gateway_routes_and_security_headers():
    nginx_conf = (ROOT_DIR / "gateway/nginx.conf").read_text(encoding="utf-8")
    expected_routes = [
        "location /health",
        "location /api/autoheal/",
        "location /api/schemaforge/",
        "location /api/guardsql/",
        "location /api/agentgate/",
        "location /api/finops/",
        "location /api/agent365/",
    ]
    for route in expected_routes:
        assert route in nginx_conf, f"Gateway route missing: {route}"

    assert "limit_req_zone" in nginx_conf
    assert "X-Frame-Options" in nginx_conf
    assert "X-Content-Type-Options" in nginx_conf


def test_docker_compose_network_isolation_and_limits():
    compose_data = yaml.safe_load(
        (ROOT_DIR / "docker-compose.yml").read_text(encoding="utf-8")
    )
    assert compose_data["networks"]["aegis_internal"]["internal"] is True

    services = compose_data["services"]
    for svc in ["postgres", "redis", "portal", "gateway"]:
        assert svc in services
        assert "memory" in services[svc]["deploy"]["resources"]["limits"]
