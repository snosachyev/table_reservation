#!/usr/bin/env python3
"""Initialize restaurant tables according to requirements"""

import sys
import os
sys.path.append('/app/src')

from sqlalchemy.orm import Session
from src.infrastructure.database.session import engine, SessionLocal
from src.infrastructure.database.models import Table
from src.infrastructure.database.base import CustomBase

def init_tables():
    """Initialize tables according to requirements:
    - 7 tables for 2 persons
    - 6 tables for 3 persons  
    - 3 tables for 6 persons
    """
    
    # Create database tables
    CustomBase.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if tables already exist
        existing_tables = db.query(Table).count()
        if existing_tables > 0:
            print(f"Database already has {existing_tables} tables. Skipping initialization.")
            return
        
        # Create 7 tables for 2 persons
        for i in range(1, 8):
            table = Table(
                table_number=f"T2-{i:02d}",
                capacity=2,
                min_capacity=1,
                location="main",
                status="available",
                features=[]
            )
            db.add(table)
        
        # Create 6 tables for 3 persons
        for i in range(1, 7):
            table = Table(
                table_number=f"T3-{i:02d}",
                capacity=3,
                min_capacity=2,
                location="main",
                status="available",
                features=[]
            )
            db.add(table)
        
        # Create 3 tables for 6 persons
        for i in range(1, 4):
            table = Table(
                table_number=f"T6-{i:02d}",
                capacity=6,
                min_capacity=4,
                location="main",
                status="available",
                features=["large_group"]
            )
            db.add(table)
        
        db.commit()
        print("✅ Successfully initialized restaurant tables:")
        print("   - 7 tables for 2 persons")
        print("   - 6 tables for 3 persons")
        print("   - 3 tables for 6 persons")
        print("   Total: 16 tables")
        
    except Exception as e:
        print(f"❌ Error initializing tables: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_tables()
