from prefect import flow, task
import subprocess
import sys


@task
def run_dbt():
    print("\n=== NovaIQ dbt Transformation Started ===")

    result = subprocess.run(
        [
            "dbt",
            "run",
            "--project-dir",
            "novaiq_dbt"
        ],
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError("dbt run failed")

    print("=== dbt Transformation Completed ===")


@task
def run_anomaly_detection():
    print("\n=== NovaIQ Anomaly Detection Started ===")

    result = subprocess.run(
        [
            sys.executable,
            "src/anomaly_detection.py"
        ],
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError("Anomaly detection failed")

    print("=== Anomaly Detection Completed ===")


@task
def run_ai_business_insights():
    print("\n=== NovaIQ AI Business Insights Started ===")

    result = subprocess.run(
        [
            sys.executable,
            "src/ai_business_insights.py"
        ],
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError("AI Business Insights failed")

    print("=== AI Business Insights Completed ===")




@task
def run_gemini_business_analysis():
    print("\n=== NovaIQ Gemini LLM Analysis Started ===")

    result = subprocess.run(
        [
            sys.executable,
            "src/gemini_pipeline_task.py"
        ],
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError("Gemini Business Analysis failed")

    print("=== Gemini LLM Analysis Completed ===")

@flow(name="NovaIQ Data Pipeline")
def novaiq_pipeline():

    print("\n===================================")
    print("       NOVAIQ PIPELINE")
    print("===================================")

    run_dbt()

    run_anomaly_detection()

    run_ai_business_insights()
    run_gemini_business_analysis()

    print("\n=== NovaIQ Pipeline Completed ===")


if __name__ == "__main__":
    novaiq_pipeline()