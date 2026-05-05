from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator

PROJECT_DIR = "/app"
PIPELINE_ENV = {
    "PYTHONPATH": PROJECT_DIR,
    "PIPELINE_RUN_ID": "{{ dag_run.run_id | replace(':', '_') }}",
}


def _log_failure(context):
    task_instance = context.get("task_instance")
    dag_run = context.get("dag_run")
    print(
        f"Retail revenue pipeline failure: task={task_instance.task_id if task_instance else 'unknown'} "
        f"run_id={dag_run.run_id if dag_run else 'unknown'}"
    )


def _start_pipeline_run(**context):
    from src.ingestion.load_raw_postgres import initialize_database
    from src.utils.db import can_connect, get_connection

    run_id = context["dag_run"].run_id.replace(":", "_")
    ok, message = can_connect()
    if not ok:
        print(f"PostgreSQL audit start skipped: {message}")
        return run_id
    initialize_database()
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                insert into audit.pipeline_runs (pipeline_run_id, status, notes)
                values (%s, 'airflow_started', 'Airflow DAG run started')
                on conflict (pipeline_run_id)
                do update set status = excluded.status, started_at = now(), ended_at = null, notes = excluded.notes
                """,
                (run_id,),
            )
        conn.commit()
    print(f"Started pipeline run {run_id}")
    return run_id


def _end_pipeline_run(**context):
    from src.utils.db import can_connect, get_connection

    run_id = context["dag_run"].run_id.replace(":", "_")
    ok, message = can_connect()
    if not ok:
        print(f"PostgreSQL audit end skipped: {message}")
        return
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "update audit.pipeline_runs set status = 'completed', ended_at = now() where pipeline_run_id = %s",
                (run_id,),
            )
        conn.commit()
    print(f"Completed pipeline run {run_id}")


default_args = {
    "owner": "data-platform",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
    "on_failure_callback": _log_failure,
}


with DAG(
    dag_id="retail_revenue_pipeline",
    description="Local-first retail revenue intelligence pipeline with audit logging and dbt transformations.",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
    default_args=default_args,
    max_active_runs=1,
    tags=["portfolio", "retail", "dbt", "data-quality"],
) as dag:
    # The DAG uses one deterministic pipeline_run_id per DAG run. Re-running the same run ID is idempotent
    # because raw loading deletes/reloads that run and dbt rebuilds table/view models.
    start_pipeline_run = PythonOperator(
        task_id="start_pipeline_run",
        python_callable=_start_pipeline_run,
    )

    generate_data = BashOperator(
        task_id="generate_data",
        bash_command="cd /app && python -m src.data_generation.generate_retail_data --scale small",
        env=PIPELINE_ENV,
        append_env=True,
    )

    upload_to_landing = BashOperator(
        task_id="upload_to_landing",
        bash_command="cd /app && python -m src.ingestion.load_to_landing",
        env=PIPELINE_ENV,
        append_env=True,
    )

    validate_source_files = BashOperator(
        task_id="validate_source_files",
        bash_command="cd /app && python -m src.ingestion.validate_source_files",
        env=PIPELINE_ENV,
        append_env=True,
    )

    convert_to_parquet = BashOperator(
        task_id="convert_to_parquet",
        bash_command="cd /app && python -m src.ingestion.convert_to_parquet",
        env=PIPELINE_ENV,
        append_env=True,
    )

    load_raw_postgres = BashOperator(
        task_id="load_raw_postgres",
        bash_command="cd /app && python -m src.ingestion.load_raw_postgres",
        env=PIPELINE_ENV,
        append_env=True,
    )

    run_dbt_staging = BashOperator(
        task_id="run_dbt_staging",
        bash_command="cd /app/dbt && dbt run --profiles-dir . --select staging",
        env=PIPELINE_ENV,
        append_env=True,
    )

    run_dbt_intermediate = BashOperator(
        task_id="run_dbt_intermediate",
        bash_command="cd /app/dbt && dbt run --profiles-dir . --select intermediate",
        env=PIPELINE_ENV,
        append_env=True,
    )

    run_dbt_warehouse = BashOperator(
        task_id="run_dbt_warehouse",
        bash_command="cd /app/dbt && dbt run --profiles-dir . --select warehouse",
        env=PIPELINE_ENV,
        append_env=True,
    )

    run_dbt_marts = BashOperator(
        task_id="run_dbt_marts",
        bash_command="cd /app/dbt && dbt run --profiles-dir . --select marts",
        env=PIPELINE_ENV,
        append_env=True,
    )

    run_dbt_tests = BashOperator(
        task_id="run_dbt_tests",
        bash_command="cd /app/dbt && dbt test --profiles-dir .",
        env=PIPELINE_ENV,
        append_env=True,
    )

    calculate_quality_metrics = BashOperator(
        task_id="calculate_quality_metrics",
        bash_command="cd /app && python -m src.metrics.calculate_quality_metrics && python -m src.metrics.calculate_quality_metrics --reconciliation",
        env=PIPELINE_ENV,
        append_env=True,
    )

    calculate_business_metrics = BashOperator(
        task_id="calculate_business_metrics",
        bash_command="cd /app && python -m src.metrics.calculate_business_metrics",
        env=PIPELINE_ENV,
        append_env=True,
    )

    run_performance_benchmark = BashOperator(
        task_id="run_performance_benchmark",
        bash_command="cd /app && python -m src.metrics.performance_benchmark",
        env=PIPELINE_ENV,
        append_env=True,
    )

    generate_reports = EmptyOperator(task_id="generate_reports")

    end_pipeline_run = PythonOperator(
        task_id="end_pipeline_run",
        python_callable=_end_pipeline_run,
        trigger_rule="all_success",
    )

    (
        start_pipeline_run
        >> generate_data
        >> upload_to_landing
        >> validate_source_files
        >> convert_to_parquet
        >> load_raw_postgres
        >> run_dbt_staging
        >> run_dbt_intermediate
        >> run_dbt_warehouse
        >> run_dbt_marts
        >> run_dbt_tests
        >> calculate_quality_metrics
        >> calculate_business_metrics
        >> run_performance_benchmark
        >> generate_reports
        >> end_pipeline_run
    )
