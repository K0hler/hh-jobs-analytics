#!/usr/bin/env python3
"""
HH.ru Job Scraper

This script scrapes job listings from HH.ru based on search criteria.
"""
import argparse
import json
import logging
import os
import random
import requests
import time
from datetime import datetime
from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class HHScraper:
    def __init__(self):
        self.base_url = "https://api.hh.ru/vacancies"
        self.session = self._create_session()
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        """Set up logging for the scraper."""
        logger = logging.getLogger('HHScraper')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger

    def _create_session(self):
        """Create a requests session with retry strategy and headers."""
        session = requests.Session()
        
        # Set headers to mimic a browser
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Define retry strategy
        retry_strategy = Retry(
            total=3,  # Total number of retries
            backoff_factor=1,  # Sleep time between retries (1s, 2s, 4s)
            status_forcelist=[429, 500, 502, 503, 504],  # HTTP status codes to retry
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session

    def get_area_id(self, area_name):
        """Get the area ID for a given area name."""
        areas_url = "https://api.hh.ru/areas"
        try:
            response = self.session.get(areas_url)
            response.raise_for_status()
            areas_data = response.json()
            
            # Search for the area in the hierarchy
            def search_area(area_list, name):
                for area in area_list:
                    if area['name'].lower() == name.lower():
                        return area['id']
                    if 'areas' in area and area['areas']:
                        result = search_area(area['areas'], name)
                        if result:
                            return result
                return None
            
            area_id = search_area(areas_data, area_name)
            if area_id:
                return area_id
            else:
                self.logger.warning(f"Area '{area_name}' not found. Using all areas.")
                return None  # Return None to search all areas
                
        except Exception as e:
            self.logger.error(f"Error getting area ID for '{area_name}': {e}")
            return None

    def scrape_vacancies(self, search_text, area_name, per_page=100, max_pages=1):
        """Scrape job vacancies from HH.ru."""
        area_id = self.get_area_id(area_name) if area_name else None
        
        all_vacancies = []
        page = 0
        
        params = {
            'text': search_text,
            'per_page': per_page,
        }
        
        if area_id:
            params['area'] = area_id
            
        self.logger.info(f"Starting to scrape vacancies for '{search_text}' in '{area_name or 'all areas'}'")
        
        while page < max_pages:
            params['page'] = page
            
            try:
                self.logger.info(f"Fetching page {page + 1}/{max_pages}")
                response = self.session.get(self.base_url, params=params)
                response.raise_for_status()
                
                data = response.json()
                
                if not data.get('items'):
                    self.logger.info("No more vacancies found. Stopping pagination.")
                    break
                
                vacancies = self._parse_vacancies(data['items'])
                all_vacancies.extend(vacancies)
                
                self.logger.info(f"Found {len(vacancies)} vacancies on page {page + 1}")
                
                # Add delay between requests
                delay = random.uniform(1, 3)
                self.logger.info(f"Waiting {delay:.2f}s before next request...")
                time.sleep(delay)
                
                # Check if we've reached the last page
                if page + 1 >= data.get('pages', 0):
                    self.logger.info("Reached the last page of results.")
                    break
                    
                page += 1
                
            except requests.exceptions.RequestException as e:
                self.logger.error(f"Request error on page {page}: {e}")
                if page > 0:  # If we already have some data, continue
                    break
                else:
                    raise
            except Exception as e:
                self.logger.error(f"Unexpected error on page {page}: {e}")
                if page > 0:  # If we already have some data, continue
                    break
                else:
                    raise
        
        self.logger.info(f"Total vacancies scraped: {len(all_vacancies)}")
        return all_vacancies

    def _parse_vacancies(self, raw_vacancies):
        """Parse raw vacancy data from HH API into a structured format."""
        parsed_vacancies = []
        
        for item in raw_vacancies:
            vacancy = {
                'vacancy_id': item.get('id'),
                'title': item.get('name'),
                'employer': item.get('employer', {}).get('name') if item.get('employer') else None,
                'area': item.get('area', {}).get('name') if item.get('area') else None,
                'salary_from': item.get('salary', {}).get('from') if item.get('salary') else None,
                'salary_to': item.get('salary', {}).get('to') if item.get('salary') else None,
                'currency': item.get('salary', {}).get('currency') if item.get('salary') else None,
                'published_at': item.get('published_at'),
                'url': item.get('alternate_url'),
                'key_skills': [skill['name'] for skill in item.get('key_skills', [])] if item.get('key_skills') else [],
                'description': self._clean_description(item.get('snippet', {}).get('requirement', '')) if item.get('snippet') else ''
            }
            
            parsed_vacancies.append(vacancy)
        
        return parsed_vacancies

    def _clean_description(self, description):
        """Clean and shorten the job description."""
        if not description:
            return ""
        
        # Remove HTML tags if any (though API usually returns plain text)
        import re
        clean_desc = re.sub(r'<[^>]+>', '', description)
        
        # Truncate to first 200 characters if too long
        if len(clean_desc) > 200:
            clean_desc = clean_desc[:197] + "..."
        
        return clean_desc

    def save_to_ndjson(self, vacancies, search_text, output_dir='data/raw'):
        """Save vacancies to an NDJSON file with date prefix."""
        # Create output directory if it doesn't exist
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Generate filename with date and search query
        date_str = datetime.now().strftime('%Y%m%d')
        safe_query = search_text.replace(' ', '_').replace('/', '_')  # Sanitize query for filename
        filename = f"{date_str}_hh_{safe_query}.ndjson"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            for vacancy in vacancies:
                f.write(json.dumps(vacancy, ensure_ascii=False) + '\n')
        
        self.logger.info(f"Saved {len(vacancies)} vacancies to {filepath}")
        return filepath


def main():
    parser = argparse.ArgumentParser(description='Scrape job listings from HH.ru')
    parser.add_argument('--search', required=True, help='Search text for job vacancies')
    parser.add_argument('--area', required=False, help='Area to search in (e.g., Moscow)')
    parser.add_argument('--per_page', type=int, default=100, help='Number of vacancies per page (default: 100)')
    parser.add_argument('--max_pages', type=int, default=5, help='Maximum number of pages to scrape (default: 5)')
    parser.add_argument('--output_dir', default='data/raw', help='Output directory for scraped data (default: data/raw)')
    
    args = parser.parse_args()
    
    scraper = HHScraper()
    
    try:
        vacancies = scraper.scrape_vacancies(
            search_text=args.search,
            area_name=args.area,
            per_page=args.per_page,
            max_pages=args.max_pages
        )
        
        if vacancies:
            filepath = scraper.save_to_ndjson(vacancies, args.search, args.output_dir)
            print(f"Successfully scraped {len(vacancies)} vacancies and saved to {filepath}")
        else:
            print("No vacancies found for the given search criteria.")
            
    except Exception as e:
        scraper.logger.error(f"An error occurred during scraping: {e}")
        raise


if __name__ == "__main__":
    main()