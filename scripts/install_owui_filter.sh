#!/bin/bash
# Install the AMS filter into Open WebUI's database
# Run this once after setting up OWUI

FILTER_ID="ams-filter"
FILTER_NAME="AMS Filter"

# Get the filter content
CONTENT=$(cat scripts/owui-filter/filter_code.py)

# Insert into OWUI database
docker exec open-webui python3 -c "
import sqlite3
conn = sqlite3.connect('/app/backend/data/webui.db')
c = conn.cursor()
c.execute('SELECT id FROM function WHERE id=\"'\"$FILTER_ID\"'\"')
if not c.fetchone():
    c.execute('''INSERT INTO function (id, user_id, name, type, content, is_active, is_global, updated_at, created_at)
                 VALUES (?, ?, ?, ?, ?, 1, 1, strftime('%s','now'), strftime('%s','now'))''',
            ('$FILTER_ID', 'admin', '$FILTER_NAME', 'filter', '''$CONTENT'''))
    conn.commit()
    print('Filter installed')
else:
    c.execute('''UPDATE function SET name=?, type=?, content=?, is_active=1, is_global=1, updated_at=strftime('%s','now')
                 WHERE id=?''', ('$FILTER_NAME', 'filter', '''$CONTENT''', '$FILTER_ID'))
    conn.commit()
    print('Filter updated')
conn.close()
"

echo "Restart OWUI: docker restart open-webui"
