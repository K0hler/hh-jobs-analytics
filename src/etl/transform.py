"""
ETL Transformation Module for HH Jobs Analytics

This module handles the transformation of raw job listing data from HH.ru.
It includes functions to normalize locations, extract skills, and normalize
employment types and experience levels.
"""
import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import ndjson
import pandas as pd


# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def extract_skills_from_description(description: str) -> List[str]:
    """
    Extract skills from job description using common patterns.

    Args:
        description: Job description text

    Returns:
        List of extracted skills
    """
    if not description:
        return []

    # Common skills patterns in Russian and English
    skill_patterns = [
        # Programming languages
        r'python', r'java', r'javascript', r'js', r'c#', r'c\+\+', r'php', r'go', r'rust',
        r'scala', r'kotlin', r'r', r'matlab', r'sql', r'nosql', r'bash', r'powershell',

        # Databases
        r'postgresql', r'mysql', r'mongodb', r'redis', r'elasticsearch', r'influxdb',

        # Big Data & Analytics
        r'hadoop', r'spark', r'hive', r'pig', r'kafka', r'flink', r'storm',

        # Cloud Platforms
        r'aws', r'azure', r'gcp', r'google cloud', r'cloud',

        # Data Tools
        r'airflow', r'docker', r'kubernetes', r'k8s', r'jenkins', r'git', r'github',
        r'gitlab', r'ci/cd', r'tensorflow', r'pytorch', r'pandas', r'numpy', r'scikit-learn',

        # Business Intelligence
        r'power bi', r'looker', r'qlik', r'superset', r'metabase', r'tableau',

        # ETL/ELT Tools
        r'etl', r'elt', r'streamsets', r'talend', r'informatica', r'datastage',

        # Frameworks
        r'django', r'flask', r'fastapi', r'express', r'spring', r'laravel',

        # Other Tech Skills
        r'api', r'rest', r'restful', r'grpc', r'microservices', r'devops', r'linux',
        r'unix', r'ansible', r'terraform', r'prometheus', r'grafana', r'nginx'
    ]

    # Normalize description for matching
    normalized_desc = description.lower()
    found_skills = set()

    for pattern in skill_patterns:
        # Match whole words or common variations
        matches = re.findall(r'\b' + pattern + r'\b', normalized_desc)
        for match in matches:
            # Normalize the match to standard form
            normalized_skill = match.replace(' ', '').replace('-', '').lower()
            found_skills.add(normalized_skill.title())

    return sorted(list(found_skills))


def normalize_location(location: str) -> str:
    """
    Normalize location by extracting main city from detailed location info.

    Examples:
    - "Москва, м. Тверская" -> "Москва"
    - "Санкт-Петербург" -> "Санкт-Петербург"
    - "Новосибирск, Ленинский район" -> "Новосибирск"

    Args:
        location: Raw location string

    Returns:
        Normalized location (city name)
    """
    if not location:
        return ""

    # Extract city by splitting on common delimiters and taking the first part
    location = location.strip()

    # Common delimiters that separate city from area info
    delimiters = [',', ';', ' - ', ' – ', '(']

    for delimiter in delimiters:
        if delimiter in location:
            # Take only the first part before the delimiter
            main_location = location.split(delimiter)[0].strip()
            return main_location

    # If no delimiters found, return the original location
    return location


def normalize_employment_type(employment_type: Optional[str]) -> Optional[str]:
    """
    Normalize employment type to standard values.

    Args:
        employment_type: Raw employment type string

    Returns:
        Normalized employment type
    """
    if not employment_type:
        return None

    # Normalize to lowercase for comparison
    employment_type_lower = employment_type.lower()

    # Map various representations to standard values
    if any(term in employment_type_lower for term in ['полная', 'full', 'fulltime', 'full-time']):
        return 'full_time'
    elif any(term in employment_type_lower for term in ['частичная', 'part', 'parttime', 'part-time', 'flexible']):
        return 'part_time'
    elif any(term in employment_type_lower for term in ['проект', 'project', 'freelance', 'внештат']):
        return 'contract'
    elif any(term in employment_type_lower for term in ['стажировка', 'intern', 'internship']):
        return 'internship'
    elif any(term in employment_type_lower for term in ['удаленная', 'удалённая', 'remote', 'удалённо']):
        return 'remote'
    else:
        return employment_type_lower


def normalize_experience(experience: Optional[str]) -> Optional[str]:
    """
    Normalize experience level to standard values.

    Args:
        experience: Raw experience string

    Returns:
        Normalized experience level
    """
    if not experience:
        return None

    # Normalize to lowercase for comparison
    experience_lower = experience.lower()

    # Map various representations to standard values
    if any(term in experience_lower for term in ['нет опыта', 'junior', 'младший', 'jun', 'beginner', 'entry', 'student']):
        return 'no_experience'
    elif any(term in experience_lower for term in ['1-3', '2-4', '3-6', 'middle', 'regular', 'средний', 'mid']):
        return 'middle'
    elif any(term in experience_lower for term in ['3-6', '6-10', 'senior', 'старший', 'lead', 'sen']):
        return 'senior'
    elif any(term in experience_lower for term in ['руководитель', 'lead', 'head', 'director', 'менеджер']):
        return 'lead'
    else:
        return experience_lower


