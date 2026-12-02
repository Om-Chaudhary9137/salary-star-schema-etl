import pandas as pd
import pytest
from src.transformer import StarSchemaTransformer

@pytest.fixture
def sample_csv(tmp_path):
    """Test ke liye temporary sample CSV banayein."""
    data = pd.DataFrame([
        {
            "work_year": 2024, "experience_level": "SE", "employment_type": "FT",
            "job_title": "Data Engineer", "salary": 150000, "salary_currency": "USD",
            "salary_in_usd": 150000, "employee_residence": "US", "remote_ratio": 100,
            "company_location": "US", "company_size": "M"
        },
        {
            "work_year": 2024, "experience_level": "SE", "employment_type": "FT",
            "job_title": "Data Engineer", "salary": 180000, "salary_currency": "USD",
            "salary_in_usd": 180000, "employee_residence": "US", "remote_ratio": 0,
            "company_location": "US", "company_size": "M"
        }
    ])
    file_path = tmp_path / "test_salaries.csv"
    data.to_csv(file_path, index=False)
    return file_path

def test_star_schema_transformation(sample_csv):
    transformer = StarSchemaTransformer(sample_csv)
    tables = transformer.transform()

    # Check sabhi 5 tables bani hain ya nahi
    assert set(tables.keys()) == {"Dim_Job", "Dim_Company", "Dim_Employee", "Dim_Time", "Fact_Salaries"}

    # Duplicate job/company/time records deduplicate hone chahiye (2 rows -> 1 unique dim record)
    assert len(tables["Dim_Job"]) == 1
    assert len(tables["Dim_Company"]) == 1
    assert len(tables["Dim_Time"]) == 1

    # Fact table me saari 2 rows honi chahiye aur koi Foreign Key NULL nahi honi chahiye
    fact = tables["Fact_Salaries"]
    assert len(fact) == 2
    assert fact[["job_id", "company_id", "employee_id", "time_id"]].isnull().sum().sum() == 0

def test_missing_file_raises_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        StarSchemaTransformer(tmp_path / "non_existent.csv")
