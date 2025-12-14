from pydantic import BaseModel, Field, field_validator
from typing import Optional
from decimal import Decimal


class StructuredRecord(BaseModel):
    """
    Pydantic model defining the target schema for transformed data.
    
    Fields represent extracted entities from unstructured text.
    """
    record_id: str = Field(..., description="Unique identifier for the record")
    entity_name: str = Field(..., description="Primary entity name extracted from text")
    entity_type: str = Field(..., description="Type of entity: customer, applicant, reviewer, etc.")
    numerical_value: Optional[Decimal] = Field(None, description="Any monetary or numerical value extracted")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score of extraction quality")
    source_type: str = Field(..., description="Original source of the data")
    extracted_metadata: dict = Field(default_factory=dict, description="Additional extracted metadata")
    
    @field_validator('entity_type')
    @classmethod
    def validate_entity_type(cls, v: str) -> str:
        allowed_types = ['customer', 'applicant', 'reviewer', 'supporter', 'other']
        if v.lower() not in allowed_types:
            raise ValueError(f"entity_type must be one of {allowed_types}")
        return v.lower()
    
    class Config:
        json_schema_extra = {
            "example": {
                "record_id": "REC-00001",
                "entity_name": "John Smith",
                "entity_type": "customer",
                "numerical_value": 89.99,
                "confidence_score": 0.95,
                "source_type": "customer_service",
                "extracted_metadata": {
                    "email": "john.smith@email.com",
                    "order_id": "12345"
                }
            }
        }

