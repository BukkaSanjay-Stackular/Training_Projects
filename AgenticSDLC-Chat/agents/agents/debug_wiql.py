#!/usr/bin/env python3
"""
Debug WIQL queries - raw API responses.
"""

import os
import base64
import requests
import json
from dotenv import load_dotenv

load_dotenv()

TOKEN   = os.getenv("AZURE_DEVOPS_TOKEN")
ORG     = os.getenv("AZURE_DEVOPS_ORG")
PROJECT = os.getenv("AZURE_DEVOPS_PROJECT")
BASE    = f"https://dev.azure.com/{ORG}"

def get_headers():
    encoded = base64.b64encode(f":{TOKEN}".encode()).decode()
    return {
        "Authorization": f"Basic {encoded}",
        "Content-Type": "application/json"
    }

print("=" * 70)
print("DEBUG: WIQL Query Testing")
print("=" * 70)
print(f"ORG: {ORG}")
print(f"PROJECT: {PROJECT}")

# Test 1: Simple WIQL query
print("\n[TEST 1] Testing simple WIQL - ALL work items")
print("-" * 70)

wiql_query = f"""
SELECT [System.Id], [System.Title], [System.State],
       [System.WorkItemType], [System.AssignedTo],
       [System.IterationPath], [System.Priority],
       [System.CreatedDate], [System.ChangedDate]
FROM WorkItems
WHERE [System.TeamProject] = '{PROJECT}'
ORDER BY [System.ChangedDate] DESC
"""

print("WIQL Query:")
print(wiql_query)
print("\nSending request...")

url = f"{BASE}/{PROJECT}/_apis/wit/wiql"
payload = {"query": wiql_query}

response = requests.post(
    url,
    headers=get_headers(),
    json=payload,
    params={"api-version": "7.1"},
    timeout=10
)

print(f"Status Code: {response.status_code}")
print(f"Response JSON:")
print(json.dumps(response.json(), indent=2))

# Test 2: Sprint 1 query
print("\n\n[TEST 2] Testing WIQL - Sprint 1 items")
print("-" * 70)

sprint_wiql = f"""
SELECT [System.Id], [System.Title], [System.State],
       [System.WorkItemType], [System.AssignedTo],
       [System.IterationPath], [System.Priority]
FROM WorkItems
WHERE [System.TeamProject] = '{PROJECT}'
AND [System.IterationPath] UNDER '{PROJECT}\\Sprint 1'
ORDER BY [System.Id] ASC
"""

print("WIQL Query:")
print(sprint_wiql)
print("\nSending request...")

payload2 = {"query": sprint_wiql}

response2 = requests.post(
    url,
    headers=get_headers(),
    json=payload2,
    params={"api-version": "7.1"},
    timeout=10
)

print(f"Status Code: {response2.status_code}")
print(f"Response JSON:")
print(json.dumps(response2.json(), indent=2))
