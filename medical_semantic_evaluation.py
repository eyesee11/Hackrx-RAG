#!/usr/bin/env python3
"""
Advanced RAG Evaluation with Semantic Similarity for Medical Dataset
This script uses embedding models to compare semantic similarity between 
generated answers and ground truth answers for medical insurance documents.
"""

import requests
import json
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
from typing import List, Dict, Any, Tuple
import time
from datetime import datetime

class MedicalSemanticEvaluator:
    def __init__(self, api_base_url: str, auth_token: str):
        self.api_base_url = api_base_url
        self.auth_token = auth_token
        self.headers = {
            "Authorization": f"Bearer {auth_token}",
            "Content-Type": "application/json"
        }
        # Load semantic similarity model
        print("🧠 Loading semantic similarity model...")
        self.similarity_model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✅ Model loaded successfully")
    
    def calculate_semantic_similarity(self, answer1: str, answer2: str) -> float:
        """Calculate semantic similarity between two answers."""
        embeddings = self.similarity_model.encode([answer1, answer2])
        similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
        return float(similarity)
    
    def evaluate_medical_answer(self, generated_answer: str, ground_truth: str) -> Dict[str, float]:
        """Comprehensive medical answer evaluation."""
        metrics = {}
        
        # 1. Semantic Similarity (0-1)
        metrics['semantic_similarity'] = self.calculate_semantic_similarity(
            generated_answer, ground_truth
        )
        
        # 2. Medical terminology preservation
        medical_terms = ['medical', 'coverage', 'treatment', 'policy', 'insured', 'premium', 
                        'deductible', 'copayment', 'exclusion', 'benefit', 'claim', 'hospitalization',
                        'dental', 'ambulance', 'maternity', 'pre-existing', 'waiting period']
        
        ground_truth_lower = ground_truth.lower()
        generated_lower = generated_answer.lower()
        
        gt_medical_terms = sum(1 for term in medical_terms if term in ground_truth_lower)
        gen_medical_terms = sum(1 for term in medical_terms if term in generated_lower)
        
        if gt_medical_terms > 0:
            medical_preservation = min(gen_medical_terms / gt_medical_terms, 1.0)
        else:
            medical_preservation = 1.0
        
        metrics['medical_terminology'] = medical_preservation
        
        # 3. Currency and amount accuracy for Indian context
        import re
        gt_amounts = re.findall(r'(?:INR|Rs\.?|₹)\s*[\d,]+(?:\.?\d*)?', ground_truth)
        gen_amounts = re.findall(r'(?:INR|Rs\.?|₹)\s*[\d,]+(?:\.?\d*)?', generated_answer)
        
        if gt_amounts:
            amount_accuracy = len(set(gt_amounts) & set(gen_amounts)) / len(set(gt_amounts))
        else:
            amount_accuracy = 1.0 if not gen_amounts else 0.8
        
        metrics['amount_accuracy'] = amount_accuracy
        
        # 4. Yes/No accuracy for coverage questions
        gt_yes_no = any(word in ground_truth.lower() for word in ['yes', 'no', 'covered', 'not covered'])
        gen_yes_no = any(word in generated_answer.lower() for word in ['yes', 'no', 'covered', 'not covered'])
        
        if gt_yes_no:
            if 'yes' in ground_truth.lower() and 'yes' in generated_answer.lower():
                yes_no_accuracy = 1.0
            elif 'no' in ground_truth.lower() and 'no' in generated_answer.lower():
                yes_no_accuracy = 1.0
            elif 'covered' in ground_truth.lower() and 'covered' in generated_answer.lower():
                yes_no_accuracy = 0.8
            else:
                yes_no_accuracy = 0.0
        else:
            yes_no_accuracy = 1.0
        
        metrics['yes_no_accuracy'] = yes_no_accuracy
        
        # 5. Key information preservation
        ground_truth_words = set(ground_truth.lower().split())
        generated_words = set(generated_answer.lower().split())
        
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'}
        ground_truth_keywords = ground_truth_words - stop_words
        generated_keywords = generated_words - stop_words
        
        if ground_truth_keywords:
            keyword_overlap = len(ground_truth_keywords & generated_keywords) / len(ground_truth_keywords)
        else:
            keyword_overlap = 0.0
        
        metrics['keyword_overlap'] = keyword_overlap
        
        # 6. Overall Score (weighted combination for medical context)
        weights = {
            'semantic_similarity': 0.30,
            'medical_terminology': 0.20,
            'amount_accuracy': 0.20,
            'yes_no_accuracy': 0.15,
            'keyword_overlap': 0.15
        }
        
        overall_score = sum(metrics[key] * weights[key] for key in weights.keys())
        metrics['overall_score'] = overall_score
        
        return metrics
    
    def test_medical_dataset(self, ground_truth_file: str) -> pd.DataFrame:
        """Test RAG system against medical ground truth dataset."""
        # Load ground truth dataset
        with open(ground_truth_file, 'r') as f:
            ground_truth_data = json.load(f)
        
        results = []
        
        print(f"🏥 Testing Medical RAG System against {len(ground_truth_data)} questions")
        print("="*70)
        
        for i, item in enumerate(ground_truth_data, 1):
            print(f"Testing {i}/{len(ground_truth_data)}: {item['question'][:60]}...")
            
            # Get RAG system answer
            try:
                payload = {
                    "documents": item["document_url"],
                    "questions": [item["question"]]
                }
                
                start_time = time.time()
                response = requests.post(
                    f"{self.api_base_url}/hackrx/run",
                    headers=self.headers,
                    json=payload,
                    timeout=120
                )
                response_time = time.time() - start_time
                
                if response.status_code == 200:
                    generated_answer = response.json()["answers"][0]
                    
                    # Evaluate answer quality
                    metrics = self.evaluate_medical_answer(
                        generated_answer, item["correct_answer"]
                    )
                    
                    result = {
                        "id": item["id"],
                        "question": item["question"],
                        "category": item["category"],
                        "difficulty": item["difficulty"],
                        "ground_truth": item["correct_answer"],
                        "generated_answer": generated_answer,
                        "response_time": response_time,
                        "status": "success",
                        **metrics
                    }
                    
                    print(f"✅ Overall Score: {metrics['overall_score']:.3f}")
                    print(f"   Semantic: {metrics['semantic_similarity']:.3f} | "
                          f"Medical Terms: {metrics['medical_terminology']:.3f} | "
                          f"Amounts: {metrics['amount_accuracy']:.3f}")
                
                else:
                    result = {
                        "id": item["id"],
                        "question": item["question"],
                        "category": item["category"],
                        "difficulty": item["difficulty"],
                        "ground_truth": item["correct_answer"],
                        "generated_answer": f"Error: {response.status_code}",
                        "response_time": response_time,
                        "status": "error",
                        "overall_score": 0.0
                    }
                    print(f"❌ Error: {response.status_code}")
            
            except Exception as e:
                result = {
                    "id": item["id"],
                    "question": item["question"],
                    "category": item["category"],
                    "difficulty": item["difficulty"],
                    "ground_truth": item["correct_answer"],
                    "generated_answer": f"Exception: {str(e)}",
                    "response_time": 0.0,
                    "status": "exception",
                    "overall_score": 0.0
                }
                print(f"❌ Exception: {str(e)}")
            
            results.append(result)
            print("-" * 50)
        
        return pd.DataFrame(results)
    
    def generate_medical_report(self, results_df: pd.DataFrame) -> str:
        """Generate a comprehensive medical evaluation report."""
        successful_tests = results_df[results_df['status'] == 'success']
        
        if len(successful_tests) == 0:
            return "❌ No successful tests to analyze!"
        
        # Overall statistics
        avg_overall = successful_tests['overall_score'].mean()
        avg_semantic = successful_tests['semantic_similarity'].mean()
        avg_medical = successful_tests['medical_terminology'].mean()
        avg_amount = successful_tests['amount_accuracy'].mean()
        avg_yes_no = successful_tests['yes_no_accuracy'].mean()
        avg_keyword = successful_tests['keyword_overlap'].mean()
        avg_response_time = successful_tests['response_time'].mean()
        
        # Category analysis
        category_scores = successful_tests.groupby('category')['overall_score'].agg(['mean', 'count'])
        
        # Difficulty analysis
        difficulty_scores = successful_tests.groupby('difficulty')['overall_score'].agg(['mean', 'count'])
        
        report = f"""
🏥 MEDICAL RAG SYSTEM EVALUATION REPORT
{'='*70}

📊 OVERALL PERFORMANCE:
   • Success Rate: {len(successful_tests)}/{len(results_df)} ({len(successful_tests)/len(results_df)*100:.1f}%)
   • Average Overall Score: {avg_overall:.3f}/1.0 ({avg_overall*100:.1f}%)
   • Average Response Time: {avg_response_time:.1f} seconds

📈 DETAILED MEDICAL METRICS:
   • Semantic Similarity: {avg_semantic:.3f} ({avg_semantic*100:.1f}%)
   • Medical Terminology Preservation: {avg_medical:.3f} ({avg_medical*100:.1f}%)
   • Amount/Currency Accuracy: {avg_amount:.3f} ({avg_amount*100:.1f}%)
   • Yes/No Answer Accuracy: {avg_yes_no:.3f} ({avg_yes_no*100:.1f}%)
   • Keyword Overlap: {avg_keyword:.3f} ({avg_keyword*100:.1f}%)

📂 PERFORMANCE BY MEDICAL CATEGORY:
"""
        for category, stats in category_scores.iterrows():
            report += f"   • {category.title()}: {stats['mean']:.3f} ({int(stats['count'])} questions)\n"
        
        report += f"\n🎚️ PERFORMANCE BY DIFFICULTY:\n"
        for difficulty, stats in difficulty_scores.iterrows():
            report += f"   • {difficulty.title()}: {stats['mean']:.3f} ({int(stats['count'])} questions)\n"
        
        # Score distribution
        excellent = len(successful_tests[successful_tests['overall_score'] >= 0.8])
        good = len(successful_tests[(successful_tests['overall_score'] >= 0.6) & (successful_tests['overall_score'] < 0.8)])
        fair = len(successful_tests[(successful_tests['overall_score'] >= 0.4) & (successful_tests['overall_score'] < 0.6)])
        poor = len(successful_tests[successful_tests['overall_score'] < 0.4])
        
        report += f"""
📊 SCORE DISTRIBUTION:
   • Excellent (≥0.8): {excellent} questions ({excellent/len(successful_tests)*100:.1f}%)
   • Good (0.6-0.8): {good} questions ({good/len(successful_tests)*100:.1f}%)
   • Fair (0.4-0.6): {fair} questions ({fair/len(successful_tests)*100:.1f}%)
   • Poor (<0.4): {poor} questions ({poor/len(successful_tests)*100:.1f}%)

🩺 MEDICAL-SPECIFIC RECOMMENDATIONS:
"""
        
        if avg_semantic < 0.6:
            report += "   • Improve context retrieval for better semantic understanding\n"
        if avg_medical < 0.7:
            report += "   • Focus on preserving medical terminology in responses\n"
        if avg_amount < 0.8:
            report += "   • Enhance number/currency extraction and preservation\n"
        if avg_yes_no < 0.8:
            report += "   • Improve yes/no classification for coverage questions\n"
        if avg_response_time > 15:
            report += "   • Optimize response time for better user experience\n"
        
        report += f"""
🎯 MEDICAL RAG SYSTEM STRENGTHS:
   • {"✅" if avg_overall >= 0.7 else "⚠️"} Overall accuracy: {avg_overall*100:.1f}%
   • {"✅" if avg_medical >= 0.7 else "⚠️"} Medical terminology handling
   • {"✅" if avg_amount >= 0.8 else "⚠️"} Financial information accuracy
   • {"✅" if avg_yes_no >= 0.8 else "⚠️"} Coverage question accuracy
"""
        
        return report

