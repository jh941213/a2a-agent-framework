-- Initialize database with sample data

-- Insert roles
INSERT INTO roles (name, description) VALUES
    ('admin', 'Administrator with full access'),
    ('researcher', 'Researcher with web search capabilities'),
    ('data_analyst', 'Data analyst with data query capabilities'),
    ('basic_user', 'Basic user with limited access')
ON CONFLICT (name) DO NOTHING;

-- Insert tools
INSERT INTO tools (name, description, endpoint) VALUES
    ('get_current_time', 'Get current time in specified timezone', '/tools/execute'),
    ('web_search', 'Search the web using Tavily', '/tools/execute'),
    ('database_query', 'Query database for analytics', '/tools/execute'),
    ('deploy_service', 'Deploy service to production', '/tools/execute')
ON CONFLICT (name) DO NOTHING;

-- Assign tools to roles
INSERT INTO role_tools (role_id, tool_id)
SELECT r.id, t.id
FROM roles r, tools t
WHERE r.name = 'basic_user' AND t.name = 'get_current_time'
ON CONFLICT DO NOTHING;

INSERT INTO role_tools (role_id, tool_id)
SELECT r.id, t.id
FROM roles r, tools t
WHERE r.name = 'researcher' AND t.name IN ('get_current_time', 'web_search')
ON CONFLICT DO NOTHING;

INSERT INTO role_tools (role_id, tool_id)
SELECT r.id, t.id
FROM roles r, tools t
WHERE r.name = 'data_analyst' AND t.name IN ('get_current_time', 'web_search', 'database_query')
ON CONFLICT DO NOTHING;

INSERT INTO role_tools (role_id, tool_id)
SELECT r.id, t.id
FROM roles r, tools t
WHERE r.name = 'admin'
ON CONFLICT DO NOTHING;

-- Insert users (password: admin123 for all test users)
INSERT INTO users (username, email, password_hash, is_active, created_at) VALUES
    ('admin', 'admin@example.com', '$2b$12$RlRqW47D6txRgwb.dVdKVOaxnfH37F64w4PNDwrW4D9G.AzsKhNjm', true, NOW()),
    ('researcher', 'researcher@example.com', '$2b$12$RlRqW47D6txRgwb.dVdKVOaxnfH37F64w4PNDwrW4D9G.AzsKhNjm', true, NOW()),
    ('analyst', 'analyst@example.com', '$2b$12$RlRqW47D6txRgwb.dVdKVOaxnfH37F64w4PNDwrW4D9G.AzsKhNjm', true, NOW()),
    ('user', 'user@example.com', '$2b$12$RlRqW47D6txRgwb.dVdKVOaxnfH37F64w4PNDwrW4D9G.AzsKhNjm', true, NOW())
ON CONFLICT (username) DO NOTHING;

-- Assign roles to users
INSERT INTO user_roles (user_id, role_id)
SELECT u.id, r.id
FROM users u, roles r
WHERE u.username = 'admin' AND r.name = 'admin'
ON CONFLICT DO NOTHING;

INSERT INTO user_roles (user_id, role_id)
SELECT u.id, r.id
FROM users u, roles r
WHERE u.username = 'researcher' AND r.name = 'researcher'
ON CONFLICT DO NOTHING;

INSERT INTO user_roles (user_id, role_id)
SELECT u.id, r.id
FROM users u, roles r
WHERE u.username = 'analyst' AND r.name = 'data_analyst'
ON CONFLICT DO NOTHING;

INSERT INTO user_roles (user_id, role_id)
SELECT u.id, r.id
FROM users u, roles r
WHERE u.username = 'user' AND r.name = 'basic_user'
ON CONFLICT DO NOTHING;
