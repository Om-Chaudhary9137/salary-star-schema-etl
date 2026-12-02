from pathlib import Path
import pandas as pd
from src.logger import get_logger

logger = get_logger(__name__)

class StarSchemaTransformer:
    def __init__(self, csv_path: Path):
        if not csv_path.exists():
            logger.error(f"Input CSV file missing at: {csv_path}")
            raise FileNotFoundError(f"Input file nahi mili: {csv_path}")
        self.csv_path = csv_path
        self.tables = {}

    def transform(self) -> dict[str, pd.DataFrame]:
        logger.info(f"Reading raw data from {self.csv_path}")
        df = pd.read_csv(self.csv_path)
        logger.info(f"Loaded {len(df)} raw records.")

        # 1. Dim_Job
        dim_job = df[['job_title', 'experience_level', 'employment_type']].drop_duplicates().reset_index(drop=True)
        # Create Sarrogate key
        dim_job['job_id'] = dim_job.index + 1
        # Columns Order define
        dim_job = dim_job[['job_id', 'job_title', 'experience_level', 'employment_type']]

        # 2. Dim_Company
        dim_company = df[['company_location', 'company_size']].drop_duplicates().reset_index(drop=True)
        dim_company['company_id'] = dim_company.index + 1
        dim_company = dim_company[['company_id', 'company_location', 'company_size']]

        # 3. Dim_Employee
        dim_employee = df[['employee_residence']].drop_duplicates().reset_index(drop=True)
        dim_employee['employee_id'] = dim_employee.index + 1
        dim_employee = dim_employee[['employee_id', 'employee_residence']]

        # 4. Dim_Time
        dim_time = df[['work_year']].drop_duplicates().reset_index(drop=True)
        dim_time['time_id'] = dim_time.index + 1
        dim_time = dim_time[['time_id', 'work_year']]

        # 5. Fact_Salaries
        fact = (
            df.merge(dim_job, on=['job_title', 'experience_level', 'employment_type'], how='left')
              .merge(dim_company, on=['company_location', 'company_size'], how='left')
              .merge(dim_employee, on=['employee_residence'], how='left')
              .merge(dim_time, on=['work_year'], how='left')
        )
        fact['salary_id'] = fact.index + 1
        fact_salaries = fact[[
            'salary_id', 'job_id', 'company_id', 'employee_id', 'time_id',
            'salary', 'salary_currency', 'salary_in_usd', 'remote_ratio'
        ]]

        self.tables = {
            "Dim_Job": dim_job,
            "Dim_Company": dim_company,
            "Dim_Employee": dim_employee,
            "Dim_Time": dim_time,
            "Fact_Salaries": fact_salaries
        }
        logger.info("Star Schema transformation completed successfully.")
        return self.tables

    def save_to_csv(self, output_dir: Path):
        output_dir.mkdir(parents=True, exist_ok=True)
        for name, table_df in self.tables.items():
            table_df.to_csv(output_dir / f"{name}.csv", index=False)
        logger.info(f"Backup CSV files exported to {output_dir}")