def main():
    """Main function to run medical semantic evaluation."""
    print("🏥 Medical RAG System - Advanced Semantic Evaluation")
    print("="*60)
    
    # Configuration
    API_BASE_URL = "http://localhost:8000"
    AUTH_TOKEN = "09988a27dc0bf3ef755e893e2e6650693e4009189215f7824b023cc07db59b1b"
    
    # Initialize evaluator
    evaluator = MedicalSemanticEvaluator(API_BASE_URL, AUTH_TOKEN)
    
    # Check if ground truth file exists
    ground_truth_file = "ground_truth_dataset.json"
    try:
        with open(ground_truth_file, 'r') as f:
            json.load(f)
        print(f"✅ Found medical ground truth dataset: {ground_truth_file}")
    except FileNotFoundError:
        print(f"❌ Ground truth file not found: {ground_truth_file}")
        print("💡 Run 'python create_ground_truth.py' first to create a dataset")
        return
    
    # Run evaluation
    results_df = evaluator.test_medical_dataset(ground_truth_file)
    
    # Generate and display report
    report = evaluator.generate_medical_report(results_df)
    print(report)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_filename = f"medical_semantic_evaluation_{timestamp}.csv"
    results_df.to_csv(csv_filename, index=False)
    print(f"💾 Detailed results saved to: {csv_filename}")
    
    # Save report
    report_filename = f"medical_evaluation_report_{timestamp}.txt"
    with open(report_filename, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"📄 Report saved to: {report_filename}")

if __name__ == "__main__":
    main()
