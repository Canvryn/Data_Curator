import json
import os
from typing import List, Dict, Any


def generate_sample_data(num_records: int = 100) -> List[Dict[str, Any]]:
    """
    Generates unstructured text data samples simulating real-world input.
    
    Args:
        num_records: Number of sample records to generate
        
    Returns:
        List of dictionaries containing unstructured text data
    """
    samples = [
        {
            "text": "Customer John Smith called on 2024-01-15 complaining about slow delivery. Order #12345 shipped late. Requested refund of $89.99. Email: john.smith@email.com",
            "source": "customer_service",
            "timestamp": "2024-01-15T14:30:00Z"
        },
        {
            "text": "Feedback from Sarah Johnson - Product quality is excellent but packaging could be better. Rating: 4/5. Purchase date: January 10th",
            "source": "feedback_form",
            "timestamp": "2024-01-16T09:15:00Z"
        },
        {
            "text": "Michael Brown, age 34, Software Engineer at TechCorp. Interested in data science position. 5 years experience. Salary expectation: $120K-140K. Located in San Francisco, CA",
            "source": "job_application",
            "timestamp": "2024-01-17T11:22:00Z"
        },
        {
            "text": "Complaint: Order #67890 never arrived. Customer: Emma Wilson. Contact: (555) 123-4567. Amount charged: $45.50 on card ending 1234. Date: 01/12/2024",
            "source": "customer_service",
            "timestamp": "2024-01-18T16:45:00Z"
        },
        {
            "text": "Review by Robert Davis: Great product! Fast shipping. Would buy again. Rating 5 stars. Product ID: PROD-789",
            "source": "product_review",
            "timestamp": "2024-01-19T10:30:00Z"
        },
        {
            "text": "Applicant: Lisa Anderson. Position: Marketing Manager. Experience: 8 years in digital marketing. Current employer: Marketing Solutions Inc. Expected salary: $90,000 per year",
            "source": "job_application",
            "timestamp": "2024-01-20T13:20:00Z"
        },
        {
            "text": "Technical issue reported by David Martinez. Account ID: ACC-456. Problem: Cannot access dashboard. Error code: 500. Reported: 2024-01-21 at 15:30",
            "source": "support_ticket",
            "timestamp": "2024-01-21T15:30:00Z"
        },
        {
            "text": "Jennifer Lee purchased subscription plan Premium. Payment: $299.99 via PayPal. Transaction ID: TXN-ABC123. Date: January 22, 2024",
            "source": "sales",
            "timestamp": "2024-01-22T08:15:00Z"
        },
        {
            "text": "Customer feedback from Thomas White: Website is user-friendly but checkout process too long. Overall satisfaction: 3.5/5",
            "source": "feedback_form",
            "timestamp": "2024-01-23T12:00:00Z"
        },
        {
            "text": "Job application: Daniel Garcia applying for Senior Developer role. Skills: Python, Java, AWS. Education: BS Computer Science. Years of experience: 7",
            "source": "job_application",
            "timestamp": "2024-01-24T14:45:00Z"
        }
    ]
    
    expanded_samples = []
    for i in range(num_records):
        base_sample = samples[i % len(samples)]
        expanded_samples.append({
            "id": f"REC-{i+1:05d}",
            "text": base_sample["text"],
            "source": base_sample["source"],
            "timestamp": base_sample["timestamp"]
        })
    
    return expanded_samples


def extract_from_file(file_path: str) -> List[Dict[str, Any]]:
    """
    Extracts raw text data from a JSON file.
    
    Args:
        file_path: Path to the JSON file containing raw data
        
    Returns:
        List of dictionaries containing raw text records
        
    Raises:
        FileNotFoundError: If the file does not exist
        json.JSONDecodeError: If the file contains invalid JSON
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found: {file_path}")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if not isinstance(data, list):
        raise ValueError("Expected JSON file to contain a list of records")
    
    return data


def extract_data(use_file: bool = False, file_path: str = None) -> List[Dict[str, Any]]:
    """
    Main extraction function that handles data source selection.
    
    Args:
        use_file: If True, read from file; if False, generate sample data
        file_path: Path to data file (required if use_file is True)
        
    Returns:
        List of dictionaries containing raw text records
    """
    if use_file and file_path:
        return extract_from_file(file_path)
    else:
        return generate_sample_data()

