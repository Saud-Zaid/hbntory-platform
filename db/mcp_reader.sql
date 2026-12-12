-- Read-only login for the MCP server: SELECT on branches and stock only (never users).
CREATE ROLE mcp_reader LOGIN PASSWORD :'reader_pw';
GRANT CONNECT ON DATABASE hbintory_dev TO mcp_reader;
GRANT USAGE ON SCHEMA public TO mcp_reader;
GRANT SELECT ON branches, stock TO mcp_reader;