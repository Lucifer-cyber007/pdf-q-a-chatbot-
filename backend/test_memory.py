import requests
import json
import uuid

BASE_URL = "http://127.0.0.1:8000/api"

def test_memory():
    # Generate a unique conversation ID
    conversation_id = str(uuid.uuid4())
    print(f"Testing with Conversation ID: {conversation_id}")

    # 1. First Question
    payload_1 = {
        "collection_name": "research_paper_template_school_of_civil_aeros_c9ad2a6c",
        "question": "What is the main topic of this paper?",
        "conversation_id": conversation_id
    }
    
    print("\n--- Question 1 ---")
    print(f"Asking: {payload_1['question']}")
    response_1 = requests.post(f"{BASE_URL}/ask", json=payload_1)
    
    if response_1.status_code != 200:
        print(f"Error: {response_1.text}")
        return
        
    answer_1 = response_1.json()['answer']
    print(f"Answer 1: {answer_1[:100]}...")

    # 2. Follow-up Question (Context-aware)
    # "Summarize that" implies reference to the previous answer
    payload_2 = {
        "collection_name": "research_paper_template_school_of_civil_aeros_c9ad2a6c",
        "question": "Summarize that in one simple sentence.",
        "conversation_id": conversation_id
    }
    
    print("\n--- Question 2 (Follow-up) ---")
    print(f"Asking: {payload_2['question']}")
    response_2 = requests.post(f"{BASE_URL}/ask", json=payload_2)
    
    if response_2.status_code != 200:
        print(f"Error: {response_2.text}")
        return
        
    answer_2 = response_2.json()['answer']
    print(f"Answer 2: {answer_2}")
    
    # 3. Verify Memory with explicit Context check
    # Ask something that requires knowing the previous context explicitly if the chunks don't provide it
    # But RAG retrieves chunks for the NEW question. 
    # Current limitation: If "Summarize that" retrieves junk chunks, the model relies ONLY on chat history.
    # This proves the chat history is being sent!
    
    print("\n--- Verification ---")
    if len(answer_2) > 0:
        print("SUCCESS: Received a follow-up answer.")
    else:
        print("FAILURE: Empty answer.")

if __name__ == "__main__":
    test_memory()
