import pytest
import requests
from unittest.mock import Mock, patch, MagicMock
from src.scraper.hh_scraper import HHScraper


class TestHHScraper:
    """Tests for HH Scraper with mocked HTTP responses"""
    
    @pytest.fixture
    def scraper(self):
        """Create a scraper instance for testing"""
        return HHScraper()
    
    @patch('src.scraper.hh_scraper.requests.Session.get')
    def test_get_area_id_success(self, mock_get, scraper):
        """Test getting area ID for a valid area name"""
        # Mock the API response for areas - following HH API structure
        mock_response = Mock()
        mock_response.json.return_value = [
            {
                'id': '1',
                'name': 'Moscow',
                'areas': []  # Moscow is a top-level area
            },
            {
                'id': '2',
                'name': 'Saint Petersburg',
                'areas': []
            }
        ]
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Test getting Moscow ID
        area_id = scraper.get_area_id('Moscow')
        assert area_id == '1'
        
        # Test getting Saint Petersburg ID
        area_id = scraper.get_area_id('Saint Petersburg')
        assert area_id == '2'
    
    @patch('src.scraper.hh_scraper.requests.Session.get')
    def test_get_area_id_not_found(self, mock_get, scraper):
        """Test getting area ID when area is not found"""
        # Mock the API response for areas
        mock_response = Mock()
        mock_response.json.return_value = [
            {'id': '1', 'name': 'Moscow', 'areas': []}
        ]
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Test getting non-existent area
        area_id = scraper.get_area_id('Non-existent Area')
        assert area_id is None
    
    @patch('src.scraper.hh_scraper.requests.Session.get')
    def test_get_area_id_error(self, mock_get, scraper):
        """Test getting area ID when API request fails"""
        # Mock an exception
        mock_get.side_effect = requests.exceptions.RequestException("API Error")
        
        area_id = scraper.get_area_id('Moscow')
        assert area_id is None
    
    @patch('src.scraper.hh_scraper.HHScraper.get_area_id')
    @patch('src.scraper.hh_scraper.requests.Session.get')
    def test_scrape_vacancies_success(self, mock_get, mock_get_area_id, scraper):
        """Test scraping vacancies successfully"""
        # Mock area ID lookup
        mock_get_area_id.return_value = '1'  # Mock Moscow ID
        
        # Mock the API response for vacancies
        mock_response = Mock()
        mock_response.json.return_value = {
            'items': [
                {
                    'id': '123456',
                    'name': 'Python Developer',
                    'employer': {'name': 'Tech Company'},
                    'area': {'name': 'Moscow'},
                    'salary': {'from': 100000, 'to': 150000, 'currency': 'RUR'},
                    'published_at': '2023-01-01T10:00:00+03:00',
                    'alternate_url': 'https://hh.ru/vacancy/123456',
                    'key_skills': [{'name': 'Python'}, {'name': 'Django'}],
                    'snippet': {'requirement': 'Experience with Python and Django'}
                }
            ],
            'pages': 1
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Scrape vacancies
        vacancies = scraper.scrape_vacancies('Python Developer', 'Moscow', max_pages=1)
        
        # Verify the response
        assert len(vacancies) == 1
        vacancy = vacancies[0]
        assert vacancy['vacancy_id'] == '123456'
        assert vacancy['title'] == 'Python Developer'
        assert vacancy['employer'] == 'Tech Company'
        assert vacancy['area'] == 'Moscow'
        assert vacancy['salary_from'] == 100000
        assert vacancy['salary_to'] == 150000
        assert vacancy['currency'] == 'RUR'
        assert 'Python' in vacancy['key_skills']
        assert 'Django' in vacancy['key_skills']
    
    @patch('src.scraper.hh_scraper.HHScraper.get_area_id')
    @patch('src.scraper.hh_scraper.requests.Session.get')
    def test_scrape_vacancies_multiple_pages(self, mock_get, mock_get_area_id, scraper):
        """Test scraping vacancies across multiple pages"""
        # Mock area ID lookup
        mock_get_area_id.return_value = '1'  # Mock Moscow ID
        
        # Mock responses for multiple pages
        page_1_response = Mock()
        page_1_response.json.return_value = {
            'items': [{'id': '1', 'name': 'Job 1', 'area': {'name': 'Moscow'}, 'salary': None, 'published_at': '2023-01-01T10:00:00+03:00', 'alternate_url': 'url1', 'key_skills': [], 'snippet': None}],
            'pages': 2
        }
        page_1_response.raise_for_status.return_value = None
        
        page_2_response = Mock()
        page_2_response.json.return_value = {
            'items': [{'id': '2', 'name': 'Job 2', 'area': {'name': 'Moscow'}, 'salary': None, 'published_at': '2023-01-01T10:00:00+03:00', 'alternate_url': 'url2', 'key_skills': [], 'snippet': None}],
            'pages': 2
        }
        page_2_response.raise_for_status.return_value = None
        
        mock_get.side_effect = [page_1_response, page_2_response]
        
        # Scrape vacancies
        vacancies = scraper.scrape_vacancies('Test Job', 'Moscow', max_pages=2)
        
        # Should have vacancies from both pages
        assert len(vacancies) == 2
        assert vacancies[0]['vacancy_id'] == '1'
        assert vacancies[1]['vacancy_id'] == '2'
    
    @patch('src.scraper.hh_scraper.requests.Session.get')
    def test_scrape_vacancies_request_error(self, mock_get, scraper):
        """Test scraping when request fails"""
        # Mock an exception
        mock_get.side_effect = requests.exceptions.RequestException("Connection Error")
        
        # Should raise the exception
        with pytest.raises(requests.exceptions.RequestException):
            scraper.scrape_vacancies('Python Developer', 'Moscow', max_pages=1)
    
    def test_parse_vacancies(self, scraper):
        """Test parsing raw vacancy data"""
        raw_vacancies = [
            {
                'id': '123456',
                'name': 'Python Developer',
                'employer': {'name': 'Tech Company'},
                'area': {'name': 'Moscow'},
                'salary': {'from': 100000, 'to': 150000, 'currency': 'RUR'},
                'published_at': '2023-01-01T10:00:00+03:00',
                'alternate_url': 'https://hh.ru/vacancy/123456',
                'key_skills': [{'name': 'Python'}, {'name': 'Django'}],
                'snippet': {'requirement': 'Experience with Python and Django'}
            }
        ]
        
        parsed_vacancies = scraper._parse_vacancies(raw_vacancies)
        
        assert len(parsed_vacancies) == 1
        vacancy = parsed_vacancies[0]
        assert vacancy['vacancy_id'] == '123456'
        assert vacancy['title'] == 'Python Developer'
        assert vacancy['employer'] == 'Tech Company'
        assert vacancy['area'] == 'Moscow'
        assert vacancy['salary_from'] == 100000
        assert vacancy['salary_to'] == 150000
        assert vacancy['currency'] == 'RUR'
        assert 'Python' in vacancy['key_skills']
        assert 'Django' in vacancy['key_skills']
        assert 'Python' in vacancy['description']  # From description
    
    def test_parse_vacancies_empty_fields(self, scraper):
        """Test parsing vacancies with empty fields"""
        raw_vacancies = [
            {
                'id': '123457',
                'name': 'Job without details',
                'employer': None,
                'area': None,
                'salary': None,
                'published_at': '2023-01-01T10:00:00+03:00',
                'alternate_url': 'https://hh.ru/vacancy/123457',
                'key_skills': [],
                'snippet': None
            }
        ]
        
        parsed_vacancies = scraper._parse_vacancies(raw_vacancies)
        
        assert len(parsed_vacancies) == 1
        vacancy = parsed_vacancies[0]
        assert vacancy['vacancy_id'] == '123457'
        assert vacancy['employer'] is None
        assert vacancy['area'] is None
        assert vacancy['salary_from'] is None
        assert vacancy['salary_to'] is None
        assert vacancy['currency'] is None
        assert vacancy['key_skills'] == []
        assert vacancy['description'] == ''
    
    def test_clean_description(self, scraper):
        """Test cleaning job descriptions"""
        # Test with HTML tags
        dirty_desc = "<p>Experience with <strong>Python</strong> and Django</p>"
        clean_desc = scraper._clean_description(dirty_desc)
        assert 'Python' in clean_desc
        assert '<' not in clean_desc
        assert '>' not in clean_desc
        
        # Test with long description
        long_desc = "A" * 250  # 250 characters
        clean_desc = scraper._clean_description(long_desc)
        assert len(clean_desc) <= 200  # Should be truncated
        assert clean_desc.endswith("...")
        
        # Test with empty description
        clean_desc = scraper._clean_description("")
        assert clean_desc == ""