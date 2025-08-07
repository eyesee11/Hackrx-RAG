#!/usr/bin/env python3
"""
Accuracy Testing Script for HackRx Smart RAG System
This script helps evaluate the accuracy of your RAG system answers.
"""

import requests
import json
import time
from typing import List, Dict, Any
import pandas as pd
from datetime import datetime

# Configuration
API_BASE_URL = "http://localhost:8000"
# Also works with ngrok URL: "https://8ce83bbba509.ngrok-free.app"
AUTH_TOKEN = "09988a27dc0bf3ef755e893e2e6650693e4009189215f7824b023cc07db59b1b"

# Test cases with expected answers for Indian Constitution (using demo PDF)
TEST_CASES = [
    {
        "question": "What are the fundamental rights mentioned in the Constitution?",
        "expected_keywords": ["fundamental", "rights", "equality", "freedom", "constitutional"],
        "expected_type": "descriptive",
        "document_url": "https://www.pdf995.com/samples/pdf.pdf"
    },
    {
        "question": "Who is the Head of State in India according to the Constitution?",
        "expected_keywords": ["president", "head", "state", "india"],
        "expected_type": "descriptive",
        "document_url": "https://www.pdf995.com/samples/pdf.pdf"
    },
    {
        "question": "What does this document contain?",
        "expected_keywords": ["pdf", "document", "sample", "test"],
        "expected_type": "descriptive",
        "document_url": "https://www.pdf995.com/samples/pdf.pdf"
    }
]

