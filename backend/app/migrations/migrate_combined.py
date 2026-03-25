import sys
import os

# Get the current directory
current_dir = os.path.dirname(os.path.abspath(__file__))
# Get the backend directory (parent of app)
backend_dir = os.path.dirname(os.path.dirname(current_dir))

# Add backend directory to Python path
sys.path.insert(0, backend_dir)

print(f"Current directory: {current_dir}")
print(f"Backend directory added to path: {backend_dir}")

try:
    from app.models.database import engine, Base
    import app.models.incident  # This imports and registers the Incident model with Base
    print("✓ Successfully imported app modules")
except ImportError as e:
    print(f"✗ Import error: {e}")
    print("Python path contents:")
    for path in sys.path:
        print(f"  - {path}")
    sys.exit(1)

def create_tables():
    """Create all database tables."""
    try:
        print("Creating database tables...")
        
        # Create all tables using the shared Base
        Base.metadata.create_all(bind=engine)
        
        print("✓ Database tables created successfully!")
        print(f"✓ Database file: {os.path.abspath('incidents.db')}")
        
        # Verify tables were created
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"✓ Tables created: {tables}")
        
        # Check Incident table columns
        if 'incidents' in tables:
            columns = inspector.get_columns('incidents')
            print(f"✓ Incident table has {len(columns)} columns")
            
    except Exception as e:
        print(f"✗ Error creating tables: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    create_tables()