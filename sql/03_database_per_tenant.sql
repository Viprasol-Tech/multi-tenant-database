-- Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).
--
-- Strategy 3: database per tenant.
-- Each tenant gets a dedicated database. Maximum isolation and per-tenant
-- backup/restore and data residency, at the cost of provisioning and
-- connection-pool overhead. CREATE DATABASE cannot run inside a transaction
-- block, so provisioning is done by the control plane, not a migration.

-- Run once against the control-plane / maintenance database:
--   CREATE DATABASE tenant_acme TEMPLATE template0 ENCODING 'UTF8';
--   CREATE ROLE acme_app LOGIN PASSWORD '...';
--   GRANT CONNECT ON DATABASE tenant_acme TO acme_app;

-- Then, connected to the new tenant database, create the schema objects:
CREATE TABLE IF NOT EXISTS records (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    data        jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at  timestamptz NOT NULL DEFAULT now()
);

-- The application routes each tenant to its own DSN, e.g.:
--   postgresql://acme_app@host:5432/tenant_acme
-- A registry table in the control-plane database maps tenant_id -> DSN.
