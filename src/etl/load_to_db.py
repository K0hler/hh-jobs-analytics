import os
import json
import ndjson
import re
from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Set, Tuple
import sys

# Add the project root to the Python path to resolve the ModuleNotFoundError
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from src.db.models import Base, Vacancy, Skill
from dotenv import load_dotenv


# Load environment variables
load_dotenv()


def get_database_url() -> str:
    """
    Get database URL from environment variables.
    Falls back to SQLite for local development if PostgreSQL vars are not set.
    """
    postgres_host = os.getenv('POSTGRES_HOST')
    postgres_db = os.getenv('POSTGRES_DB')
    postgres_user = os.getenv('POSTGRES_USER')
    postgres_password = os.getenv('POSTGRES_PASSWORD')
    postgres_port = os.getenv('POSTGRES_PORT', '5432')
    
    if all([postgres_host, postgres_db, postgres_user, postgres_password]):
        return f"postgresql://{postgres_user}:{postgres_password}@{postgres_host}:{postgres_port}/{postgres_db}"
    else:
        # Default to SQLite for local development
        db_path = os.getenv('SQLITE_DB_PATH', 'jobs.db')
        return f"sqlite:///{db_path}"


def create_db_engine():
    """Create database engine and return session maker."""
    database_url = get_database_url()
    engine = create_engine(database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return engine, SessionLocal


def parse_salary(salary_str: str) -> Tuple[Decimal, Decimal, str]:
    """
    Parse salary string and extract numeric values and currency.
    
    Args:
        salary_str: Raw salary string
        
    Returns:
        Tuple of (salary_from, salary_to, currency)
    """
    if not salary_str or salary_str == "null":
        return None, None, None
    
    # Handle cases where salary is a dictionary or similar structure
    if isinstance(salary_str, dict):
        salary_from = salary_str.get('from')
        salary_to = salary_str.get('to')
        currency = salary_str.get('currency')
        return (
            Decimal(str(salary_from)) if salary_from is not None else None,
            Decimal(str(salary_to)) if salary_to is not None else None,
            currency
        )
    
    # If it's already a string, try to parse it
    # This handles cases like "50000-80000 RUB" or similar
    match = re.search(r'(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*([A-Z]+)', str(salary_str))
    if match:
        salary_from = Decimal(match.group(1))
        salary_to = Decimal(match.group(2))
        currency = match.group(3)
        return salary_from, salary_to, currency
    
    # Handle cases like "from 50000 RUB" or "to 80000 RUB"
    from_match = re.search(r'from\s+(\d+(?:\.\d+)?)\s*([A-Z]+)', str(salary_str), re.IGNORECASE)
    to_match = re.search(r'to\s+(\d+(?:\.\d+)?)\s*([A-Z]+)', str(salary_str), re.IGNORECASE)
    
    salary_from = None
    salary_to = None
    currency = None
    
    if from_match:
        salary_from = Decimal(from_match.group(1))
        currency = from_match.group(2)
    
    if to_match:
        salary_to = Decimal(to_match.group(1))
        currency = to_match.group(2)
    
    # If we only got currency from one match, use it
    if not currency and (salary_from or salary_to):
        # Try to find currency in the original string
        currency_match = re.search(r'([A-Z]{3})', str(salary_str))
        if currency_match:
            currency = currency_match.group(1)
    
    return salary_from, salary_to, currency


def get_ndjson_files(data_dir: str = "data/raw") -> List[str]:
    """Get all .ndjson files from the data directory."""
    files = []
    for file in os.listdir(data_dir):
        if file.endswith('.ndjson'):
            files.append(os.path.join(data_dir, file))
    return files


def process_ndjson_file(file_path: str) -> List[Dict]:
    """Read and process a single ndjson file."""
    records = []
    with open(file_path, 'r', encoding='utf-8') as f:
        data = ndjson.load(f)
        records.extend(data)
    return records


def deduplicate_records(records: List[Dict]) -> List[Dict]:
    """Remove duplicate records based on vacancy_id."""
    seen_ids = set()
    unique_records = []
    
    for record in records:
        # Handle both 'id' and 'vacancy_id' fields that might exist in the data
        vacancy_id = record.get('id') or record.get('vacancy_id')
        if vacancy_id and vacancy_id not in seen_ids:
            seen_ids.add(vacancy_id)
            unique_records.append(record)
    
    return unique_records


def load_data_to_db():
    """Main function to load data from ndjson files to database."""
    print("Starting data loading process...")
    
    # Create database engine and session
    engine, SessionLocal = create_db_engine()
    
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    # Get all ndjson files
    ndjson_files = get_ndjson_files()
    if not ndjson_files:
        print("No ndjson files found in data/raw directory")
        return
    
    print(f"Found {len(ndjson_files)} ndjson files to process")
    
    # Collect all records from all files
    all_records = []
    for file_path in ndjson_files:
        print(f"Processing file: {file_path}")
        records = process_ndjson_file(file_path)
        all_records.extend(records)
    
    print(f"Total records collected: {len(all_records)}")
    
    # Deduplicate records
    unique_records = deduplicate_records(all_records)
    print(f"Unique records after deduplication: {len(unique_records)}")
    
    # Process records and save to database
    session = SessionLocal()
    try:
        processed_count = 0
        vacancy_ids = set()
        
        for record in unique_records:
            # Handle both 'id' and 'vacancy_id' fields that might exist in the data
            vacancy_id = record.get('id') or record.get('vacancy_id')
            
            # Skip if we've already processed this vacancy
            if vacancy_id in vacancy_ids:
                continue
            
            # Extract fields
            title = record.get('title', record.get('name', ''))
            employer = record.get('employer', record.get('company', ''))
            # Handle area as string directly, not as object with .get() method
            area = record.get('area', record.get('location', ''))
            description = record.get('description', record.get('snippet', ''))
            url = record.get('url', '')
            published_at_str = record.get('published_at', record.get('created_at', ''))
            scraped_at_str = record.get('scraped_at', datetime.now().isoformat())
            
            # Parse salary - handle both new and old field names
            # If 'salary' field exists as dict, use it; otherwise construct from individual fields
            salary_field = record.get('salary')
            if salary_field and isinstance(salary_field, dict):
                salary_from, salary_to, currency = parse_salary(salary_field)
            else:
                # Get individual salary fields
                salary_from_raw = record.get('salary_from')
                salary_to_raw = record.get('salary_to')
                currency_raw = record.get('currency')
                
                # Convert to Decimal if they exist
                salary_from = Decimal(str(salary_from_raw)) if salary_from_raw is not None else None
                salary_to = Decimal(str(salary_to_raw)) if salary_to_raw is not None else None
                currency = currency_raw
            
            # Convert dates
            try:
                published_at = datetime.fromisoformat(published_at_str.replace('Z', '+00:00'))
            except ValueError:
                published_at = datetime.now()
            
            try:
                scraped_at = datetime.fromisoformat(scraped_at_str.replace('Z', '+00:00'))
            except ValueError:
                scraped_at = datetime.now()
            
            # Create vacancy object
            vacancy = Vacancy(
                id=vacancy_id,
                title=title,
                employer=employer,
                area=area,
                salary_from=salary_from,
                salary_to=salary_to,
                currency=currency,
                published_at=published_at,
                description=description,
                url=url,
                scraped_at=scraped_at
            )
            
            # Handle skills if present in the record
            skills_data = record.get('skills', record.get('key_skills', []))
            if skills_data:
                for skill_item in skills_data:
                    # Handle both string skills and skill objects
                    if isinstance(skill_item, str):
                        skill_name = skill_item
                    else:
                        skill_name = skill_item.get('name', skill_item.get('value', ''))
                    
                    if skill_name:
                        # Check if skill already exists, otherwise create it
                        skill = session.query(Skill).filter(Skill.name == skill_name).first()
                        if not skill:
                            skill = Skill(name=skill_name)
                            session.add(skill)
                        
                        # Add skill to vacancy (many-to-many relationship will be handled automatically)
                        if skill not in vacancy.skills:
                            vacancy.skills.append(skill)
            
            # Add vacancy to session
            try:
                session.merge(vacancy)  # Use merge to handle possible updates
                session.commit()
                processed_count += 1
                vacancy_ids.add(vacancy_id)
                
                if processed_count % 100 == 0:
                    print(f"Processed {processed_count} vacancies...")
            except IntegrityError:
                session.rollback()
                print(f"Skipping duplicate vacancy with ID: {vacancy_id}")
            except Exception as e:
                session.rollback()
                print(f"Error processing vacancy {vacancy_id}: {e}")
        
        print(f"Successfully processed {processed_count} vacancies out of {len(unique_records)} unique records")
        
    except Exception as e:
        session.rollback()
        print(f"Error during data loading: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    load_data_to_db()