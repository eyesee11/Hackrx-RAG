#!/usr/bin/env python3
"""
Indian Constitution RAG Testing Script
This script demonstrates how to test RAG systems with constitutional law documents.
"""

import requests
import json
import time
from typing import List, Dict, Any
import pandas as pd
from datetime import datetime

class ConstitutionTester:
    def __init__(self, api_base_url: str, auth_token: str):
        self.api_base_url = api_base_url
        self.auth_token = auth_token
        self.headers = {
            "Authorization": f"Bearer {auth_token}",
            "Content-Type": "application/json"
        }
        self.results = []
    
    def create_constitutional_questions(self) -> List[Dict[str, Any]]:
        """Create sample constitutional law questions for testing."""
        return [
            {
                "question": "What are the fundamental rights guaranteed by the Indian Constitution?",
                "expected_answer": "The fundamental rights include Right to Equality (Articles 14-18), Right to Freedom (Articles 19-22), Right against Exploitation (Articles 23-24), Right to Freedom of Religion (Articles 25-28), Cultural and Educational Rights (Articles 29-30), and Right to Constitutional Remedies (Article 32)",
                "category": "fundamental_rights",
                "difficulty": "medium",
                "keywords": ["fundamental", "rights", "equality", "freedom", "religion", "constitutional", "remedies"],
                "type": "descriptive"
            },
            {
                "question": "Who is the head of the executive in India?",
                "expected_answer": "The President of India is the head of the executive branch and the ceremonial head of state",
                "category": "executive",
                "difficulty": "easy",
                "keywords": ["president", "executive", "head", "state"],
                "type": "descriptive"
            },
            {
                "question": "Does the Indian Constitution provide for freedom of speech and expression?",
                "expected_answer": "Yes, Article 19(1)(a) of the Constitution guarantees freedom of speech and expression as a fundamental right",
                "category": "fundamental_rights",
                "difficulty": "easy",
                "keywords": ["yes", "freedom", "speech", "expression", "article", "19"],
                "type": "yes_no"
            },
            {
                "question": "What is the procedure for amending the Constitution?",
                "expected_answer": "Constitutional amendments are made under Article 368, requiring special majority in Parliament and sometimes ratification by state legislatures",
                "category": "amendment",
                "difficulty": "hard",
                "keywords": ["amendment", "article", "368", "parliament", "majority", "procedure"],
                "type": "descriptive"
            },
            {
                "question": "What are the Directive Principles of State Policy?",
                "expected_answer": "Directive Principles (Articles 36-51) are non-justiciable guidelines for the government to establish a welfare state and promote social and economic justice",
                "category": "directive_principles",
                "difficulty": "medium",
                "keywords": ["directive", "principles", "state", "policy", "welfare", "justice"],
                "type": "descriptive"
            },
            {
                "question": "What powers does the Supreme Court have?",
                "expected_answer": "The Supreme Court has original jurisdiction, appellate jurisdiction, advisory jurisdiction, and powers of judicial review to interpret the Constitution",
                "category": "judiciary",
                "difficulty": "medium",
                "keywords": ["supreme", "court", "jurisdiction", "judicial", "review", "powers"],
                "type": "descriptive"
            }
        ]
    
    def test_with_document(self, document_url: str, questions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Test questions against a specific document."""
        results = []
        
        print(f"📄 Testing with document: {document_url}")
        print(f"🧪 Running {len(questions)} constitutional law questions")
        print("="*70)
        
        for i, question_data in enumerate(questions, 1):
            question = question_data["question"]
            print(f"Testing {i}/{len(questions)}: {question[:60]}...")
            
            try:
                payload = {
                    "documents": document_url,
                    "questions": [question]
                }
                
                start_time = time.time()
                response = requests.post(
                    f"{self.api_base_url}/hackrx/run",
                    headers=self.headers,
                    json=payload,
                    timeout=90
                )
                response_time = time.time() - start_time
                
                if response.status_code == 200:
                    answer = response.json()["answers"][0]
                    
                    # Evaluate answer quality
                    accuracy = self.evaluate_constitutional_answer(answer, question_data)
                    
                    result = {
                        "question": question,
                        "answer": answer,
                        "expected_answer": question_data["expected_answer"],
                        "category": question_data["category"],
                        "difficulty": question_data["difficulty"],
                        "accuracy_score": accuracy,
                        "response_time": response_time,
                        "status": "success",
                        "document_url": document_url,
                        "timestamp": datetime.now().isoformat()
                    }
                    
                    print(f"✅ Score: {accuracy:.2f} | Time: {response_time:.1f}s")
                    print(f"📝 Answer: {answer[:80]}...")
                    
                else:
                    result = {
                        "question": question,
                        "answer": f"Error: {response.status_code} - {response.text}",
                        "expected_answer": question_data["expected_answer"],
                        "category": question_data["category"],
                        "difficulty": question_data["difficulty"],
                        "accuracy_score": 0.0,
                        "response_time": response_time,
                        "status": "error",
                        "document_url": document_url,
                        "timestamp": datetime.now().isoformat()
                    }
                    print(f"❌ Error: {response.status_code}")
                
            except Exception as e:
                result = {
                    "question": question,
                    "answer": f"Exception: {str(e)}",
                    "expected_answer": question_data["expected_answer"],
                    "category": question_data["category"],
                    "difficulty": question_data["difficulty"],
                    "accuracy_score": 0.0,
                    "response_time": 0.0,
                    "status": "exception",
                    "document_url": document_url,
                    "timestamp": datetime.now().isoformat()
                }
                print(f"❌ Exception: {str(e)}")
            
            results.append(result)
            print("-" * 50)
        
        return results
    
    def evaluate_constitutional_answer(self, answer: str, question_data: Dict[str, Any]) -> float:
        """Evaluate answer quality for constitutional law questions."""
        score = 0.0
        answer_lower = answer.lower()
        
        # Check for expected keywords (50% of score)
        keyword_matches = 0
        for keyword in question_data["keywords"]:
            if keyword.lower() in answer_lower:
                keyword_matches += 1
        
        keyword_score = (keyword_matches / len(question_data["keywords"])) * 0.5
        
        # Check answer type appropriateness (30% of score)
        type_score = 0.0
        answer_type = question_data["type"]
        
        if answer_type == "yes_no":
            if any(word in answer_lower for word in ["yes", "no", "article", "constitution"]):
                type_score = 0.3
        elif answer_type == "descriptive":
            if len(answer.split()) > 8:  # Constitutional answers should be detailed
                type_score = 0.3
        
        # Check for constitutional terminology (20% of score)
        constitutional_terms = ["constitution", "article", "parliament", "court", "rights", "amendment", "act"]
        term_matches = sum(1 for term in constitutional_terms if term in answer_lower)
        term_score = min(term_matches / len(constitutional_terms), 1.0) * 0.2
        
        # Avoid error responses
        if any(word in answer_lower for word in ["error", "unable", "failed"]):
            return 0.0
        
        return keyword_score + type_score + term_score
    
    def generate_constitutional_report(self, results: List[Dict[str, Any]]) -> str:
        """Generate a comprehensive constitutional law testing report."""
        df = pd.DataFrame(results)
        successful_tests = df[df['status'] == 'success']
        
        if len(successful_tests) == 0:
            return "❌ No successful tests to analyze!"
        
        avg_accuracy = successful_tests['accuracy_score'].mean()
        avg_response_time = successful_tests['response_time'].mean()
        success_rate = len(successful_tests) / len(df) * 100
        
        # Category analysis
        category_scores = successful_tests.groupby('category')['accuracy_score'].agg(['mean', 'count'])
        
        # Difficulty analysis
        difficulty_scores = successful_tests.groupby('difficulty')['accuracy_score'].agg(['mean', 'count'])
        
        report = f"""
⚖️ CONSTITUTIONAL LAW RAG EVALUATION REPORT
{'='*70}

📊 OVERALL PERFORMANCE:
   • Success Rate: {success_rate:.1f}% ({len(successful_tests)}/{len(df)} tests)
   • Average Accuracy Score: {avg_accuracy:.2f}/1.0 ({avg_accuracy*100:.1f}%)
   • Average Response Time: {avg_response_time:.1f} seconds

📚 PERFORMANCE BY CONSTITUTIONAL TOPIC:
"""
        for category, stats in category_scores.iterrows():
            category_name = category.replace('_', ' ').title()
            report += f"   • {category_name}: {stats['mean']:.3f} ({int(stats['count'])} questions)\n"
        
        report += f"\n🎚️ PERFORMANCE BY DIFFICULTY:\n"
        for difficulty, stats in difficulty_scores.iterrows():
            report += f"   • {difficulty.title()}: {stats['mean']:.3f} ({int(stats['count'])} questions)\n"
        
        # Score distribution
        excellent = len(successful_tests[successful_tests['accuracy_score'] >= 0.8])
        good = len(successful_tests[(successful_tests['accuracy_score'] >= 0.6) & (successful_tests['accuracy_score'] < 0.8)])
        fair = len(successful_tests[(successful_tests['accuracy_score'] >= 0.4) & (successful_tests['accuracy_score'] < 0.6)])
        poor = len(successful_tests[successful_tests['accuracy_score'] < 0.4])
        
        report += f"""
📊 SCORE DISTRIBUTION:
   • Excellent (≥0.8): {excellent} questions ({excellent/len(successful_tests)*100:.1f}%)
   • Good (0.6-0.8): {good} questions ({good/len(successful_tests)*100:.1f}%)
   • Fair (0.4-0.6): {fair} questions ({fair/len(successful_tests)*100:.1f}%)
   • Poor (<0.4): {poor} questions ({poor/len(successful_tests)*100:.1f}%)

⚖️ CONSTITUTIONAL LAW RECOMMENDATIONS:
"""
        
        if avg_accuracy < 0.6:
            report += "   • Improve legal document chunking and retrieval strategies\n"
        if avg_response_time > 15:
            report += "   • Optimize processing for legal documents\n"
        if excellent < len(successful_tests) * 0.5:
            report += "   • Enhance constitutional terminology recognition\n"
        
        report += f"""
📋 DETAILED RESULTS:
{'='*50}
"""
        
        for result in results:
            status_emoji = "✅" if result['status'] == 'success' else "❌"
            report += f"{status_emoji} [{result['category']}] Score: {result['accuracy_score']:.2f}\n"
            report += f"❓ Q: {result['question']}\n"
            report += f"💬 A: {result['answer'][:100]}...\n"
            report += f"📖 Expected: {result['expected_answer'][:100]}...\n"
            report += "-" * 40 + "\n"
        
        return report

def main():
    """Main function to test constitutional law documents."""
    print("⚖️ Constitutional Law RAG Testing System")
    print("="*50)
    
    # Configuration
    API_BASE_URL = "http://localhost:8000"
    AUTH_TOKEN = "09988a27dc0bf3ef755e893e2e6650693e4009189215f7824b023cc07db59b1b"
    
    # Initialize tester
    tester = ConstitutionTester(API_BASE_URL, AUTH_TOKEN)
    
    # Check server health
    try:
        health_response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if health_response.status_code == 200:
            print("✅ Server is running and healthy")
        else:
            print(f"⚠️ Server health check failed: {health_response.status_code}")
            return
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to server: {e}")
        return
    
    # Create constitutional questions
    constitutional_questions = tester.create_constitutional_questions()
    
    # Test with multiple document sources
    test_documents = [
        {
            "name": "Sample PDF (for demo)",
            "url": "https://www.pdf995.com/samples/pdf.pdf",
            "description": "Testing RAG system functionality with sample document"
        }
        # Add more constitutional document URLs here when available
    ]
    
    all_results = []
    
    for doc in test_documents:
        print(f"\n🏛️ Testing with: {doc['name']}")
        print(f"📄 Description: {doc['description']}")
        
        doc_results = tester.test_with_document(doc["url"], constitutional_questions)
        all_results.extend(doc_results)
    
    # Generate comprehensive report
    report = tester.generate_constitutional_report(all_results)
    print(report)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save detailed results
    df = pd.DataFrame(all_results)
    csv_filename = f"constitutional_test_results_{timestamp}.csv"
    df.to_csv(csv_filename, index=False)
    print(f"💾 Detailed results saved to: {csv_filename}")
    
    # Save report
    report_filename = f"constitutional_report_{timestamp}.txt"
    with open(report_filename, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"📄 Report saved to: {report_filename}")
    
    # Create sample questions file for future use
    questions_filename = f"constitutional_questions_{timestamp}.json"
    with open(questions_filename, 'w', encoding='utf-8') as f:
        json.dump(constitutional_questions, f, indent=2)
    print(f"📋 Constitutional questions saved to: {questions_filename}")

if __name__ == "__main__":
    main()
