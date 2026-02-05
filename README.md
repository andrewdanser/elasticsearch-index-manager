# Elasticsearch Index Manager

Python script for managing Elasticsearch index retention and cleanup.

## Features

- Automatically delete old indices based on retention policy
- Dry-run mode to preview changes
- Works with date-based index naming (e.g., `logs-2024.01.15`)

## Usage

```bash
# Dry run to see what would be deleted
python3 index-manager.py --host http://localhost:9200 --prefix logs --retention-days 30 --dry-run

# Actually delete old indices
python3 index-manager.py --host http://localhost:9200 --prefix logs --retention-days 30
```

## Requirements

```bash
pip install requests
```

Perfect for automated cleanup cron jobs! 🧹
