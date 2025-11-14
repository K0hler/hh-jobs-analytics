from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Numeric, Table
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

# Association table for many-to-many relationship between Vacancy and Skill
vacancy_skill = Table(
    'vacancy_skill',
    Base.metadata,
    Column('vacancy_id', Integer, ForeignKey('vacancies.id'), primary_key=True),
    Column('skill_id', Integer, ForeignKey('skills.id'), primary_key=True)
)

class Vacancy(Base):
    __tablename__ = 'vacancies'
    
    id = Column(Integer, primary_key=True, autoincrement=False)  # Using HH vacancy ID
    title = Column(String, nullable=False)
    employer = Column(String, nullable=False)
    area = Column(String, nullable=True)  # Location of the vacancy
    salary_from = Column(Numeric, nullable=True)  # Minimum salary
    salary_to = Column(Numeric, nullable=True)  # Maximum salary
    currency = Column(String, nullable=True)  # Currency code (e.g., RUR, USD)
    published_at = Column(DateTime, nullable=False)  # When the vacancy was published
    description = Column(Text, nullable=True)  # Description of the vacancy
    url = Column(String, nullable=False)  # URL to the vacancy
    scraped_at = Column(DateTime, nullable=False)  # When the data was scraped
    
    # Many-to-many relationship with skills
    skills = relationship('Skill', secondary=vacancy_skill, back_populates='vacancies')

    def __repr__(self):
        return f"<Vacancy(id={self.id}, title={self.title}, employer={self.employer})>"

class Skill(Base):
    __tablename__ = 'skills'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False, unique=True)  # Skill name (e.g., Python, SQL)
    
    # Many-to-many relationship with vacancies
    vacancies = relationship('Vacancy', secondary=vacancy_skill, back_populates='skills')

    def __repr__(self):
        return f"<Skill(id={self.id}, name={self.name})>"