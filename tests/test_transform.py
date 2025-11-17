import pytest
import pandas as pd
from src.etl.transform import (
    extract_skills_from_description,
    normalize_location,
    normalize_employment_type,
    normalize_experience,
    transform_one
)


class TestSalaryParsing:
    """Tests for salary parsing and normalization functions"""
    
    def test_transform_one_salary_normalization(self):
        """Test salary normalization in transform_one function"""
        # Test with valid salary values
        record = {
            'salary_from': '100000',
            'salary_to': '150000',
            'currency': 'rub'
        }
        
        result = transform_one(record)
        
        assert result['salary_from_normalized'] == 100000
        assert result['salary_to_normalized'] == 150000
        assert result['currency_normalized'] == 'RUB'
    
    def test_transform_one_salary_none_values(self):
        """Test salary normalization with None values"""
        record = {
            'salary_from': None,
            'salary_to': None,
            'currency': None
        }
        
        result = transform_one(record)
        
        assert result['salary_from_normalized'] is None
        assert result['salary_to_normalized'] is None
        assert result['currency_normalized'] is None
    
    def test_transform_one_salary_missing_fields(self):
        """Test salary normalization with missing fields"""
        record = {}
        
        result = transform_one(record)
        
        assert result['salary_from_normalized'] is None
        assert result['salary_to_normalized'] is None
        assert result['currency_normalized'] is None
    
    def test_transform_one_salary_zero_values(self):
        """Test salary normalization with zero values"""
        record = {
            'salary_from': 0,
            'salary_to': 0,
            'currency': 'usd'
        }
        
        result = transform_one(record)
        
        assert result['salary_from_normalized'] == 0
        assert result['salary_to_normalized'] == 0
        assert result['currency_normalized'] == 'USD'


class TestOtherTransformations:
    """Tests for other transformation functions"""
    
    def test_extract_skills_from_description(self):
        """Test skill extraction from job description"""
        description = "We need a Python developer with experience in Django, SQL and AWS."
        
        skills = extract_skills_from_description(description)
        
        assert 'Python' in skills
        assert 'Django' in skills
        assert 'Sql' in skills
        assert 'Aws' in skills
    
    def test_extract_skills_from_description_empty(self):
        """Test skill extraction from empty description"""
        description = ""
        
        skills = extract_skills_from_description(description)
        
        assert skills == []
    
    def test_normalize_location(self):
        """Test location normalization"""
        # Test Moscow with metro
        location = "Москва, м. Тверская"
        result = normalize_location(location)
        assert result == "Москва"
        
        # Test city without extra info
        location = "Санкт-Петербург"
        result = normalize_location(location)
        assert result == "Санкт-Петербург"
        
        # Test city with area
        location = "Новосибирск, Ленинский район"
        result = normalize_location(location)
        assert result == "Новосибирск"
    
    def test_normalize_employment_type(self):
        """Test employment type normalization"""
        # Test full time
        assert normalize_employment_type("Полная занятость") == "full_time"
        assert normalize_employment_type("Full-time") == "full_time"
        
        # Test part time
        assert normalize_employment_type("Частичная занятость") == "part_time"
        assert normalize_employment_type("Part-time") == "part_time"
        
        # Test contract
        assert normalize_employment_type("Проектная работа") == "contract"
        assert normalize_employment_type("Freelance") == "contract"
        
        # Test internship
        assert normalize_employment_type("Стажировка") == "internship"
        
        # Test remote
        assert normalize_employment_type("Удаленная работа") == "remote"
        
        # Test None input
        assert normalize_employment_type(None) is None
    
    def test_normalize_experience(self):
        """Test experience level normalization"""
        # Test no experience - using terms from the function
        assert normalize_experience("Junior") == "no_experience"
        assert normalize_experience("Beginner") == "no_experience"
        assert normalize_experience("Entry level") == "no_experience"
        assert normalize_experience("Student") == "no_experience"
    
        # Test middle level
        assert normalize_experience("Middle") == "middle"
        assert normalize_experience("Mid-level") == "middle"
        assert normalize_experience("2-4 years") == "middle"
        
        # Test senior level
        assert normalize_experience("Senior") == "senior"
        assert normalize_experience("Lead") == "senior"  # "Lead" matches senior pattern in function
        
        # Test None input
        assert normalize_experience(None) is None
    
    def test_transform_one_complete_record(self):
        """Test transform_one with a complete record"""
        record = {
            'title': 'Python Developer',
            'area': 'Москва, м. Тверская',
            'salary_from': '100000',
            'salary_to': '150000',
            'currency': 'rub',
            'description': 'Python and Django developer needed',
            'key_skills': ['Python', 'Django'],
            'employment_type': 'Полная занятость',
            'experience': 'Middle'  # Using term that maps to 'middle'
        }
        
        result = transform_one(record)
        
        # Check normalized fields
        assert result['area_normalized'] == 'Москва'
        assert result['salary_from_normalized'] == 100000
        assert result['salary_to_normalized'] == 150000
        assert result['currency_normalized'] == 'RUB'
        assert 'Python' in result['skills_normalized']
        assert 'Django' in result['skills_normalized']
        assert result['employment_type_normalized'] == 'full_time'
        assert result['experience_normalized'] == 'middle'