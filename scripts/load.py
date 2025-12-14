import os
from typing import List
from sqlalchemy import create_engine, Column, String, Numeric, Float, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

from schema import StructuredRecord

load_dotenv()

Base = declarative_base()


class StructuredRecordTable(Base):
    """
    SQLAlchemy model representing the structured records table.
    """
    __tablename__ = 'structured_records'
    
    record_id = Column(String(100), primary_key=True)
    entity_name = Column(String(255), nullable=False)
    entity_type = Column(String(50), nullable=False)
    numerical_value = Column(Numeric(15, 2), nullable=True)
    confidence_score = Column(Float, nullable=False)
    source_type = Column(String(100), nullable=False)
    extracted_metadata = Column(JSON, nullable=True)


def get_database_connection_string() -> str:
    """
    Constructs database connection string from environment variables.
    
    Returns:
        SQLAlchemy connection string
        
    Raises:
        ValueError: If required database configuration is missing
    """
    db_type = os.getenv('DATABASE_TYPE', 'postgresql')
    db_user = os.getenv('DATABASE_USER', 'airflow')
    db_password = os.getenv('DATABASE_PASSWORD', 'airflow')
    db_host = os.getenv('DATABASE_HOST', 'postgres')
    db_port = os.getenv('DATABASE_PORT', '5432')
    db_name = os.getenv('DATABASE_NAME', 'etl_db')
    
    if db_type == 'sqlite':
        db_path = os.getenv('DATABASE_PATH', 'etl_data.db')
        return f'sqlite:///{db_path}'
    else:
        return f'postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}'


def create_table_schema(engine):
    """
    Creates the structured_records table if it does not exist.
    
    Args:
        engine: SQLAlchemy engine instance
    """
    Base.metadata.create_all(engine)


def load_records_to_database(structured_records: List[StructuredRecord]) -> int:
    """
    Loads validated Pydantic records into the database.
    
    Args:
        structured_records: List of StructuredRecord Pydantic objects
        
    Returns:
        Number of records successfully loaded
    """
    connection_string = get_database_connection_string()
    engine = create_engine(connection_string, echo=False)
    
    create_table_schema(engine)
    
    Session = sessionmaker(bind=engine)
    session = Session()
    
    loaded_count = 0
    
    try:
        for record in structured_records:
            db_record = StructuredRecordTable(
                record_id=record.record_id,
                entity_name=record.entity_name,
                entity_type=record.entity_type,
                numerical_value=float(record.numerical_value) if record.numerical_value else None,
                confidence_score=record.confidence_score,
                source_type=record.source_type,
                extracted_metadata=record.extracted_metadata
            )
            session.merge(db_record)
            loaded_count += 1
        
        session.commit()
    except Exception as e:
        session.rollback()
        raise Exception(f"Failed to load records to database: {str(e)}")
    finally:
        session.close()
        engine.dispose()
    
    return loaded_count


def get_engine():
    """
    Creates and returns a SQLAlchemy engine instance.
    
    Returns:
        SQLAlchemy engine
    """
    connection_string = get_database_connection_string()
    return create_engine(connection_string, echo=False)

