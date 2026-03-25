# Script to fix the Base import in incident.py
import os

# Read the incident.py file
with open('app/models/incident.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Create a new list for the fixed content
new_lines = []
skip_next = False
base_import_added = False

for i, line in enumerate(lines):
    # Skip the declarative_base import line
    if 'from sqlalchemy.ext.declarative import declarative_base' in line:
        skip_next = True
        continue
    
    # Skip the Base = declarative_base() line
    if 'Base = declarative_base()' in line:
        # Add the correct import if we haven't already
        if not base_import_added:
            new_lines.append('from app.models.database import Base\n')
            base_import_added = True
        continue
    
    # If we're skipping the next line (which would be Base = declarative_base())
    if skip_next:
        skip_next = False
        # Check if this is the Base = line
        if 'Base = declarative_base()' not in line:
            # If not, we need to add the correct import
            if not base_import_added:
                new_lines.append('from app.models.database import Base\n')
                base_import_added = True
            new_lines.append(line)
        continue
    
    new_lines.append(line)

# If we never added the Base import, add it at the beginning (after imports)
if not base_import_added:
    # Find where to insert the import (after the last import)
    for i, line in enumerate(new_lines):
        if line.strip().startswith('from ') or line.strip().startswith('import '):
            continue
        else:
            # Insert after the imports section
            new_lines.insert(i, 'from app.models.database import Base\n')
            break
    else:
        # If all lines are imports, add at the end of imports
        new_lines.append('from app.models.database import Base\n')

# Write the fixed content to a new file
with open('app/models/incident_fixed.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("✓ Fixed file created: app/models/incident_fixed.py")
print("Please review the file and then replace the original:")
print("Copy-Item app/models/incident_fixed.py app/models/incident.py -Force")