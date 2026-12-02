from src.config import Config
from src.logger import get_logger
from src.transformer import StarSchemaTransformer
from src.database import MySQLDatabaseManager

logger = get_logger("main")

def main():
    logger.info("=== Starting Salary Star Schema ETL Pipeline ===")
    
    transformer = StarSchemaTransformer(Config.RAW_CSV_PATH)
    tables = transformer.transform()
    transformer.save_to_csv(Config.OUTPUT_DIR)

    db = MySQLDatabaseManager()
    db.init_database()
    db.load_star_schema(tables)

    query = """
    WITH RankedSalaries AS (
        SELECT 
            t.work_year,
            c.company_location,
            ROUND(AVG(f.salary_in_usd), 2) AS avg_salary_usd,
            RANK() OVER (PARTITION BY t.work_year ORDER BY AVG(f.salary_in_usd) DESC) AS rnk
        FROM Fact_Salaries f
        JOIN Dim_Job j ON f.job_id = j.job_id
        JOIN Dim_Company c ON f.company_id = c.company_id
        JOIN Dim_Time t ON f.time_id = t.time_id
        WHERE j.job_title = 'Data Engineer'
        GROUP BY t.work_year, c.company_location
    )
    SELECT work_year, company_location, avg_salary_usd
    FROM RankedSalaries
    WHERE rnk = 1
    ORDER BY work_year DESC;
    """
    result = db.run_query(query)
    logger.info(f"Top Data Engineer Locations per Year:\n{result.to_string(index=False)}")
    logger.info("=== Pipeline Finished Successfully ===")

if __name__ == "__main__":
    main()
