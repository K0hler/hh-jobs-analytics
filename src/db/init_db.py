"""Script to initialize database tables."""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.db.models import Base
from dotenv import load_dotenv


def init_db():
    """Initialize database tables."""
    load_dotenv()  # Load environment variables
    
    # Determine database URL based on environment variables
    postgres_host = os.getenv('POSTGRES_HOST')
    postgres_db = os.getenv('POSTGRES_DB')
    postgres_user = os.getenv('POSTGRES_USER')
    postgres_password = os.getenv('POSTGRES_PASSWORD')
    postgres_port = os.getenv('POSTGRES_PORT', '5432')
    
    if all([postgres_host, postgres_db, postgres_user, postgres_password]):
        database_url = f"postgresql://{postgres_user}:{postgres_password}@{postgres_host}:{postgres_port}/{postgres_db}"
    else:
        # Default to SQLite for local development
        db_path = os.getenv('SQLITE_DB_PATH', 'jobs.db')
        database_url = f"sqlite:///{db_path}"
    
    print(f"Initializing database: {database_url}")
    
    engine = create_engine(database_url)
    
    # Create all tables defined in models
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")


if __name__ == "__main__":
    init_db()