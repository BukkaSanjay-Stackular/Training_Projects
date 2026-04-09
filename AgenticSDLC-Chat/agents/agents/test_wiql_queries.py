#!/usr/bin/env python3
"""
Test script to verify WIQL queries for work items.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from connectors.azure import AzureDevOpsConnector

# Initialize connector
connector = AzureDevOpsConnector()

print("=" * 70)
print("Testing WIQL Queries")
print("=" * 70)

# Test 1: Get ALL work items
print("\n[TEST 1] Fetching ALL work items (across all sprints)")
print("-" * 70)
all_items = connector.get_work_items()
print(f"Total work items: {all_items.get('count', 0)}")

if all_items.get('work_items'):
    print(f"Found {len(all_items.get('work_items', []))} work item IDs:")
    for wi in all_items.get('work_items', [])[:15]:
        print(f"  - ID: {wi.get('id')}")

# Test 2: Get work items for Sprint 1
print("\n[TEST 2] Fetching work items for Sprint 1")
print("-" * 70)
sprint1_items = connector.get_work_items_by_sprint("Sprint 1")
print(f"Sprint 1 work items: {sprint1_items.get('count', 0)}")

if sprint1_items.get('work_items'):
    print(f"Found {len(sprint1_items.get('work_items', []))} work item IDs:")
    for wi in sprint1_items.get('work_items', []):
        detail = connector.get_work_item_details(wi.get('id'))
        if 'error' not in detail:
            title = detail.get('title', 'N/A')
            state = detail.get('state', 'N/A')
            sprint = detail.get('iteration', 'N/A')
            print(f"  - ID #{detail.get('id'):2} | {title:50} | {state:10} | {sprint}")

print("\n" + "=" * 70)
print("Test complete!")
print("=" * 70)
