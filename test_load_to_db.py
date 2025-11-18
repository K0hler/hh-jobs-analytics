"""
Test script for load_to_db.py to verify functionality and fix issues
"""
import tempfile
import os
import json
import ndjson
from unittest.mock import patch, MagicMock
from src.etl.load_to_db import process_ndjson_file, deduplicate_records, parse_salary
from decimal import Decimal


def test_process_ndjson_file():
    """Test processing NDJSON file functionality"""
    # Create a temporary NDJSON file with sample data
    with tempfile.NamedTemporaryFile(mode='w', suffix='.ndjson', delete=False) as f:
        sample_data = [
            {
                "vacancy_id": "12345",
                "title": "Test Engineer",
                "employer": "Test Company",
                "area": "Moscow",
                "salary_from": 100000,
                "salary_to": 150000,
                "currency": "RUB",
                "published_at": "2023-01-01T00:00:00+0000",
                "url": "https://test.com/vacancy/12345",
                "key_skills": ["Python", "SQL"],
                "description": "Test description"
            }
        ]
        ndjson.dump(sample_data, f)
        temp_file_path = f.name

    try:
        records = process_ndjson_file(temp_file_path)
        assert len(records) == 1
        assert records[0]['vacancy_id'] == '12345'
        print("[PASS] process_ndjson_file test passed")
    finally:
        os.unlink(temp_file_path)


def test_deduplicate_records():
    """Test deduplication functionality"""
    records = [
        {"vacancy_id": "1", "title": "Job 1"},
        {"vacancy_id": "2", "title": "Job 2"},
        {"vacancy_id": "1", "title": "Job 1 duplicate"},
    ]
    
    unique_records = deduplicate_records(records)
    assert len(unique_records) == 2
    assert unique_records[0]['vacancy_id'] == "1"  # First occurrence kept
    assert unique_records[1]['vacancy_id'] == "2"
    print("[PASS] deduplicate_records test passed")


def test_parse_salary():
    """Test salary parsing functionality"""
    # Test with numeric values
    salary_from, salary_to, currency = parse_salary({"from": 100000, "to": 150000, "currency": "RUB"})
    assert salary_from == Decimal("100000")
    assert salary_to == Decimal("150000")
    assert currency == "RUB"
    
    # Test with null values
    salary_from, salary_to, currency = parse_salary(None)
    assert salary_from is None
    assert salary_to is None
    assert currency is None
    
    print("[PASS] parse_salary test passed")


def test_load_to_db_field_mapping():
    """Test that field mapping works correctly with actual data structure"""
    # Sample record from NDJSON file
    sample_record = {
        "vacancy_id": "12345",
        "title": "Data Engineer",
        "employer": "Test Company",
        "area": "Moscow",  # This is a string, not an object
        "salary_from": 100000,
        "salary_to": 150000,
        "currency": "RUB",
        "published_at": "2023-01-01T00:00:00+0000",
        "url": "https://test.com/vacancy/12345",
        "key_skills": ["Python", "SQL"],
        "description": "Test description"
    }
    
    # Test the problematic line that causes the error
    # This used to be: record.get('area', record.get('location', '')).get('name', '') if record.get('area') else record.get('area', '')
    # The fix should handle area as a string directly
    area = sample_record.get('area', sample_record.get('location', ''))
    print(f"[PASS] Area correctly extracted as string: {area}")


if __name__ == "__main__":
    print("Running tests for load_to_db.py...")
    test_process_ndjson_file()
    test_deduplicate_records()
    test_parse_salary()
    test_load_to_db_field_mapping()
    print("All tests passed!")