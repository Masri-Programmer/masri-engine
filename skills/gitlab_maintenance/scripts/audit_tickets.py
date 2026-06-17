
import sys
import os
import json
import urllib.request
import urllib.parse
from datetime import datetime, timedelta

# Path to gitlab integration config
CONFIG_PATH = os.path.abspath('.agent/skills/gitlab_integration/config.json')

def load_config():
    with open(CONFIG_PATH, 'r') as f:
        return json.load(f)

def make_request(config, endpoint, params=None):
    url = f"{config['gitlab_url']}/api/v4/{endpoint}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    
    req = urllib.request.Request(url)
    req.add_header('PRIVATE-TOKEN', config['private_token'])
    
    try:
        with urllib.request.urlopen(req) as response:
            return json.load(response)
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        sys.exit(1)

def analyze_tickets():
    config = load_config()
    endpoint = f"projects/{config['project_id']}/issues"
    
    # Fetch all open issues (limit 100 for now)
    params = {
        'state': 'opened',
        'per_page': 100,
        'scope': 'all'
    }
    
    issues = make_request(config, endpoint, params)
    
    print(f"Analyzing {len(issues)} open tickets...\n")
    
    candidates = {
        'to_close': [],
        'needs_info': [],
        'stale': [],
        'duplicates': []
    }
    
    titles = {}
    
    for issue in issues:
        iid = issue['iid']
        title = issue['title']
        desc = issue['description'] or ""
        created_at = issue['created_at'] # ISO format
        updated_at = issue['updated_at']
        labels = issue['labels']
        
        # Check for empty/short description
        if len(desc.strip()) < 10:
            candidates['needs_info'].append(issue)
            
        # Check for test/nonsense titles
        lower_title = title.lower()
        if 'test' in lower_title or 'hallo' in lower_title or 'asdf' in lower_title:
             candidates['to_close'].append(issue)
             
        # Check duplicates
        if title in titles:
            candidates['duplicates'].append((issue, titles[title]))
        titles[title] = issue
        
        # Check Staleness (e.g. no update in 6 months)
        # Simple string compare works for ISO date sorting roughly, but parsing is better
        # Skipping exact date parsing for dependency reasons, assuming standard ISO strings
        # "2025-01-01..."
        
        # Heuristic: Identify potential "Done" tickets based on labels
        if 'Done' in labels or 'Fertig' in labels:
             candidates['to_close'].append(issue)

    print("=== POTENTIAL CANDIDATES FOR CLEANUP ===\n")
    
    if candidates['to_close']:
        print("--- CANDIDATES: IRRELEVANT / DONE / NONSENSE ---")
        for i in candidates['to_close']:
            print(f"#{i['iid']} - {i['title']} (Labels: {i['labels']})")
    
    if candidates['needs_info']:
        print("\n--- CANDIDATES: MISSING DESCRIPTION / NEEDS INFO ---")
        for i in candidates['needs_info']:
            # Avoid printing if already in to_close
            if i in candidates['to_close']: continue
            print(f"#{i['iid']} - {i['title']}")
            
    if candidates['duplicates']:
        print("\n--- CANDIDATES: DUPLICATES ---")
        for i, original in candidates['duplicates']:
            print(f"#{i['iid']} - {i['title']} (Possible duplicate of #{original['iid']})")
            
    print("\n--- FULL LIST OVERVIEW ---")
    for i in issues:
         print(f"#{i['iid']} - {i['title']} [{i['author']['name']}]")

if __name__ == "__main__":
    analyze_tickets()
