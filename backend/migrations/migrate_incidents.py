# app/migrations/migrate_combined.py
"""
Migration script for the combined incident model with AI fields.
Run: python -m app.migrations.migrate_combined
"""

import sys
import os
import json
from datetime import datetime
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

def migrate_to_combined_schema():
    """Migrate database to the combined schema with AI fields"""
    try:
        from sqlalchemy import create_engine, text
        import sqlite3
        
        # Database path
        db_path = Path(__file__).parent.parent.parent / "incidents.db"
        print(f"📁 Database path: {db_path}")
        
        if not db_path.exists():
            print("❌ Database file not found. Creating new database...")
            db_path.parent.mkdir(parents=True, exist_ok=True)
            # Create an empty database file
            open(db_path, 'w').close()
        
        # Use SQLite
        DATABASE_URL = f"sqlite:///{db_path}"
        
        engine = create_engine(
            DATABASE_URL,
            connect_args={"check_same_thread": False}
        )
        
        # Backup the database
        backup_path = f"{db_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        import shutil
        shutil.copy2(db_path, backup_path)
        print(f"📦 Backup created: {backup_path}")
        
        with engine.connect() as conn:
            # Check if incidents table exists
            result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='incidents'"))
            table_exists = result.fetchone()
            
            if not table_exists:
                print("❌ Incidents table doesn't exist. Creating table with complete schema...")
                # Create the incidents table with ALL fields
                conn.execute(text("""
                    CREATE TABLE incidents (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        incident_id TEXT UNIQUE,
                        title TEXT NOT NULL,
                        description TEXT,
                        category TEXT,
                        severity TEXT DEFAULT 'P3',
                        status TEXT DEFAULT 'new',
                        priority TEXT,
                        source TEXT DEFAULT 'manual',
                        reporter_name TEXT,
                        reporter_email TEXT,
                        assigned_to TEXT,
                        assigned_team TEXT,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        resolved_at DATETIME,
                        sla_status TEXT,
                        business_impact TEXT,
                        
                        -- AI Analysis Fields
                        ai_category TEXT DEFAULT 'Uncategorized',
                        ai_severity TEXT DEFAULT 'P3',
                        ai_priority_score INTEGER DEFAULT 50,
                        ai_confidence REAL DEFAULT 0.85,
                        ai_suggested_solution TEXT,
                        ai_suggested_solutions TEXT DEFAULT '[]',
                        ai_tags TEXT DEFAULT '[]',
                        ai_similar_incidents TEXT DEFAULT '[]',
                        ai_analysis TEXT DEFAULT '{}',
                        
                        -- Service Impact Fields
                        service_impacted TEXT DEFAULT '',
                        affected_users INTEGER DEFAULT 0,
                        
                        -- Raw Data Fields
                        _raw TEXT DEFAULT '{}',
                        _ai_analysis_data TEXT DEFAULT '{}'
                    )
                """))
                conn.commit()
                print("✅ Created new incidents table with complete schema")
                return
            
            # Check current schema
            result = conn.execute(text("PRAGMA table_info(incidents)"))
            columns = {row[1]: row for row in result.fetchall()}
            print(f"📊 Current columns: {list(columns.keys())}")
            
            # ALL columns to add for the new schema (Combined + AI)
            new_columns = [
                # Combined Schema Fields
                ('incident_id', 'TEXT', 'NULL'),
                ('severity', 'TEXT', "'P3'"),
                ('source', 'TEXT', "'manual'"),
                ('assigned_to', 'TEXT', 'NULL'),
                ('assigned_team', 'TEXT', 'NULL'),
                ('resolved_at', 'DATETIME', 'NULL'),
                ('business_impact', 'TEXT', 'NULL'),
                
                # AI Analysis Fields
                ('ai_category', 'TEXT', "'Uncategorized'"),
                ('ai_severity', 'TEXT', "'P3'"),
                ('ai_priority_score', 'INTEGER', '50'),
                ('ai_confidence', 'REAL', '0.85'),
                ('ai_suggested_solution', 'TEXT', 'NULL'),
                ('ai_suggested_solutions', 'TEXT', "'[]'"),
                ('ai_tags', 'TEXT', "'[]'"),
                ('ai_similar_incidents', 'TEXT', "'[]'"),
                ('ai_analysis', 'TEXT', "'{}'"),
                
                # Service Impact Fields
                ('service_impacted', 'TEXT', "''"),
                ('affected_users', 'INTEGER', '0'),
                
                # Raw Data Fields
                ('_raw', 'TEXT', "'{}'"),
                ('_ai_analysis_data', 'TEXT', "'{}'")
            ]
            
            # Add missing columns
            columns_added = 0
            for col_name, col_type, default in new_columns:
                if col_name not in columns:
                    print(f"  ➕ Adding column: {col_name}")
                    if default == 'NULL':
                        conn.execute(text(f"ALTER TABLE incidents ADD COLUMN {col_name} {col_type}"))
                    else:
                        conn.execute(text(f"ALTER TABLE incidents ADD COLUMN {col_name} {col_type} DEFAULT {default}"))
                    columns_added += 1
            
            conn.commit()
            
            if columns_added > 0:
                print(f"✅ Added {columns_added} new columns")
            
            # Now update existing rows with proper values
            result = conn.execute(text("SELECT id, priority, ai_severity, incident_id FROM incidents"))
            incidents = result.fetchall()
            
            print(f"🔄 Updating {len(incidents)} incidents...")
            
            updated_count = 0
            for incident in incidents:
                incident_id = incident[0]
                legacy_priority = incident[1]
                existing_ai_severity = incident[2]
                existing_incident_id = incident[3]
                
                updates = []
                params = {'id': incident_id}
                
                # 1. Generate incident_id if missing
                if not existing_incident_id:
                    new_incident_id = f"INC{int(datetime.now().timestamp() * 1000)}"
                    updates.append("incident_id = :incident_id")
                    params['incident_id'] = new_incident_id
                
                # 2. Determine severity
                severity = 'P3'
                if existing_ai_severity:
                    severity = existing_ai_severity
                elif legacy_priority:
                    priority_map = {
                        'High': 'P1', 'Critical': 'P1', 'Urgent': 'P1',
                        'Medium': 'P2', 'Major': 'P2',
                        'Low': 'P4', 'Minor': 'P3', 'Normal': 'P3', 'Info': 'P4'
                    }
                    severity = priority_map.get(legacy_priority, 'P3')
                
                updates.append("severity = :severity")
                params['severity'] = severity
                
                # 3. Set AI severity if not set
                updates.append("ai_severity = :ai_severity")
                params['ai_severity'] = severity
                
                # 4. Calculate AI priority score
                severity_scores = {'P1': 90, 'P2': 70, 'P3': 50, 'P4': 30}
                ai_priority_score = severity_scores.get(severity, 50)
                updates.append("ai_priority_score = :ai_priority_score")
                params['ai_priority_score'] = ai_priority_score
                
                # 5. Set source if not set
                updates.append("source = 'manual'")
                
                # 6. Create AI analysis JSON
                ai_analysis = {
                    'ai_category': 'Uncategorized',
                    'ai_severity': severity,
                    'ai_priority_score': ai_priority_score,
                    'ai_confidence': 0.85,
                    'ai_suggested_solutions': ['Check system logs', 'Verify service status'],
                    'migrated_at': datetime.now().isoformat(),
                    'version': '2.0'
                }
                updates.append("ai_analysis = :ai_analysis")
                params['ai_analysis'] = json.dumps(ai_analysis)
                
                # Execute update
                if updates:
                    update_query = f"UPDATE incidents SET {', '.join(updates)} WHERE id = :id"
                    conn.execute(text(update_query), params)
                    updated_count += 1
            
            conn.commit()
            print(f"✅ Updated {updated_count} incidents")
            
            # Show summary
            result = conn.execute(text("SELECT severity, COUNT(*) as count FROM incidents GROUP BY severity"))
            print("\n📊 Severity Distribution:")
            for row in result.fetchall():
                print(f"  {row[0]}: {row[1]} incidents")
            
            print("\n" + "=" * 60)
            print("🚀 Migration completed successfully!")
            print("=" * 60)
            print("\n✅ All done! Your database now has:")
            print("   - Combined incident schema")
            print("   - AI analysis fields")
            print("   - Service impact tracking")
            print(f"\n📁 Backup saved at: {backup_path}")
            
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🚀 Starting Combined Schema + AI Migration...")
    migrate_to_combined_schema()