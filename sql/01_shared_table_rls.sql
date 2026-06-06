-- Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).
--
-- Strategy 1: shared table + row-level security (RLS).
-- One set of tables for all tenants, isolated by a tenant_id column and
-- enforced by Postgres RLS policies that read the per-session GUC
-- `app.tenant_id`. The application sets that GUC with set_config() right after
-- opening a connection (see src/multitenant/postgres.py: bind_tenant()).

CREATE TABLE IF NOT EXISTS tenants (
    tenant_id   text PRIMARY KEY,
    name        text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS records (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   text NOT NULL REFERENCES tenants (tenant_id),
    data        jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS records_tenant_id_idx ON records (tenant_id);

-- Turn on RLS. FORCE makes the policies apply even to the table owner, so a
-- mistaken superuser-ish role cannot silently bypass isolation.
ALTER TABLE records ENABLE ROW LEVEL SECURITY;
ALTER TABLE records FORCE ROW LEVEL SECURITY;

-- Reads: a row is visible only when it belongs to the active tenant.
DROP POLICY IF EXISTS records_tenant_isolation ON records;
CREATE POLICY records_tenant_isolation ON records
    USING (tenant_id = current_setting('app.tenant_id', true));

-- Writes: a tenant may only insert/update rows stamped with its own id.
DROP POLICY IF EXISTS records_tenant_write ON records;
CREATE POLICY records_tenant_write ON records
    FOR ALL
    USING (tenant_id = current_setting('app.tenant_id', true))
    WITH CHECK (tenant_id = current_setting('app.tenant_id', true));

-- Grant the application role table privileges; RLS still constrains the rows.
-- Replace `app_user` with your least-privileged application role.
-- GRANT SELECT, INSERT, UPDATE, DELETE ON records TO app_user;
