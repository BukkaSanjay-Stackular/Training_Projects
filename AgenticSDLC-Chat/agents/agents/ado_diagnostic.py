"""
Azure DevOps Diagnostic
========================
Checks exactly what data is coming back from Azure DevOps
to figure out why work items show as 0.

Run from: AgenticSDLC-Chat/agents/agents/
  python ado_diagnostic.py
"""

import os
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN   = os.getenv("AZURE_DEVOPS_TOKEN")
ORG     = os.getenv("AZURE_DEVOPS_ORG")
PROJECT = os.getenv("AZURE_DEVOPS_PROJECT")
BASE    = f"https://dev.azure.com/{ORG}"

def headers():
    encoded = base64.b64encode(f":{TOKEN}".encode()).decode()
    return {
        "Authorization": f"Basic {encoded}",
        "Content-Type": "application/json"
    }

def get(url, params=None):
    p = {"api-version": "7.1"}
    if params:
        p.update(params)
    r = requests.get(url, headers=headers(), params=p, timeout=10)
    return r

def post(url, body):
    r = requests.post(
        url,
        headers=headers(),
        params={"api-version": "7.1"},
        json=body,
        timeout=10
    )
    return r

def section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

# ── 1. Check project ─────────────────────────────────────────
section("1. Project & Config")
print(f"  ORG     : {ORG}")
print(f"  PROJECT : {PROJECT}")
print(f"  BASE    : {BASE}")

# ── 2. Check ALL iterations ──────────────────────────────────
section("2. All Iterations (Sprints)")
r = get(f"{BASE}/{PROJECT}/_apis/work/teamsettings/iterations")
if r.status_code == 200:
    its = r.json().get("value", [])
    print(f"  Found {len(its)} iterations")
    for it in its:
        attrs = it.get("attributes", {})
        start = attrs.get("startDate", "not set")[:10] if attrs.get("startDate") else "not set"
        end   = attrs.get("finishDate", "not set")[:10] if attrs.get("finishDate") else "not set"
        tf    = attrs.get("timeFrame", "unknown")
        print(f"  • {it['name']:<15} {start} → {end}  [{tf}]")
        print(f"    ID: {it['id']}")
else:
    print(f"  ERROR: {r.status_code} — {r.text[:100]}")

# ── 3. ALL work items — no filter ────────────────────────────
section("3. ALL Work Items (no sprint filter)")
wiql = {
    "query": f"""
        SELECT [System.Id], [System.Title], [System.State],
               [System.WorkItemType], [System.IterationPath]
        FROM WorkItems
        WHERE [System.TeamProject] = '{PROJECT}'
        ORDER BY [System.Id] ASC
    """
}
r = post(f"{BASE}/{PROJECT}/_apis/wit/wiql", wiql)
if r.status_code == 200:
    items = r.json().get("workItems", [])
    print(f"  Found {len(items)} total work items")

    if items:
        ids = ",".join(str(i["id"]) for i in items[:20])
        r2  = get(
            f"{BASE}/{PROJECT}/_apis/wit/workitems",
            params={
                "ids": ids,
                "fields": "System.Id,System.Title,System.State,System.WorkItemType,System.IterationPath"
            }
        )
        if r2.status_code == 200:
            for wi in r2.json().get("value", []):
                f = wi["fields"]
                print(f"  #{f['System.Id']:<4} [{f['System.WorkItemType']:<25}] "
                      f"{f['System.Title'][:45]:<45} "
                      f"| {f['System.State']:<10} "
                      f"| {f.get('System.IterationPath','?')}")
else:
    print(f"  ERROR: {r.status_code} — {r.text[:200]}")

# ── 4. Work items by Sprint 1 ────────────────────────────────
section("4. Work Items in Sprint 1 specifically")
wiql_s1 = {
    "query": f"""
        SELECT [System.Id], [System.Title], [System.State]
        FROM WorkItems
        WHERE [System.TeamProject] = '{PROJECT}'
        AND [System.IterationPath] UNDER '{PROJECT}\\Sprint 1'
        ORDER BY [System.Id] ASC
    """
}
r = post(f"{BASE}/{PROJECT}/_apis/wit/wiql", wiql_s1)
if r.status_code == 200:
    items = r.json().get("workItems", [])
    print(f"  Found {len(items)} work items in Sprint 1")
    if items:
        ids = ",".join(str(i["id"]) for i in items)
        r2  = get(
            f"{BASE}/{PROJECT}/_apis/wit/workitems",
            params={"ids": ids, "fields": "System.Id,System.Title,System.State,System.WorkItemType"}
        )
        if r2.status_code == 200:
            for wi in r2.json().get("value", []):
                f = wi["fields"]
                print(f"  #{f['System.Id']} [{f['System.WorkItemType']}] {f['System.Title'][:50]} | {f['System.State']}")
else:
    print(f"  ERROR: {r.status_code} — {r.text[:200]}")

# ── 5. Check iteration path format ───────────────────────────
section("5. Iteration Path Check")
wiql_check = {
    "query": f"""
        SELECT [System.Id], [System.IterationPath]
        FROM WorkItems
        WHERE [System.TeamProject] = '{PROJECT}'
        ORDER BY [System.Id] ASC
    """
}
r = post(f"{BASE}/{PROJECT}/_apis/wit/wiql", wiql_check)
if r.status_code == 200:
    items = r.json().get("workItems", [])
    if items:
        ids = ",".join(str(i["id"]) for i in items[:5])
        r2  = get(
            f"{BASE}/{PROJECT}/_apis/wit/workitems",
            params={"ids": ids, "fields": "System.Id,System.IterationPath"}
        )
        if r2.status_code == 200:
            print("  Sample iteration paths from your work items:")
            for wi in r2.json().get("value", []):
                f = wi["fields"]
                print(f"  #{f['System.Id']} → '{f.get('System.IterationPath','?')}'")
            print("\n  Use the EXACT path shown above in queries")
else:
    print(f"  ERROR: {r.status_code}")

print("\n" + "="*60)
print("  Diagnostic complete")
print("="*60)