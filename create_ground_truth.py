#!/usr/bin/env python3
"""
Ground Truth Dataset Creator for RAG System Evaluation
This script helps you create a dataset of questions with verified correct answers.
"""

import json
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any

class GroundTruthCreator:
    def __init__(self):
        self.dataset = []
    
    def add_question(self, question: str, correct_answer: str, document_url: str, 
                    category: str, difficulty: str = "medium", notes: str = ""):
        """Add a question with its verified correct answer."""
        entry = {
            "id": len(self.dataset) + 1,
            "question": question,
            "correct_answer": correct_answer,
            "document_url": document_url,
            "category": category,  # e.g., "coverage", "exclusions", "deductible", "claims"
            "difficulty": difficulty,  # easy, medium, hard
            "notes": notes,
            "created_at": datetime.now().isoformat()
        }
        self.dataset.append(entry)
        return entry
    
    def save_dataset(self, filename: str = "ground_truth_dataset.json"):
        """Save the ground truth dataset to a JSON file."""
        with open(filename, 'w') as f:
            json.dump(self.dataset, f, indent=2)
        print(f"💾 Ground truth dataset saved to: {filename}")
    
    def to_dataframe(self) -> pd.DataFrame:
        """Convert dataset to pandas DataFrame."""
        return pd.DataFrame(self.dataset)

# Example ground truth dataset for insurance/policy documents
def create_sample_dataset():
    """Create a sample ground truth dataset."""
    creator = GroundTruthCreator()
    
    # Indian Constitution questions with expected answers
    sample_questions = [
        {
            "question": "What are the fundamental rights mentioned in the Constitution?",
            "correct_answer": "The fundamental rights include Right to Equality, Right to Freedom, Right against Exploitation, Right to Freedom of Religion, Cultural and Educational Rights, and Right to Constitutional Remedies",
            "category": "fundamental_rights",
            "difficulty": "medium",
            "notes": "Core constitutional rights guaranteed to citizens"
        },
        {
            "question": "Who is the Head of State in India according to the Constitution?",
            "correct_answer": "The President of India is the Head of State as per the Constitution",
            "category": "executive",
            "difficulty": "easy",
            "notes": "Basic constitutional structure question"
        },
        {
            "question": "What are the directive principles of state policy?",
            "correct_answer": "Directive Principles are guidelines for the government to establish a welfare state, including social and economic justice, equal pay, and public health",
            "category": "directive_principles",
            "difficulty": "medium",
            "notes": "Constitutional guidelines for governance"
        },
        {
            "question": "Does the Constitution provide for freedom of speech?",
            "correct_answer": "Yes, the Constitution provides freedom of speech and expression under Article 19(1)(a) as a fundamental right",
            "category": "fundamental_rights",
            "difficulty": "easy",
            "notes": "Specific fundamental right verification"
        },
        {
            "question": "What is the procedure for amending the Constitution?",
            "correct_answer": "Constitutional amendments require special procedure under Article 368, with different types requiring different majorities in Parliament and sometimes state ratification",
            "category": "amendment",
            "difficulty": "hard",
            "notes": "Constitutional amendment process"
        },
        {
            "question": "What are the powers of the Supreme Court?",
            "correct_answer": "The Supreme Court has original, appellate, and advisory jurisdiction, along with powers of judicial review and constitutional interpretation",
            "category": "judiciary",
            "difficulty": "medium",
            "notes": "Supreme Court's constitutional powers"
        },
        {
            "question": "What is the structure of the Indian Parliament?",
            "correct_answer": "The Indian Parliament consists of the President and two Houses: Lok Sabha (House of the People) and Rajya Sabha (Council of States)",
            "category": "legislature",
            "difficulty": "easy",
            "notes": "Basic parliamentary structure"
        },
        {
            "question": "What are the emergency provisions in the Constitution?",
            "correct_answer": "The Constitution provides for three types of emergencies: National Emergency (Article 352), President's Rule (Article 356), and Financial Emergency (Article 360)",
            "category": "emergency",
            "difficulty": "hard",
            "notes": "Constitutional emergency provisions"
        },
        {
            "question": "What is the right to constitutional remedies?",
            "correct_answer": "Article 32 provides the right to constitutional remedies, allowing citizens to directly approach the Supreme Court for enforcement of fundamental rights through writs",
            "category": "fundamental_rights",
            "difficulty": "medium",
            "notes": "Enforcement mechanism for fundamental rights"
        },
        {
            "question": "What are the qualifications for becoming President of India?",
            "correct_answer": "A person must be a citizen of India, at least 35 years old, qualified to be a member of Lok Sabha, and should not hold any office of profit",
            "category": "executive",
            "difficulty": "medium",
            "notes": "Presidential qualification criteria"
        }
    ]
    
    # Add questions to dataset
    document_url = "https://hackrx.blob.core.windows.net/assets/indian_constitution.pdf"  # Indian Constitution PDF
    
    for q in sample_questions:
        creator.add_question(
            question=q["question"],
            correct_answer=q["correct_answer"],
            document_url=document_url,
            category=q["category"],
            difficulty=q["difficulty"],
            notes=q["notes"]
        )
    
    return creator

if __name__ == "__main__":
    print("📋 Creating Ground Truth Dataset")
    print("="*50)
    
    # Create sample dataset
    creator = create_sample_dataset()
    
    # Display the dataset
    df = creator.to_dataframe()
    print("📊 Sample Ground Truth Dataset:")
    print(df[['id', 'question', 'category', 'difficulty']].to_string(index=False))
    
    # Save the dataset
    creator.save_dataset()
    
    print("\n💡 To use this dataset:")
    print("1. Replace the sample questions with real questions from your documents")
    print("2. Verify the correct answers by manually checking your PDFs")
    print("3. Use the dataset with the accuracy testing script")
    print("4. Customize categories based on your document types")
