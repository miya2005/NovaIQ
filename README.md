# NovaIQ

AI-Powered Data Intelligence Platform

## Overview
NovaIQ is an end-to-end data engineering, analytics and AI-powered business intelligence project for an e-commerce use case.

## Technology Stack
- Python, SQL, PostgreSQL
- Apache Kafka, PySpark, Parquet
- dbt, Prefect
- Scikit-learn, Google Gemini API
- Streamlit, Power BI
- Docker, Docker Compose

## Implemented Features
- Python ETL and data validation
- Kafka order streaming and PySpark processing
- Parquet storage and deduplication
- dbt models and 26 automated tests
- Isolation Forest anomaly detection
- Prefect pipeline orchestration
- Gemini AI business insights
- Streamlit and Power BI dashboards
- Docker pipeline execution

## Validation Results
- 20 unique orders
- Revenue: INR 61,759
- Units sold: 41
- Duplicate records after cleaning: 0
- Null values after cleaning: 0
- dbt tests passed: 26

## Run Dashboard
``powershell
python -m streamlit run .\src\dashboard.py --server.port 8501
``n
## Run Docker Pipeline
``powershell
docker compose build novaiq
docker compose run --rm novaiq
``n
## Project Status
Core pipeline, analytics, AI integration and Docker execution tested locally. Public deployment pending.

## Author
M. Sowmiya

GitHub: https://github.com/miya2005