def transform_one(record: Dict[str, Any]) -> Dict[str, Any]:
    """
    Transform a single job record by normalizing fields and extracting skills.

    Args:
        record: Raw job record dictionary

    Returns:
        Transformed job record dictionary
    """
    # Create a copy of the record to avoid modifying the original
    transformed = record.copy()

    # Normalize location
    raw_location = record.get('area') or record.get('location', '')
    transformed['area_normalized'] = normalize_location(raw_location)

    # Extract and normalize skills from description and key_skills
    description = record.get('description', '')
    key_skills = record.get('key_skills', [])

    # Get skills from description
    skills_from_description = extract_skills_from_description(description)

    # Combine all skills and normalize (remove duplicates)
    all_skills = set()
    for skill in key_skills:
        if isinstance(skill, dict):
            skill_name = skill.get('name', skill.get('value', ''))
        elif isinstance(skill, str):
            skill_name = skill
        else:
            skill_name = str(skill)
        if skill_name:
            all_skills.add(skill_name.strip().lower())

    # Add skills extracted from description
    for skill in skills_from_description:
        all_skills.add(skill.lower())

    # Store final normalized skills list
    transformed['skills_normalized'] = [skill.title() for skill in sorted(list(all_skills)) if skill.strip()]

    # Normalize employment type if exists
    employment_type = record.get('employment_type')
    if employment_type:
        transformed['employment_type_normalized'] = normalize_employment_type(employment_type)
    else:
        transformed['employment_type_normalized'] = None

    # Normalize experience if exists
    experience = record.get('experience', record.get('experience_level', ''))
    if experience:
        transformed['experience_normalized'] = normalize_experience(experience)
    else:
        transformed['experience_normalized'] = None

    # Normalize salary fields
    salary_from = record.get('salary_from')
    salary_to = record.get('salary_to')
    currency = record.get('currency')

    # Handle salary values - treat only None/missing as None, but keep 0 as 0
    transformed['salary_from_normalized'] = int(salary_from) if salary_from is not None else None
    transformed['salary_to_normalized'] = int(salary_to) if salary_to is not None else None
    transformed['currency_normalized'] = currency.upper() if currency else None

    return transformed


def get_ndjson_files(data_dir: str = "data/raw") -> List[str]:
    """
    Get all .ndjson files from the data directory.

    Args:
        data_dir: Path to directory containing NDJSON files

    Returns:
        List of NDJSON file paths
    """
    data_path = Path(data_dir)
    if not data_path.exists():
        logger.warning(f"Data directory {data_dir} does not exist")
        return []

    ndjson_files = list(data_path.glob("*.ndjson"))
    return [str(file_path) for file_path in ndjson_files]


def transform_all(data_dir: str = "data/raw", output_path: str = "data/processed/vacancies.parquet") -> None:
    """
    Transform all NDJSON files in the data directory and save to parquet.

    Args:
        data_dir: Path to directory containing NDJSON files
        output_path: Path to save the output parquet file
    """
    logger.info("Starting transformation process...")

    # Get all NDJSON files
    ndjson_files = get_ndjson_files(data_dir)

    if not ndjson_files:
        logger.warning(f"No NDJSON files found in {data_dir}")
        return

    logger.info(f"Found {len(ndjson_files)} NDJSON files to process: {ndjson_files}")

    # Process all files
    all_records = []
    total_raw_records = 0
    total_duplicate_records = 0

    for file_path in ndjson_files:
        logger.info(f"Processing file: {file_path}")

        # Try to read with utf-8 first, with error handling for encoding issues
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                raw_records = ndjson.load(f)
            logger.info(f"Successfully read file with utf-8 encoding (with error replacement)")
        except UnicodeDecodeError:
            # If utf-8 fails, try other encodings
            raw_records = None
            for encoding in ['cp1251', 'latin-1']:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        raw_records = ndjson.load(f)
                    logger.info(f"Successfully read file with {encoding} encoding")
                    break
                except UnicodeDecodeError:
                    continue

            if raw_records is None:
                logger.error(f"Could not read file {file_path} with any encoding")
                continue

        logger.info(f"File {file_path} contains {len(raw_records)} records")
        total_raw_records += len(raw_records)

        # Track duplicate IDs to remove them
        seen_ids = set()
        unique_records = []

        for record in raw_records:
            vacancy_id = record.get('vacancy_id') or record.get('id')

            if vacancy_id and vacancy_id in seen_ids:
                total_duplicate_records += 1
                continue  # Skip duplicate

            seen_ids.add(vacancy_id)
            unique_records.append(record)

        # Transform unique records
        transformed_records = []
        for record in unique_records:
            try:
                transformed_record = transform_one(record)
                transformed_records.append(transformed_record)
            except Exception as e:
                logger.warning(f"Error transforming record {record.get('vacancy_id', 'unknown')}: {e}")
                continue

        all_records.extend(transformed_records)

    # Log initial counts
    logger.info(f"Total raw records: {total_raw_records}")
    logger.info(f"Total duplicate records removed: {total_duplicate_records}")
    logger.info(f"Records after deduplication: {total_raw_records - total_duplicate_records}")
    logger.info(f"Final records after transformation: {len(all_records)}")

    # Create DataFrame from transformed records
    if all_records:
        df = pd.DataFrame(all_records)

        # Ensure output directory exists
        output_path_obj = Path(output_path)
        output_path_obj.parent.mkdir(parents=True, exist_ok=True)

        # Save to parquet
        df.to_parquet(output_path, index=False, engine='pyarrow')
        logger.info(f"Successfully saved transformed data to {output_path}")
        logger.info(f"Final dataset contains {len(df)} records")
        logger.info(f"Dataset columns: {list(df.columns)}")
    else:
        logger.warning("No records to save after transformation")


if __name__ == "__main__":
    # Run the transformation pipeline
    transform_all()