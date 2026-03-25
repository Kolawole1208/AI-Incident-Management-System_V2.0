import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.getcwd())

try:
    from app.models.database import engine, Base
    from app.models.incident import Incident  # This will register the model
    
    print("✓ Successfully imported app modules")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created successfully!")
    
    # List tables
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"✓ Tables created: {tables}")
    
    # Show the full path to the database
    db_path = os.path.abspath('incidents.db')
    print(f"✓ Database location: {db_path}")
    
except ImportError as e:
    print(f"✗ Import error: {e}")
    print("\nTrying to debug the import path...")
    print(f"Current directory: {os.getcwd()}")
    print(f"Python path: {sys.path}")
    
    # Try to manually find the app module
    if os.path.exists('app'):
        print("✓ 'app' directory exists in current directory")
        if os.path.exists('app/models/database.py'):
            print("✓ 'app/models/database.py' exists")
    else:
        print("✗ 'app' directory not found in current directory")