# A-ETL: Generative AI-Powered ETL Pipeline

A production-ready Extract, Transform, and Load (ETL) pipeline that leverages Large Language Models (LLMs) to process highly unstructured text data into clean, structured records suitable for business intelligence and downstream analysis.

## Project Overview

This pipeline implements a modern ELT architecture where an LLM serves as the core transformation engine, enabling the processing of ambiguous or highly variable data that traditional rules-based ETL systems cannot handle effectively.

### Architecture

The pipeline consists of four primary stages:

1. **Extract (E)**: Retrieves unstructured text data from configured sources
2. **Orchestrate (O)**: Apache Airflow manages workflow scheduling and execution
3. **Transform (T - AI Core)**: LLM API processes raw text and structures it according to a defined schema
4. **Load (L)**: Validated structured data is inserted into a PostgreSQL database

## Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Language | Python | 3.10+ |
| Transformation Engine | LLM API (Gemini 1.5 Pro or GPT-4o) | - |
| Schema Validation | Pydantic | 2.5.3 |
| Orchestration | Apache Airflow | 2.8.0 |
| Database | PostgreSQL | 15 |
| Containerization | Docker / Docker Compose | - |

## Project Structure

```
Data_Curator/
├── dags/
│   ├── __init__.py
│   └── a_etl_pipeline.py          # Airflow DAG definition
├── scripts/
│   ├── __init__.py
│   ├── extract.py                 # Data extraction module
│   ├── transform.py               # LLM transformation module
│   ├── load.py                    # Database loading module
│   └── schema.py                  # Pydantic schema definitions
├── config/                        # Airflow configuration
├── plugins/                       # Airflow plugins
├── logs/                          # Airflow execution logs
├── docker-compose.yml             # Docker Compose configuration
├── Dockerfile.airflow             # Airflow container definition
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## Prerequisites

- Docker Desktop (or Docker Engine + Docker Compose)
- LLM API key (Google Gemini or OpenAI)
- Minimum 4GB RAM available for Docker
- Minimum 10GB disk space

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Data_Curator
```

### 2. Configure Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
# OR
OPENAI_API_KEY=your_openai_api_key_here

DATABASE_TYPE=postgresql
DATABASE_USER=airflow
DATABASE_PASSWORD=airflow
DATABASE_HOST=postgres
DATABASE_PORT=5432
DATABASE_NAME=etl_db
```

Note: You only need to provide one LLM API key. The system will use Gemini if `GEMINI_API_KEY` is set, otherwise it will attempt to use OpenAI if `OPENAI_API_KEY` is set.

### 3. Initialize Airflow

Set the Airflow user ID (required for Linux/macOS):

```bash
echo -e "AIRFLOW_UID=$(id -u)" > .env
```

For Windows, this step can be skipped as the AIRFLOW_UID is not required.

### 4. Build and Start Services

```bash
docker-compose up --build
```

This command will:
- Build the Airflow containers with required dependencies
- Start PostgreSQL database
- Initialize Airflow metadata database
- Start Airflow webserver (accessible at http://localhost:8080)
- Start Airflow scheduler

### 5. Access Airflow Web Interface

1. Open http://localhost:8080 in your browser
2. Login with default credentials:
   - Username: `airflow`
   - Password: `airflow`

### 6. Configure Airflow Variables (Optional)

In the Airflow web interface, navigate to Admin > Variables to configure:

- `USE_FILE_SOURCE`: Set to `true` to use a file source, `false` to use generated sample data
- `DATA_FILE_PATH`: Path to your data file (required if `USE_FILE_SOURCE` is `true`)

By default, the pipeline uses generated sample data if these variables are not set.

## Usage

### Running the Pipeline

1. In the Airflow web interface, locate the `a_etl_pipeline` DAG
2. Toggle the DAG to enable it (if paused)
3. Click the play button to trigger a manual run, or wait for the scheduled execution

The pipeline runs hourly by default. You can modify the schedule in `dags/a_etl_pipeline.py`.

### Pipeline Tasks

The DAG consists of three sequential tasks:

1. **extract_data_task**: Extracts raw unstructured text data
2. **transform_data_task**: Processes data using LLM API and validates against schema
3. **load_data_task**: Inserts structured records into PostgreSQL database

### Monitoring Execution

- View task execution logs in the Airflow web interface
- Monitor task status (success, failure, retry)
- Review XCom data to inspect intermediate results

## Data Schema

The pipeline transforms unstructured text into the following structured schema:

| Field | Type | Description |
|-------|------|-------------|
| record_id | String | Unique identifier for the record |
| entity_name | String | Primary entity name extracted from text |
| entity_type | String | Classification: customer, applicant, reviewer, supporter, or other |
| numerical_value | Decimal (optional) | Monetary or numerical value extracted |
| confidence_score | Float | Extraction confidence (0.0 to 1.0) |
| source_type | String | Original data source type |
| extracted_metadata | JSON | Additional extracted metadata (email, phone, dates, IDs, etc.) |

## LLM Prompting Methodology

The transformation process uses a structured system prompt that:

1. Defines the expert role (data auditor and extraction specialist)
2. Specifies the exact output format (pure JSON only)
3. Provides the target schema definition
4. Includes detailed extraction guidelines for each field
5. Instructs on handling missing or unclear information

The prompt is designed to minimize hallucination and ensure consistent output formatting by explicitly requesting JSON-only responses without markdown or explanatory text.

## Database Access

To query the loaded data directly:

```bash
docker-compose exec postgres psql -U airflow -d etl_db
```

Example queries:

```sql
SELECT COUNT(*) FROM structured_records;
SELECT * FROM structured_records ORDER BY confidence_score DESC LIMIT 10;
SELECT entity_type, COUNT(*) FROM structured_records GROUP BY entity_type;
```

## Development

### Local Development Without Docker

For local development without Docker:

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables in your shell or `.env` file

3. For SQLite instead of PostgreSQL, set in `.env`:
```bash
DATABASE_TYPE=sqlite
DATABASE_PATH=etl_data.db
```

4. Run modules directly:
```python
from scripts.extract import extract_data
from scripts.transform import transform_data_with_llm
from scripts.load import load_records_to_database

raw_records = extract_data()
structured_records = transform_data_with_llm(raw_records)
load_records_to_database(structured_records)
```

### Adding Custom Data Sources

To add custom data sources, modify `scripts/extract.py`:

1. Implement a new extraction function
2. Update `extract_data()` to route to your new function
3. Ensure output matches the expected format: list of dictionaries with at least a `text` field

### Modifying the Schema

To change the output schema:

1. Update the `StructuredRecord` class in `scripts/schema.py`
2. Regenerate the database table (drop existing table or use migrations)
3. Update the system prompt in `scripts/transform.py` to reflect schema changes

## Troubleshooting

### Airflow containers fail to start

- Verify Docker has sufficient resources (4GB RAM minimum)
- Check that ports 8080 and 5432 are not in use
- Review container logs: `docker-compose logs airflow-webserver`

### LLM transformation failures

- Verify API key is correctly set in `.env` file
- Check API key validity and quota limits
- Review transformation task logs for specific error messages

### Database connection errors

- Ensure PostgreSQL container is healthy: `docker-compose ps`
- Verify database credentials match in `.env` and `docker-compose.yml`
- Check network connectivity between containers

### Import errors in Airflow

- Verify `scripts/` directory is properly mounted in `docker-compose.yml`
- Check that all `__init__.py` files are present
- Review Airflow logs for specific import path issues

## License

This project is provided as-is for demonstration and development purposes.

