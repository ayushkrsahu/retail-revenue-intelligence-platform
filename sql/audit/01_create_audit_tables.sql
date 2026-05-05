create table if not exists audit.pipeline_runs (
    pipeline_run_id text primary key,
    started_at timestamptz not null default now(),
    ended_at timestamptz,
    status text not null,
    scale text,
    notes text
);

create table if not exists audit.source_file_manifest (
    manifest_id bigserial primary key,
    pipeline_run_id text not null,
    table_name text not null,
    source_file_name text not null,
    source_row_count bigint not null,
    file_size_bytes bigint,
    file_modified_at timestamptz,
    loaded_at timestamptz not null default now()
);

create table if not exists audit.data_quality_results (
    result_id bigserial primary key,
    pipeline_run_id text not null,
    table_name text not null,
    metric_name text not null,
    metric_value numeric,
    metric_unit text,
    recorded_at timestamptz not null default now()
);

create table if not exists audit.rejected_records (
    rejected_record_id bigserial primary key,
    table_name text not null,
    source_file_name text,
    record_identifier text,
    rejection_reason text not null,
    raw_payload jsonb,
    pipeline_run_id text not null,
    rejected_at timestamptz not null default now()
);

create table if not exists audit.row_count_reconciliation (
    reconciliation_id bigserial primary key,
    pipeline_run_id text not null,
    table_name text not null,
    stage_name text not null,
    row_count bigint not null,
    reconciliation_status text not null default 'recorded',
    recorded_at timestamptz not null default now()
);

create index if not exists idx_audit_manifest_run on audit.source_file_manifest (pipeline_run_id);
create index if not exists idx_audit_rejected_run on audit.rejected_records (pipeline_run_id);
create index if not exists idx_audit_reconciliation_run on audit.row_count_reconciliation (pipeline_run_id);
