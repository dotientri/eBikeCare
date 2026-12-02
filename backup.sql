-- Schema bootstrap only; no customer or sample records are included.
-- The Python API imports public Dat Bike stores and products at startup.
-- Use pg_dump to create a backup containing real database records.
BEGIN;

CREATE TABLE IF NOT EXISTS stores (
    id UUID PRIMARY KEY,
    store_name VARCHAR(150) NOT NULL,
    address TEXT,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    brand VARCHAR(80) NOT NULL DEFAULT 'Chưa xác định',
    phone_number VARCHAR(30),
    source_url VARCHAR(500),
    map_url VARCHAR(1000),
    location_precision VARCHAR(30) NOT NULL DEFAULT 'unknown',
    status VARCHAR(32) NOT NULL DEFAULT 'OPEN',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(254) UNIQUE,
    phone_number VARCHAR(15) UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'user',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    store_id UUID REFERENCES stores(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    is_verified BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS vehicles (
    id UUID PRIMARY KEY,
    owner_id UUID NOT NULL REFERENCES users(id),
    frame_number VARCHAR(50) NOT NULL UNIQUE,
    vehicle_brand VARCHAR(80) NOT NULL DEFAULT 'Chưa xác định',
    vehicle_model VARCHAR(100),
    photo_url VARCHAR(500),
    battery_health INTEGER NOT NULL,
    purchase_date DATE,
    warranty_expiry DATE,
    odometer_km INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS parts (
    id UUID PRIMARY KEY,
    brand VARCHAR(80) NOT NULL DEFAULT 'Chưa xác định',
    part_name VARCHAR(100) NOT NULL,
    base_price DOUBLE PRECISION,
    source_url VARCHAR(500),
    price_is_estimate BOOLEAN NOT NULL DEFAULT FALSE,
    price_checked_at TIMESTAMPTZ,
    image_url VARCHAR(1000),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE parts ADD COLUMN IF NOT EXISTS price_is_estimate BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE parts ADD COLUMN IF NOT EXISTS price_checked_at TIMESTAMPTZ;
ALTER TABLE parts ADD COLUMN IF NOT EXISTS image_url VARCHAR(1000);

CREATE TABLE IF NOT EXISTS appointments (
    id UUID PRIMARY KEY,
    customer_id UUID NOT NULL REFERENCES users(id),
    store_id UUID NOT NULL REFERENCES stores(id),
    vehicle_id UUID NOT NULL REFERENCES vehicles(id),
    schedule_time TIMESTAMPTZ NOT NULL,
    current_status VARCHAR(32) NOT NULL DEFAULT 'PENDING',
    notes TEXT,
    service_type VARCHAR(120) NOT NULL DEFAULT 'Kiểm tra tổng quát',
    odometer_km INTEGER,
    quote_amount DOUBLE PRECISION,
    quote_notes TEXT,
    quote_status VARCHAR(30) NOT NULL DEFAULT 'NOT_SET',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS services_log (
    id UUID PRIMARY KEY,
    appointment_id UUID NOT NULL REFERENCES appointments(id),
    total_amount DOUBLE PRECISION NOT NULL DEFAULT 0,
    completed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_by UUID REFERENCES users(id) ON DELETE SET NULL,
    diagnosis TEXT,
    work_performed TEXT
);

ALTER TABLE services_log ADD COLUMN IF NOT EXISTS completed_by UUID REFERENCES users(id) ON DELETE SET NULL;
ALTER TABLE services_log ADD COLUMN IF NOT EXISTS diagnosis TEXT;
ALTER TABLE services_log ADD COLUMN IF NOT EXISTS work_performed TEXT;

CREATE TABLE IF NOT EXISTS service_details (
    id UUID PRIMARY KEY,
    service_log_id UUID NOT NULL REFERENCES services_log(id),
    part_id UUID NOT NULL REFERENCES parts(id),
    quantity INTEGER NOT NULL,
    price_applied DOUBLE PRECISION NOT NULL
);

CREATE TABLE IF NOT EXISTS store_inventory (
    id UUID PRIMARY KEY,
    store_id UUID NOT NULL REFERENCES stores(id),
    part_id UUID NOT NULL REFERENCES parts(id),
    stock_quantity INTEGER NOT NULL DEFAULT 0,
    last_updated TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_store_inventory_store_part
    ON store_inventory (store_id, part_id);

CREATE TABLE IF NOT EXISTS repair_evidences (
    id UUID PRIMARY KEY,
    appointment_id UUID NOT NULL REFERENCES appointments(id),
    part_name VARCHAR(100) NOT NULL,
    photo_url VARCHAR(500) NOT NULL,
    uploaded_by UUID REFERENCES users(id),
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS maintenance_reminders (
    id UUID PRIMARY KEY,
    owner_id UUID NOT NULL REFERENCES users(id),
    vehicle_id UUID NOT NULL REFERENCES vehicles(id),
    title VARCHAR(120) NOT NULL,
    due_date DATE,
    due_odometer_km INTEGER,
    is_completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS support_requests (
    id UUID PRIMARY KEY,
    owner_id UUID NOT NULL REFERENCES users(id),
    subject VARCHAR(150) NOT NULL,
    message VARCHAR(4000) NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'OPEN',
    response TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS part_reviews (
    id UUID PRIMARY KEY,
    part_id UUID NOT NULL REFERENCES parts(id),
    user_id UUID NOT NULL REFERENCES users(id),
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment VARCHAR(1000) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_part_reviews_part_user UNIQUE (part_id, user_id)
);

CREATE TABLE IF NOT EXISTS invoice_payments (
    id UUID PRIMARY KEY,
    appointment_id UUID NOT NULL UNIQUE REFERENCES appointments(id),
    invoice_id UUID NOT NULL UNIQUE REFERENCES services_log(id),
    amount DOUBLE PRECISION NOT NULL CHECK (amount >= 0),
    payment_method VARCHAR(20) NOT NULL,
    payment_status VARCHAR(20) NOT NULL DEFAULT 'UNPAID',
    transfer_reference VARCHAR(40) UNIQUE,
    sepay_transaction_id BIGINT UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    paid_at TIMESTAMPTZ
);

COMMIT;
