import subprocess
import sys

print("=" * 70)
print("NovaIQ END-TO-END DATA PIPELINE")
print("=" * 70)

steps = [
    ("DATA TRANSFORMATION", "src\\transform.py"),
    ("DATA QUALITY VALIDATION", "src\\validate.py"),
    ("ANALYTICS LAYER", "src\\analytics.py")
]

for step_name, script in steps:

    print("\n" + "=" * 70)
    print(step_name)
    print("=" * 70)

    result = subprocess.run(
        [sys.executable, script]
    )

    if result.returncode != 0:
        print("\n" + "=" * 70)
        print(f"PIPELINE FAILED: {step_name}")
        print("=" * 70)
        sys.exit(result.returncode)

print("\n" + "=" * 70)
print("PIPELINE STATUS: SUCCESS")
print("=" * 70)

print("\nNovaIQ complete data pipeline finished successfully.")
print("Transformation completed.")
print("Data quality validation completed.")
print("Analytics layer completed.")
print("Processed datasets are ready for downstream applications.")
