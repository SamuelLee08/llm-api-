import json
import httpx
import sys
from datetime import datetime

def run_evals():
    """Run all test cases and report accuracy"""
    
    # Load test cases
    with open("evals/cases.json") as f:
        cases = json.load(f)
    
    results = {
        "total": len(cases),
        "passed": 0,
        "failed": [],
        "timestamp": datetime.now().isoformat()
    }
    
    # Run each test
    for case in cases:
        try:
            # Call endpoint
            response = httpx.post(
                "http://localhost:8000/triage",
                json={"text": case["input"]},
                timeout=60
            )
            
            if response.status_code != 200:
                results["failed"].append({
                    "id": case["id"],
                    "name": case["name"],
                    "reason": f"HTTP {response.status_code}"
                })
                continue
            
            output = response.json()
            
            # Check: category matches
            expected_category = case["expected_output"]["category"]
            if output["category"] != expected_category:
                results["failed"].append({
                    "id": case["id"],
                    "name": case["name"],
                    "reason": f"Expected category {expected_category}, got {output['category']}"
                })
                continue
            
            # Check: confidence is reasonable (within 0.3)
            expected_confidence = case["expected_output"]["confidence"]
            if abs(output["confidence"] - expected_confidence) > 0.3:
                results["failed"].append({
                    "id": case["id"],
                    "name": case["name"],
                    "reason": f"Confidence off: expected ~{expected_confidence}, got {output['confidence']}"
                })
                continue
            
            # PASS
            results["passed"] += 1
        
        except Exception as e:
            results["failed"].append({
                "id": case["id"],
                "name": case["name"],
                "reason": str(e)
            })
    
    # Report
    accuracy = results["passed"] / results["total"] if results["total"] > 0 else 0
    print(f"\n=== EVAL RESULTS ===")
    print(f"Passed: {results['passed']}/{results['total']} ({accuracy*100:.0f}%)")
    print(f"Date: {results['timestamp']}")
    print(f"Prompt: triage-v1")
    
    if results["failed"]:
        print(f"\nFailed cases:")
        for failed in results["failed"]:
            print(f"  - [{failed['id']}] {failed['name']}: {failed['reason']}")
    
    return results

if __name__ == "__main__":
    run_evals()
