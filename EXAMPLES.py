"""
QUICK START EXAMPLES
====================
"""

# Example 1: Analyze SQL Injection Vulnerability
# ================================================

import requests
import json

BASE_URL = "http://localhost:8000"

# Code with SQL injection vulnerability
vulnerable_code = """
user_id = request.args['id']
query = "SELECT * FROM users WHERE id = " + str(user_id)
result = db.execute(query)
"""

# Analyze the code
response = requests.post(
    f"{BASE_URL}/analyze",
    json={"code": vulnerable_code}
)

if response.status_code == 200:
    result = response.json()
    print("SQL Injection Analysis Results:")
    print(f"  Label: {result['label']}")
    print(f"  Confidence: {result['confidence']:.2f}")
    print(f"  Type: {result['vulnerability_type']}")
    print(f"  Risk Level: {result['risk_level']}")
    print(f"  Explanation: {result['explanation']}")
    print(f"  Fix: {result['fix_suggestion']}")


# Example 2: Analyze XSS Vulnerability
# ======================================

xss_vulnerable = """
user_input = request.args.get('username')
response_html = f"<h1>Welcome {user_input}</h1>"
return response_html
"""

response = requests.post(
    f"{BASE_URL}/analyze",
    json={"code": xss_vulnerable}
)

if response.status_code == 200:
    result = response.json()
    print("\nXSS Analysis Results:")
    print(f"  Label: {result['label']}")
    print(f"  Confidence: {result['confidence']:.2f}")
    print(f"  Mitigations: {[m['fix'] for m in result['mitigations']]}")


# Example 3: Batch Analysis
# ===========================

codes_to_analyze = [
    "db.execute('SELECT * FROM users WHERE id = ' + user_id)",
    "os.system('ls -la ' + user_input)",
    "filepath = os.path.join('/data', filename)",
    "query = db.execute('SELECT * FROM users WHERE id = ?', [user_id])",  # Safe
]

response = requests.post(
    f"{BASE_URL}/batch_analyze",
    json={"codes": codes_to_analyze}
)

if response.status_code == 200:
    results = response.json()
    print(f"\nBatch Analysis Results ({results['count']} codes):")
    for i, analysis in enumerate(results['analyses'], 1):
        print(f"  Code {i}: {analysis['label']} (confidence: {analysis['confidence']:.2f})")


# Example 4: Monitor Retraining
# ==============================

response = requests.get(f"{BASE_URL}/retraining/status")
status = response.json()

print(f"\nRetraining Status:")
print(f"  Pending samples: {status['pending_samples']}/{status['threshold']}")
print(f"  Ready: {status['ready']}")

if status['last_event']:
    print(f"  Last event: {status['last_event']['timestamp']}")


# Example 5: Explore Knowledge Graph
# ===================================

response = requests.get(
    f"{BASE_URL}/knowledge_graph/vulnerabilities/sql_injection"
)

if response.status_code == 200:
    info = response.json()
    print(f"\nSQL Injection Knowledge Graph Info:")
    print(f"  Similar vulnerabilities: {len(info['similar'])}")
    for similar in info['similar']:
        print(f"    - {similar['vulnerability']}")
    
    print(f"  Mitigations:")
    for fix in info['fixes']:
        print(f"    - {fix['fix']}")


# Example 6: Check System Health
# ===============================

response = requests.get(f"{BASE_URL}/health")
if response.status_code == 200:
    health = response.json()
    print(f"\nSystem Health: {health['status']}")
    print(f"Services: {health['services']}")
