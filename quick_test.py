#!/usr/bin/env python3
"""
Quick Interactive Testing for RAG System
Simple command-line tool to test your RAG system interactively.
"""

import requests
import json
import time
from datetime import datetime

class QuickTester:
    def __init__(self):
        self.api_base_url = "http://localhost:8000"  # Change if using ngrok
        self.auth_token = "09988a27dc0bf3ef755e893e2e6650693e4009189215f7824b023cc07db59b1b"
        self.headers = {
            "Authorization": f"Bearer {self.auth_token}",
            "Content-Type": "application/json"
        }
        self.test_history = []
    
    def test_question(self, document_url: str, question: str) -> dict:
        """Test a single question and return results."""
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
                timeout=60
            )
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                answer = response.json()["answers"][0]
                result = {
                    "status": "success",
                    "question": question,
                    "answer": answer,
                    "response_time": response_time,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                result = {
                    "status": "error",
                    "question": question,
                    "error": f"{response.status_code}: {response.text}",
                    "response_time": response_time,
                    "timestamp": datetime.now().isoformat()
                }
        
        except Exception as e:
            result = {
                "status": "exception",
                "question": question,
                "error": str(e),
                "response_time": 0,
                "timestamp": datetime.now().isoformat()
            }
        
        self.test_history.append(result)
        return result
    
    def interactive_mode(self):
        """Run interactive testing mode."""
        print("🧪 Interactive RAG Testing Mode")
        print("="*50)
        print("Commands:")
        print("  'quit' or 'q' - Exit")
        print("  'history' - Show test history")
        print("  'clear' - Clear history")
        print("  'save' - Save history to file")
        print("="*50)
        
        # Get document URL once
        document_url = input("📄 Enter document URL: ").strip()
        if not document_url:
            print("❌ Document URL is required")
            return
        
        print(f"✅ Testing with document: {document_url}")
        print("\n💡 Now you can ask questions. Type 'quit' to exit.\n")
        
        while True:
            try:
                question = input("❓ Question: ").strip()
                
                if question.lower() in ['quit', 'q', 'exit']:
                    print("👋 Goodbye!")
                    break
                elif question.lower() == 'history':
                    self.show_history()
                    continue
                elif question.lower() == 'clear':
                    self.test_history.clear()
                    print("🧹 History cleared!")
                    continue
                elif question.lower() == 'save':
                    self.save_history()
                    continue
                elif not question:
                    continue
                
                print("🔄 Processing...")
                result = self.test_question(document_url, question)
                
                if result["status"] == "success":
                    print(f"✅ Answer ({result['response_time']:.1f}s):")
                    print(f"💬 {result['answer']}")
                else:
                    print(f"❌ Error: {result.get('error', 'Unknown error')}")
                
                print("-" * 50)
                
            except KeyboardInterrupt:
                print("\n👋 Interrupted by user. Goodbye!")
                break
    
    def show_history(self):
        """Display test history."""
        if not self.test_history:
            print("📝 No test history available")
            return
        
        print(f"\n📊 Test History ({len(self.test_history)} tests)")
        print("="*50)
        
        for i, test in enumerate(self.test_history, 1):
            status_emoji = "✅" if test["status"] == "success" else "❌"
            print(f"{i}. {status_emoji} [{test['timestamp'][:19]}] ({test['response_time']:.1f}s)")
            print(f"   Q: {test['question'][:60]}...")
            if test["status"] == "success":
                print(f"   A: {test['answer'][:80]}...")
            else:
                print(f"   E: {test.get('error', 'Unknown error')[:60]}...")
            print()
    
    def save_history(self):
        """Save test history to file."""
        if not self.test_history:
            print("📝 No history to save")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"interactive_test_history_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.test_history, f, indent=2)
        
        print(f"💾 History saved to: {filename}")
    
    def batch_test(self, questions: list, document_url: str):
        """Test multiple questions at once."""
        print(f"🧪 Batch testing {len(questions)} questions")
        print("="*50)
        
        for i, question in enumerate(questions, 1):
            print(f"Testing {i}/{len(questions)}: {question[:50]}...")
            result = self.test_question(document_url, question)
            
            if result["status"] == "success":
                print(f"✅ ({result['response_time']:.1f}s): {result['answer'][:100]}...")
            else:
                print(f"❌ Error: {result.get('error', 'Unknown')}")
            print("-" * 30)

def main():
    """Main function."""
    print("🚀 RAG System Quick Tester")
    print("="*30)
    
    tester = QuickTester()
    
    # Check server health
    try:
        health_response = requests.get(f"{tester.api_base_url}/health", timeout=5)
        if health_response.status_code == 200:
            print("✅ Server is running")
        else:
            print(f"⚠️ Server issue: {health_response.status_code}")
    except:
        print("❌ Cannot connect to server")
        print("💡 Make sure server is running on http://localhost:8000")
        return
    
    # Choose mode
    print("\nSelect mode:")
    print("1. Interactive testing")
    print("2. Batch testing (predefined questions)")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == "1":
        tester.interactive_mode()
    elif choice == "2":
        # Example batch questions - customize these
        sample_questions = [
            "What is the deductible amount?",
            "Are pre-existing conditions covered?",
            "What is the maximum coverage limit?",
            "How do I file a claim?",
            "What are the exclusions in this policy?"
        ]
        document_url = input("📄 Enter document URL: ").strip()
        if document_url:
            tester.batch_test(sample_questions, document_url)
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()
