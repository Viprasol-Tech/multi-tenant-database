-- Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).
--
-- Strategy 2: schema per tenant.
-- Each tenant gets an identical set of tables inside its own schema. The
-- application selects the tenant by setting search_path on the connection.
-- Migrations must be applied to every tenant schema.

-- Provision a new tenant. Call once per tenant at onboarding time.
-- Usage (psql):  \set tenant acme   then run the block below, or wrap in a
-- server-side function as shown.

CREATE OR REPLACE FUNCTION provision_tenant_schema(p_tenant text)
RETURNS void
LANGUAGE plpgsql
AS $$
DECLARE
    v_schema text := format('tenant_%s', p_tenant);
BEGIN
    EXECUTE format('CREATE SCHEMA IF NOT EXISTS %I', v_schema);
    EXECUTE format(
        'CREATE TABLE IF NOT EXISTS %I.records (
            id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            data       jsonb NOT NULL DEFAULT ''{}''::jsonb,
            created_at timestamptz NOT NULL DEFAULT now()
        )', v_schema);
END;
$$;

-- Select a tenant for the session (the application runs this per request):
--   SELECT set_config('search_path', 'tenant_acme', false);
-- After this, `SELECT * FROM records` only ever touches the acme schema.

-- Example provisioning of two tenants:
-- SELECT provision_tenant_schema('acme');
-- SELECT provision_tenant_schema('globex');
