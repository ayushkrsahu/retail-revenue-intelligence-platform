create table if not exists raw.customers (
    customer_id text,
    first_name text,
    last_name text,
    email text,
    phone text,
    created_at text,
    status text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create table if not exists raw.customer_locations (
    location_id text,
    customer_id text,
    country text,
    state text,
    city text,
    postal_code text,
    effective_from text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create table if not exists raw.product_categories (
    category_id text,
    category_name text,
    parent_category_id text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create table if not exists raw.suppliers (
    supplier_id text,
    supplier_name text,
    country text,
    rating text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create table if not exists raw.products (
    product_id text,
    product_name text,
    category_id text,
    supplier_id text,
    base_price text,
    active_flag text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create table if not exists raw.orders (
    order_id text,
    customer_id text,
    order_date text,
    order_status text,
    channel text,
    campaign_id text,
    currency text,
    order_total text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create table if not exists raw.order_items (
    order_item_id text,
    order_id text,
    product_id text,
    quantity text,
    unit_price text,
    discount_amount text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create table if not exists raw.payments (
    payment_id text,
    order_id text,
    payment_method text,
    payment_status text,
    paid_amount text,
    payment_date text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create table if not exists raw.returns (
    return_id text,
    order_id text,
    product_id text,
    return_quantity text,
    refund_amount text,
    return_reason text,
    return_date text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create table if not exists raw.inventory_snapshots (
    snapshot_id text,
    product_id text,
    warehouse_location text,
    snapshot_date text,
    quantity_on_hand text,
    reserved_quantity text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create table if not exists raw.marketing_campaigns (
    campaign_id text,
    campaign_name text,
    channel text,
    start_date text,
    end_date text,
    spend_amount text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create table if not exists raw.web_events (
    event_id text,
    customer_id text,
    order_id text,
    campaign_id text,
    event_type text,
    event_ts text,
    device_type text,
    source_file_name text not null,
    batch_id text not null,
    pipeline_run_id text not null,
    loaded_at timestamptz not null default now()
);

create index if not exists idx_raw_orders_pipeline on raw.orders (pipeline_run_id);
create index if not exists idx_raw_order_items_pipeline on raw.order_items (pipeline_run_id);
create index if not exists idx_raw_payments_pipeline on raw.payments (pipeline_run_id);
create index if not exists idx_raw_returns_pipeline on raw.returns (pipeline_run_id);
