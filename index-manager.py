#!/usr/bin/env python3
"""
Elasticsearch Index Manager - Clean up old indices and manage retention
"""

import requests
import argparse
from datetime import datetime, timedelta
import sys

def get_indices(es_host, prefix):
    """Get all indices matching prefix"""
    url = f"{es_host}/_cat/indices/{prefix}*?format=json"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

def parse_date_from_index(index_name, prefix):
    """Extract date from index name (assumes format: prefix-YYYY.MM.DD)"""
    try:
        date_str = index_name.replace(f"{prefix}-", "")
        return datetime.strptime(date_str, "%Y.%m.%d")
    except ValueError:
        return None

def delete_index(es_host, index_name):
    """Delete an index"""
    url = f"{es_host}/{index_name}"
    response = requests.delete(url)
    return response.status_code == 200

def main():
    parser = argparse.ArgumentParser(description='Manage Elasticsearch indices')
    parser.add_argument('--host', default='http://localhost:9200', help='ES host')
    parser.add_argument('--prefix', required=True, help='Index prefix (e.g., logs)')
    parser.add_argument('--retention-days', type=int, default=30, help='Days to keep')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be deleted')
    args = parser.parse_args()

    print(f"🔍 Scanning indices with prefix: {args.prefix}")
    
    try:
        indices = get_indices(args.host, args.prefix)
        cutoff_date = datetime.now() - timedelta(days=args.retention_days)
        
        deleted_count = 0
        for index in indices:
            index_name = index['index']
            index_date = parse_date_from_index(index_name, args.prefix)
            
            if index_date and index_date < cutoff_date:
                size_mb = float(index['store.size'].replace('mb', '').replace('gb', '000'))
                
                if args.dry_run:
                    print(f"[DRY RUN] Would delete: {index_name} ({index['store.size']})")
                else:
                    if delete_index(args.host, index_name):
                        print(f"✅ Deleted: {index_name} ({index['store.size']})")
                        deleted_count += 1
                    else:
                        print(f"❌ Failed to delete: {index_name}")
        
        print(f"\n📊 Summary: {deleted_count} indices deleted")
        
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