class AccuracyTester:
    def __init__(self, base_url: str, auth_token: str):
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {auth_token}",
            "Content-Type": "application/json"
        }
        self.results = []
    
    def test_single_question(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """Test a single question and evaluate the answer."""
        try:
            # Make API request
            payload = {
                "documents": test_case["document_url"],
                "questions": [test_case["question"]]
            }
            
            start_time = time.time()
            response = requests.post(
                f"{self.base_url}/hackrx/run",
                headers=self.headers,
                json=payload,
                timeout=60
            )
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                answer = response.json()["answers"][0]
                accuracy_score = self.evaluate_answer(answer, test_case)
                
                result = {
                    "question": test_case["question"],
                    "answer": answer,
                    "expected_type": test_case["expected_type"],
                    "expected_keywords": test_case["expected_keywords"],
                    "accuracy_score": accuracy_score,
                    "response_time": response_time,
                    "status": "success",
                    "timestamp": datetime.now().isoformat()
                }
            else:
                result = {
                    "question": test_case["question"],
                    "answer": f"Error: {response.status_code} - {response.text}",
                    "accuracy_score": 0.0,
                    "response_time": response_time,
                    "status": "error",
                    "timestamp": datetime.now().isoformat()
                }
        
        except Exception as e:
            result = {
                "question": test_case["question"],
                "answer": f"Exception: {str(e)}",
                "accuracy_score": 0.0,
                "response_time": 0.0,
                "status": "exception",
                "timestamp": datetime.now().isoformat()
            }
        
        return result
    
    def evaluate_answer(self, answer: str, test_case: Dict[str, Any]) -> float:
        """Evaluate answer accuracy based on keywords and type."""
        score = 0.0
        answer_lower = answer.lower()
        
        # Check for expected keywords (40% of score)
        keyword_matches = 0
        for keyword in test_case["expected_keywords"]:
            if keyword.lower() in answer_lower:
                keyword_matches += 1
        
        keyword_score = (keyword_matches / len(test_case["expected_keywords"])) * 0.4
        
        # Check answer type appropriateness (60% of score)
        type_score = 0.0
        expected_type = test_case["expected_type"]
        
        if expected_type == "yes_no":
            if any(word in answer_lower for word in ["yes", "no", "covered", "not covered"]):
                type_score = 0.6
        elif expected_type == "amount":
            if any(symbol in answer for symbol in ["$", "₹", "amount", "cost"]):
                type_score = 0.6
        elif expected_type == "descriptive":
            if len(answer.split()) > 5:  # Descriptive answers should be longer
                type_score = 0.6
        
        # Additional checks
        if "error" in answer_lower or "unable" in answer_lower:
            type_score = 0.0
        
        return keyword_score + type_score
    
    def run_all_tests(self, test_cases: List[Dict[str, Any]]) -> pd.DataFrame:
        """Run all test cases and return results."""
        print("🧪 Starting accuracy testing...")
        print(f"📊 Running {len(test_cases)} test cases\n")
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"Testing {i}/{len(test_cases)}: {test_case['question'][:50]}...")
            result = self.test_single_question(test_case)
            self.results.append(result)
            
            # Print immediate feedback
            if result["status"] == "success":
                print(f"✅ Score: {result['accuracy_score']:.2f} | Time: {result['response_time']:.1f}s")
                print(f"📝 Answer: {result['answer'][:100]}...")
            else:
                print(f"❌ {result['status']}: {result['answer'][:100]}")
            print("-" * 50)
        
        return pd.DataFrame(self.results)
    
    def generate_report(self, df: pd.DataFrame) -> str:
        """Generate a comprehensive accuracy report."""
        successful_tests = df[df['status'] == 'success']
        
        if len(successful_tests) == 0:
            return "❌ No successful tests to analyze!"
        
        avg_accuracy = successful_tests['accuracy_score'].mean()
        avg_response_time = successful_tests['response_time'].mean()
        success_rate = len(successful_tests) / len(df) * 100
        
        report = f"""
🎯 ACCURACY REPORT
{'='*50}
📊 Overall Statistics:
   • Success Rate: {success_rate:.1f}% ({len(successful_tests)}/{len(df)} tests)
   • Average Accuracy Score: {avg_accuracy:.2f}/1.0 ({avg_accuracy*100:.1f}%)
   • Average Response Time: {avg_response_time:.1f} seconds

📈 Score Distribution:
   • Excellent (>0.8): {len(successful_tests[successful_tests['accuracy_score'] > 0.8])} tests
   • Good (0.6-0.8): {len(successful_tests[(successful_tests['accuracy_score'] >= 0.6) & (successful_tests['accuracy_score'] <= 0.8)])} tests
   • Poor (<0.6): {len(successful_tests[successful_tests['accuracy_score'] < 0.6])} tests

⚡ Performance:
   • Fastest Response: {successful_tests['response_time'].min():.1f}s
   • Slowest Response: {successful_tests['response_time'].max():.1f}s
"""
        
        # Add detailed results
        report += "\n📋 DETAILED RESULTS:\n" + "="*50 + "\n"
        for _, row in df.iterrows():
            status_emoji = "✅" if row['status'] == 'success' else "❌"
            report += f"{status_emoji} Score: {row['accuracy_score']:.2f} | {row['response_time']:.1f}s\n"
            report += f"❓ Q: {row['question']}\n"
            report += f"💬 A: {row['answer'][:150]}...\n"
            report += "-" * 30 + "\n"
        
        return report

def main():
    """Main function to run accuracy tests."""
    print("🚀 HackRx Smart RAG - Accuracy Testing")
    print("="*50)
    
    # Initialize tester
    tester = AccuracyTester(API_BASE_URL, AUTH_TOKEN)
    
    # Check if server is running
    try:
        health_response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if health_response.status_code == 200:
            print("✅ Server is running and healthy")
        else:
            print(f"⚠️ Server health check failed: {health_response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to server: {e}")
        print("💡 Make sure your server is running on http://localhost:8000")
        return
    
    # Run tests
    results_df = tester.run_all_tests(TEST_CASES)
    
    # Generate and display report
    report = tester.generate_report(results_df)
    print(report)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_filename = f"accuracy_test_results_{timestamp}.csv"
    results_df.to_csv(csv_filename, index=False)
    print(f"💾 Results saved to: {csv_filename}")
    
    # Save report
    report_filename = f"accuracy_report_{timestamp}.txt"
    with open(report_filename, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"📄 Report saved to: {report_filename}")

if __name__ == "__main__":
    main()
