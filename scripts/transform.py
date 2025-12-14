import os
import json
from typing import List, Dict, Any
from dotenv import load_dotenv

from schema import StructuredRecord
from extract import extract_data

load_dotenv()


def get_llm_client():
    """
    Initializes and returns an LLM client based on environment configuration.
    
    Returns:
        Client instance for the configured LLM provider
        
    Raises:
        ValueError: If no valid LLM API key is found
    """
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    openai_api_key = os.getenv('OPENAI_API_KEY')
    
    if gemini_api_key:
        import google.generativeai as genai
        genai.configure(api_key=gemini_api_key)
        return genai.GenerativeModel('gemini-1.5-pro')
    elif openai_api_key:
        from openai import OpenAI
        return OpenAI(api_key=openai_api_key)
    else:
        raise ValueError("No LLM API key found. Set GEMINI_API_KEY or OPENAI_API_KEY environment variable.")


def create_system_prompt() -> str:
    """
    Creates the system prompt for LLM transformation.
    
    Returns:
        System prompt string instructing the LLM on output format
    """
    schema_example = StructuredRecord.model_json_schema()
    
    prompt = f"""You are an expert data auditor and extraction specialist. Your task is to analyze unstructured text and extract structured information according to a precise schema.

You must respond ONLY with a valid JSON object matching the provided schema. Do not include any explanatory text, markdown formatting, or code blocks. Return pure JSON only.

Target Schema:
{json.dumps(schema_example, indent=2)}

Extraction Guidelines:
1. record_id: Use the original record identifier if provided, otherwise generate a unique ID
2. entity_name: Extract the primary person's or entity's name from the text
3. entity_type: Classify as one of: customer, applicant, reviewer, supporter, or other
4. numerical_value: Extract any monetary amounts, prices, or significant numerical values (null if none)
5. confidence_score: Provide a confidence score between 0.0 and 1.0 based on extraction certainty
6. source_type: Identify the original source type from context
7. extracted_metadata: Include any additional relevant information as key-value pairs (email, phone, dates, IDs, etc.)

If information is missing or unclear, use null for optional fields and reasonable defaults for required fields. Ensure all extracted data is accurate and properly formatted."""

    return prompt


def transform_text_with_llm(client: Any, raw_text: str, record_id: str = None) -> StructuredRecord:
    """
    Transforms a single raw text record using LLM API.
    
    Args:
        client: LLM client instance
        raw_text: Unstructured text to transform
        record_id: Optional record identifier
        
    Returns:
        Validated StructuredRecord Pydantic object
        
    Raises:
        ValueError: If LLM response cannot be parsed or validated
    """
    system_prompt = create_system_prompt()
    user_prompt = f"Extract and structure the following text:\n\n{raw_text}"
    
    try:
        if hasattr(client, 'generate_content'):
            response = client.generate_content(
                f"{system_prompt}\n\n{user_prompt}"
            )
            json_text = response.text.strip()
            if json_text.startswith("```json"):
                json_text = json_text[7:]
            if json_text.startswith("```"):
                json_text = json_text[3:]
            if json_text.endswith("```"):
                json_text = json_text[:-3]
            json_text = json_text.strip()
            parsed_data = json.loads(json_text)
        else:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"}
            )
            parsed_data = json.loads(response.choices[0].message.content)
        
        if record_id and 'record_id' not in parsed_data:
            parsed_data['record_id'] = record_id
        
        structured_record = StructuredRecord(**parsed_data)
        return structured_record
        
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse LLM response as JSON: {str(e)}")
    except Exception as e:
        raise ValueError(f"LLM transformation failed: {str(e)}")


def transform_data_with_llm(raw_records: List[Dict[str, Any]]) -> List[StructuredRecord]:
    """
    Transforms a batch of raw text records using LLM API.
    
    Args:
        raw_records: List of dictionaries containing raw text data
        
    Returns:
        List of validated StructuredRecord Pydantic objects
    """
    client = get_llm_client()
    structured_records = []
    
    for record in raw_records:
        raw_text = record.get('text', '')
        record_id = record.get('id', None)
        
        if not raw_text:
            continue
        
        try:
            structured_record = transform_text_with_llm(client, raw_text, record_id)
            structured_records.append(structured_record)
        except Exception as e:
            print(f"Warning: Failed to transform record {record_id}: {str(e)}")
            continue
    
    return structured_records


def transform_data(raw_text: str) -> StructuredRecord:
    """
    Convenience function for transforming a single text string.
    
    Args:
        raw_text: Unstructured text to transform
        
    Returns:
        Validated StructuredRecord Pydantic object
    """
    client = get_llm_client()
    return transform_text_with_llm(client, raw_text)

