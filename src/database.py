import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from src.config import Config
from src.logger import get_logger

logger = get_logger(__name__)

class MySQLDatabaseManager:
    def __init__(self):
        self.engine = None

    def init_database(self):
        try:
            root_engine = create_engine(Config.ROOT_DB_URL)
            with root_engine.connect() as conn:
                conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME};"))
            self.engine = create_engine(Config.DB_URL)
            logger.info(f"Database '{Config.DB_NAME}' initialized successfully.")
        except SQLAlchemyError as e:
            logger.exception("Database initialization failed!")
            raise e

    def load_star_schema(self, tables: dict[str, pd.DataFrame]):
        try:
            with self.engine.begin() as conn:
                conn.execute(text("DROP TABLE IF EXISTS Fact_Salaries;"))
                for table_name in ["Dim_Job", "Dim_Company", "Dim_Employee", "Dim_Time"]:
                    conn.execute(text(f"DROP TABLE IF EXISTS {table_name};"))

            for name, df in tables.items():
                df.to_sql(name, con=self.engine, if_exists='replace', index=False)
                logger.info(f"Loaded {len(df)} rows into table '{name}'.")

            with self.engine.begin() as conn:
                conn.execute(text("ALTER TABLE Dim_Job ADD PRIMARY KEY (job_id);"))
                conn.execute(text("ALTER TABLE Dim_Company ADD PRIMARY KEY (company_id);"))
                conn.execute(text("ALTER TABLE Dim_Employee ADD PRIMARY KEY (employee_id);"))
                conn.execute(text("ALTER TABLE Dim_Time ADD PRIMARY KEY (time_id);"))
                conn.execute(text("ALTER TABLE Fact_Salaries ADD PRIMARY KEY (salary_id);"))

                conn.execute(text("""
                    ALTER TABLE Fact_Salaries
                    ADD CONSTRAINT fk_job FOREIGN KEY (job_id) REFERENCES Dim_Job(job_id),
                    ADD CONSTRAINT fk_company FOREIGN KEY (company_id) REFERENCES Dim_Company(company_id),
                    ADD CONSTRAINT fk_employee FOREIGN KEY (employee_id) REFERENCES Dim_Employee(employee_id),
                    ADD CONSTRAINT fk_time FOREIGN KEY (time_id) REFERENCES Dim_Time(time_id);
                """))
            logger.info("Primary and Foreign key constraints applied successfully.")
        except SQLAlchemyError as e:
            logger.exception("Failed while loading Star Schema into MySQL!")
            raise e

    def run_query(self, sql_query: str) -> pd.DataFrame:
        return pd.read_sql(sql_query, con=self.engine)
