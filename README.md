# NovaIQ
### AI-Powered Data Intelligence Platform

NovaIQ is an end-to-end data engineering, analytics, and AI-powered business intelligence platform developed for an e-commerce use case.

## 🚀 Live Dashboard

**[View NovaIQ Live Dashboard](https://novaiq-analytics.streamlit.app/)**

## 🛠️ Technology Stack

- Python, SQL, PostgreSQL, Neon
- Apache Kafka, PySpark, Parquet
- dbt, Prefect
- Scikit-learn, Google Gemini API
- Streamlit, Power BI
- Docker, Docker Compose

## ✨ Implemented Features

- Python ETL pipeline and data validation
- Kafka-based order streaming
- PySpark stream processing
- Parquet storage and duplicate removal
- dbt data transformation with 26 automated tests
- Isolation Forest anomaly detection
- Prefect workflow orchestration
- Gemini-powered AI business insights
- Interactive Streamlit dashboard
- Power BI dashboard
- Docker-based pipeline execution
- Neon cloud PostgreSQL database

## 📊 Validation Results

| Metric | Result |
|---|---:|
| Total Orders | 20 |
| Units Sold | 41 |
| Revenue | ₹61,759 |
| Profit | ₹27,769 |
| Profit Margin | 44.96% |
| AI-Detected Anomalies | 3 |
| On-Time Delivery Rate | 75% |
| dbt Tests Passed | 26 |
| Duplicate Records After Cleaning | 0 |
| Null Values After Cleaning | 0 |

## 🖥️ Run Dashboard Locally

Install dependencies:

```powershell
pip install -r requirements.txt
```

Start the dashboard:

```powershell
python -m streamlit run .\src\dashboard.py --server.port 8501
```

## 🐳 Run Docker Pipeline

Build the Docker image:

```powershell
docker compose build novaiq
```

Run the pipeline:

```powershell
docker compose run --rm novaiq
```

## 📁 Project Structure

```text
NovaIQ/
├── data/
│   └── processed/
├── docker/
│   └── dbt/
├── novaiq_dbt/
├── sql/
├── src/
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── requirements-docker.txt
├── NovaIQ_Dashboard.pbix
└── README.md
```

## ✅ Project Status

Core data engineering pipeline, analytics, AI integration, Docker execution, and public Streamlit deployment have been implemented and tested.

## 👩‍💻 Author

**M. Sowmiya**

GitHub: [miya2005](https://github.com/miya2005)

Project Repository: [NovaIQ](https://github.com/miya2005/NovaIQ)
