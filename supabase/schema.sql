-- Oshrat AI Cakes — Supabase schema
-- Run in the Supabase SQL editor (both DEV and PROD projects).
-- Also create a public Storage bucket named "cake-images".

create extension if not exists "pgcrypto";

-- ============================================================
-- orders
-- ============================================================
create table if not exists orders (
    id uuid primary key default gen_random_uuid(),
    session_id text not null unique,

    customer_name text,
    customer_phone text,
    customer_email text,

    requested_date date,

    final_price numeric,
    pricing_method text,          -- 'rules' | 'agent'

    final_version_id uuid,

    status text not null default 'DRAFT',  -- DRAFT | PENDING_APPROVAL | APPROVED | REJECTED
    admin_note text,

    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

-- ============================================================
-- cake_designs (current specification per order)
-- ============================================================
create table if not exists cake_designs (
    id uuid primary key default gen_random_uuid(),
    order_id uuid not null references orders(id) on delete cascade,

    occasion text,
    guests integer,
    size text,
    shape text,
    layers integer,

    flavor text,
    filling text,
    coating text,

    colors jsonb default '[]'::jsonb,
    theme text,
    decorations jsonb default '[]'::jsonb,

    cake_text text,
    complexity text,
    requested_date date,
    special_requests text,

    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),

    unique (order_id)
);

-- ============================================================
-- design_versions
-- ============================================================
create table if not exists design_versions (
    id uuid primary key default gen_random_uuid(),
    order_id uuid not null references orders(id) on delete cascade,

    version_number integer not null,

    cake_specification jsonb not null,

    image_url text,
    image_prompt text,

    price numeric,
    pricing_method text,
    pricing_breakdown jsonb,

    created_at timestamptz not null default now(),

    unique (order_id, version_number)
);

-- ============================================================
-- conversation_messages
-- ============================================================
create table if not exists conversation_messages (
    id uuid primary key default gen_random_uuid(),
    order_id uuid not null references orders(id) on delete cascade,

    role text not null,           -- 'user' | 'assistant'
    message text not null,

    structured_data jsonb,

    created_at timestamptz not null default now()
);

create index if not exists idx_conversation_order on conversation_messages(order_id, created_at);

-- ============================================================
-- pricing_rules
-- ============================================================
create table if not exists pricing_rules (
    id uuid primary key default gen_random_uuid(),

    category text not null,
    name text not null,

    price numeric not null,
    unit text default 'flat',     -- 'flat' | 'per_guest' | 'per_layer' | 'per_item'

    active boolean not null default true,

    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),

    unique (category, name)
);

insert into pricing_rules (category, name, price, unit) values
    ('base', 'base_cake', 180, 'flat'),
    ('base', 'per_guest', 8, 'per_guest'),
    ('structure', 'extra_layer', 70, 'per_layer'),
    ('coating', 'fondant', 60, 'flat'),
    ('coating', 'cream', 0, 'flat'),
    ('coating', 'ganache', 40, 'flat'),
    ('decoration', 'custom_figure', 90, 'per_item'),
    ('decoration', 'standard_decoration', 25, 'per_item'),
    ('filling', 'premium_filling', 30, 'flat'),
    ('complexity', 'low', 0, 'flat'),
    ('complexity', 'medium', 60, 'flat'),
    ('complexity', 'high', 120, 'flat')
on conflict (category, name) do nothing;

-- ============================================================
-- gallery
-- ============================================================
create table if not exists gallery (
    id uuid primary key default gen_random_uuid(),

    title text not null,
    description text,

    image_url text not null,

    cake_specification jsonb,

    active boolean not null default true,

    created_at timestamptz not null default now()
);

insert into gallery (title, description, image_url, cake_specification) values
    ('עוגת חד קרן', 'עוגת יום הולדת בשתי קומות בנושא חד קרן', 'https://placehold.co/600x600/f9d5e5/333?text=Unicorn+Cake',
     '{"occasion": "birthday", "theme": "unicorn", "shape": "round", "layers": 2, "colors": ["pink", "white", "gold"]}'::jsonb),
    ('עוגת שוקולד קלאסית', 'עוגת שוקולד עשירה עם גנאש', 'https://placehold.co/600x600/5d4037/fff?text=Chocolate+Cake',
     '{"occasion": "birthday", "flavor": "chocolate", "coating": "ganache", "shape": "round", "layers": 1}'::jsonb),
    ('עוגת פרחים אלגנטית', 'עוגה לאירועים עם פרחי סוכר', 'https://placehold.co/600x600/fce4ec/333?text=Floral+Cake',
     '{"occasion": "wedding", "theme": "flowers", "coating": "fondant", "shape": "round", "layers": 3, "colors": ["white", "blush"]}'::jsonb)
on conflict do nothing;

-- ============================================================
-- admin_users
-- ============================================================
create table if not exists admin_users (
    id uuid primary key default gen_random_uuid(),

    username text not null unique,
    password_hash text not null,  -- werkzeug generate_password_hash

    created_at timestamptz not null default now()
);

-- Create the initial admin user from the backend with:
--   python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_PASSWORD'))"
-- then:
--   insert into admin_users (username, password_hash) values ('oshrat', '<hash>');
