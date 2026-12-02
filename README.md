# 📊 Data Science Salaries — Star Schema ETL Pipeline

An end-to-end, modular **ETL (Extract, Transform, Load)** data engineering pipeline built with **Python (Pandas, SQLAlchemy)** and **MySQL**. It transforms raw global Data Science & AI salary records into a normalized **Star Schema Data Warehouse** for fast analytical querying and BI reporting.

---

## 🏗️ Architecture & Data Model

The pipeline extracts raw CSV records (`13,972` rows), deduplicates dimension attributes, generates surrogate keys, and loads a **1 Fact + 4 Dimensions** Star Schema into MySQL with enforced Primary and Foreign Key constraints.

```text
                       +-------------------+

                       |      dim_job      |
                       |-------------------|
                       | job_id (PK)       |
                       | job_title         |
                       | experience_level  |
                       | employment_type   |
                       +---------+---------+
                                 |
+-------------------+            |            +--------------------+

|    dim_company    |            |            |    dim_employee    |
|-------------------|            v            |--------------------|
| company_id (PK)   |----->+-----------+      | employee_id (PK)   |
| company_location  |      |   fact_   |      | employee_residence |
| company_size      |      | salaries  |<-----|                    |
+-------------------+      |-----------|      +--------------------+

                           | salary_id |
                           | job_id(FK)|
+-------------------+      | comp_id   |

|     dim_time      |      | emp_id    |
|-------------------|----->| time_id   |
| time_id (PK)      |      | salary    |
| work_year         |      | currency  |
+-------------------+      | usd_sal   |

                           | remote_%  |
                           +-----------+
```

---

## 📁 Project Structure

```text
salary_star_schema_etl/
│
├── .env                  # Database credentials (excluded from Git)
├── .gitignore            # Ignored files & folders
├── README.md             # Project documentation
├── requirements.txt      # Python dependencies
├── main.py               # ETL pipeline orchestrator
│
├── data/
│   └── salaries.csv      # Raw input dataset
│
├── logs/                 # Execution logs (auto-generated)
│   └── etl.log
│
├── output/               # Star Schema CSV backups (auto-generated)
│
├── src/                  # Core modular source code
│   ├── __init__.py
│   ├── config.py         # Pathlib & environment configuration
│   ├── logger.py         # Centralized file & console logging
│   ├── transformer.py    # Star Schema transformation logic
│   └── database.py       # MySQL DDL/DML & constraint management
│
└── tests/                # Automated unit tests
    ├── __init__.py
    └── test_transformer.py
```

---

## 🛠️ Tech Stack

* **Language:** Python 3.10+
* **Data Processing:** Pandas
* **Database & ORM:** MySQL 8.0+, SQLAlchemy, PyMySQL
* **File & Config Management:** `pathlib.Path`, `python-dotenv`
* **Testing & Logging:** `pytest`, Python `logging`

---

## 🚀 Setup & Execution

### 1. Clone the Repository & Create Virtual Environment

```bash
git clone https://github.com/Om-Chaudhary9137/salary-star-schema-etl.git
cd salary_star_schema_etl
python -m venv .venv
source .venv/bin/activate      # On Windows: .venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the root directory and add your MySQL credentials:

```env
DB_USER=root
DB_PASS=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=salary_db
```

### 4. Run Unit Tests

Verify data transformation and schema integrity before loading:

```bash
pytest -v
```

### 5. Run the ETL Pipeline

Place `salaries.csv` inside the `data/` folder and execute:

```bash
python main.py
```

---

## 📈 Sample Analytical Output

After loading the Star Schema into MySQL, `main.py` executes an analytical query using Window Functions (`RANK()`) to find the highest-paying company location for **Data Engineers** each year:

| Work Year | Company Location | Average Salary (USD) |
| :---: | :---: | :---: |
| **2024** | **CA** | \$190,662.58 |
| **2023** | **US** | \$155,282.66 |
| **2022** | **PR** | \$167,500.00 |
| **2021** | **US** | \$124,401.43 |
| **2020** | **US** | \$133,700.00 |

---

## 🛡️ Best Practices Implemented

* **Cross-Platform Path Handling:** Uses `pathlib.Path` for OS-independent file operations.
* **Credential Security:** URL-encodes special characters in passwords via `urllib.parse.quote_plus` and isolates secrets in `.env`.
* **Data Integrity:** Enforces Primary Keys on all dimensions and Foreign Key constraints on the fact table.
* **Observability:** Logs every ETL stage with timestamps to both console and `logs/etl.log`.
