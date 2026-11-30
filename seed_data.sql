-- Active: 1795879489639@@127.0.0.1@5432@hty_company
-- Seed data script for 10,000 users and 10,000 documents
-- Run this in PostgreSQL after migrations are applied

-- ============================================
-- 1. Create Authors (100 authors)
-- ============================================
INSERT INTO authors (id, name, email, department, bio, created_at)
SELECT 
    gen_random_uuid(),
    'Author ' || gs,
    'author' || gs || '@company.com',
    CASE (gs % 10)
        WHEN 0 THEN 'Engineering'
        WHEN 1 THEN 'Marketing'
        WHEN 2 THEN 'Sales'
        WHEN 3 THEN 'HR'
        WHEN 4 THEN 'Finance'
        WHEN 5 THEN 'Operations'
        WHEN 6 THEN 'Legal'
        WHEN 7 THEN 'Product'
        WHEN 8 THEN 'Design'
        ELSE 'Support'
    END,
    'Bio for author ' || gs,
    NOW() - (random() * interval '365 days')
FROM generate_series(1, 100) gs
ON CONFLICT (email) DO NOTHING;

-- ============================================
-- 2. Create Categories (20 categories)
-- ============================================
INSERT INTO categories (id, name, slug, parent_id, description, created_at)
SELECT 
    gen_random_uuid(),
    'Category ' || gs,
    'category-' || gs,
    NULL,
    'Description for category ' || gs,
    NOW() - (random() * interval '365 days')
FROM generate_series(1, 20) gs
ON CONFLICT (slug) DO NOTHING;

-- ============================================
-- 3. Create Tags (50 tags)
-- ============================================
INSERT INTO tags (id, name, slug, created_at)
SELECT 
    gen_random_uuid(),
    'tag' || gs,
    'tag-' || gs,
    NOW() - (random() * interval '365 days')
FROM generate_series(1, 50) gs
ON CONFLICT (name) DO NOTHING;

-- ============================================
-- 4. Create 10,000 Users
-- ============================================
INSERT INTO users (
    id, 
    username, 
    password, 
    email, 
    "fullName", 
    first_name,
    last_name,
    department, 
    division, 
    role, 
    date_joined, 
    is_active, 
    is_staff, 
    is_superuser,
    last_login
)
SELECT 
    gen_random_uuid(),
    'user' || gs,
    'pbkdf2_sha256$600000$dummy$dummy',  -- dummy password hash
    'user' || gs || '@company.com',
    'User ' || gs,
    'User',  -- first_name (required by AbstractUser)
    '' || gs,  -- last_name (required by AbstractUser)
    CASE (gs % 10)
        WHEN 0 THEN 'Engineering'
        WHEN 1 THEN 'Marketing'
        WHEN 2 THEN 'Sales'
        WHEN 3 THEN 'HR'
        WHEN 4 THEN 'Finance'
        WHEN 5 THEN 'Operations'
        WHEN 6 THEN 'Legal'
        WHEN 7 THEN 'Product'
        WHEN 8 THEN 'Design'
        ELSE 'Support'
    END,
    CASE (gs % 5)
        WHEN 0 THEN 'Division A'
        WHEN 1 THEN 'Division B'
        WHEN 2 THEN 'Division C'
        WHEN 3 THEN 'Division D'
        ELSE 'Division E'
    END,
    CASE (gs % 100)
        WHEN 0 THEN 'ADMIN'
        WHEN 1 THEN 'MANAGER'
        ELSE 'STAFF'
    END,
    NOW() - (random() * interval '730 days'),
    true,
    false,
    false,
    NOW() - (random() * interval '30 days')
FROM generate_series(1, 10000) gs
ON CONFLICT (email) DO NOTHING;

-- ============================================
-- 5. Create 10,000 Documents
-- ============================================
WITH user_ids AS (
    SELECT id FROM users ORDER BY random() LIMIT 10000
),
author_ids AS (
    SELECT id FROM authors ORDER BY random() LIMIT 10000
),
category_ids AS (
    SELECT id FROM categories ORDER BY random() LIMIT 10000
)
INSERT INTO documents (
    id,
    title,
    description,
    file,
    file_type,
    file_size,
    author_id,
    category_id,
    uploaded_by_id,
    created_at,
    updated_at
)
SELECT 
    gen_random_uuid(),
    'Document ' || gs,
    'Description for document ' || gs || '. This is a sample document created for testing purposes.',
    'documents/' || to_char(NOW(), 'YYYY/MM/') || 'doc_' || gs || '.pdf',
    'pdf',
    (random() * 10000000 + 100000)::bigint,  -- file size between 100KB and 10MB
    author_ids.id,
    category_ids.id,
    user_ids.id,
    NOW() - (random() * interval '365 days'),
    NOW() - (random() * interval '30 days')
FROM generate_series(1, 10000) gs
CROSS JOIN LATERAL (SELECT id FROM user_ids OFFSET gs - 1 LIMIT 1) user_ids
CROSS JOIN LATERAL (SELECT id FROM author_ids OFFSET gs - 1 LIMIT 1) author_ids
CROSS JOIN LATERAL (SELECT id FROM category_ids OFFSET gs - 1 LIMIT 1) category_ids
ON CONFLICT (id) DO NOTHING;

-- ============================================
-- 6. Assign Tags to Documents (each doc gets 1-5 random tags)
-- ============================================
INSERT INTO documents_tags (document_id, tag_id)
SELECT 
    d.id,
    t.id
FROM documents d
CROSS JOIN LATERAL (
    SELECT id FROM tags 
    ORDER BY random() 
    LIMIT (1 + floor(random() * 5)::int)
) t
ON CONFLICT (document_id, tag_id) DO NOTHING;

-- ============================================
-- 7. Create some Favorites (optional)
-- ============================================
INSERT INTO favorites (id, user_id, document_id, created_at)
SELECT 
    gen_random_uuid(),
    u.id,
    d.id,
    NOW() - (random() * interval '30 days')
FROM users u
CROSS JOIN LATERAL (
    SELECT id FROM documents 
    ORDER BY random() 
    LIMIT 3
) d
WHERE u.id IN (SELECT id FROM users ORDER BY random() LIMIT 1000)
ON CONFLICT (user_id, document_id) DO NOTHING;

-- ============================================
-- 8. Create some Saved Searches (optional)
-- ============================================
INSERT INTO "saved_searches" (id, user_id, name, query_params, created_at)
SELECT 
    gen_random_uuid(),
    u.id,
    'Saved Search ' || gs,
    jsonb_build_object(
        'query', 'test query ' || gs,
        'filters', jsonb_build_object(
            'category', (SELECT name FROM categories ORDER BY random() LIMIT 1),
            'tag', (SELECT name FROM tags ORDER BY random() LIMIT 1)
        )
    ),
    NOW() - (random() * interval '30 days')
FROM users u
CROSS JOIN generate_series(1, 2) gs
WHERE u.id IN (SELECT id FROM users ORDER BY random() LIMIT 500)
ON CONFLICT (id) DO NOTHING;

-- ============================================
-- Verification Queries
-- ============================================
-- SELECT count(*) FROM users;           -- Should be 10000
-- SELECT count(*) FROM documents;       -- Should be 10000
-- SELECT count(*) FROM authors;         -- Should be 100
-- SELECT count(*) FROM categories;      -- Should be 20
-- SELECT count(*) FROM tags;            -- Should be 50
-- SELECT count(*) FROM documents_tags;  -- Should be ~30000 (avg 3 tags per doc)
-- SELECT count(*) FROM favorites;       -- Should be 3000
-- SELECT count(*) FROM saved_searches;  -- Should be 1000
