import os
import subprocess
import sys


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

INGESTION_DIR = os.path.dirname(
    os.path.abspath(__file__)
)


def run_step(script_name):
    script_path = os.path.join(
        INGESTION_DIR,
        script_name
    )

    print("\n" + "=" * 70)
    print(f"RUNNING: {script_name}")
    print("=" * 70)

    result = subprocess.run(
        [sys.executable, script_path],
        cwd=BASE_DIR
    )

    if result.returncode != 0:
        print("\n" + "=" * 70)
        print(f"FAILED: {script_name}")
        print("=" * 70)
        sys.exit(result.returncode)

    print("\n" + "=" * 70)
    print(f"COMPLETED: {script_name}")
    print("=" * 70)


def main():

    print("\n")
    print("=" * 70)
    print("             NOVAIQ DATA PIPELINE")
    print("=" * 70)

    print("\nPipeline stages:")
    print("1. PostgreSQL Extraction")
    print("2. Data Transformation")
    print("3. Data Quality Validation")
    print("4. Staging Table Load")

    # --------------------------------------------------------
    # STEP 1 - EXTRACT
    # --------------------------------------------------------

    run_step("extract_postgres.py")

    # --------------------------------------------------------
    # STEP 2 - TRANSFORM
    # --------------------------------------------------------

    run_step("transform_data.py")

    # --------------------------------------------------------
    # STEP 3 - VALIDATE
    # --------------------------------------------------------

    run_step("validate_data.py")

    # --------------------------------------------------------
    # STEP 4 - LOAD TO STAGING
    # --------------------------------------------------------

    run_step("load_staging.py")

    # --------------------------------------------------------
    # PIPELINE COMPLETE
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("       NOVAIQ DATA PIPELINE COMPLETED")
    print("=" * 70)

    print("\nPipeline flow:")
    print("PostgreSQL")
    print("    ↓")
    print("Extract")
    print("    ↓")
    print("Raw CSV")
    print("    ↓")
    print("Transform")
    print("    ↓")
    print("Processed CSV")
    print("    ↓")
    print("Validate")
    print("    ↓")
    print("Staging Tables")

    print("\nNovaIQ ingestion pipeline completed successfully.")


if __name__ == "__main__":
    main()