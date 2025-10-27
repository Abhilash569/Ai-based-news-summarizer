#!/usr/bin/env python3
"""
Database migration script to add image_url column to existing articles table.
Run this script if you have an existing database without the image_url column.
"""

import sqlite3
import os
from config import Config

def migrate_database():
    """Add image_url column to articles table if it doesn't exist."""
    
    db_path = Config.DATABASE_URL.replace('sqlite:///', '')
    
    if not os.path.exists(db_path):
        print(f"Database file {db_path} does not exist. No migration needed.")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if image_url column already exists
        cursor.execute("PRAGMA table_info(articles)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'image_url' in columns:
            print("✓ image_url column already exists. No migration needed.")
            return
        
        # Add the image_url column
        cursor.execute("ALTER TABLE articles ADD COLUMN image_url VARCHAR(1000)")
        conn.commit()
        
        print("✓ Successfully added image_url column to articles table.")
        
        # Show table structure
        cursor.execute("PRAGMA table_info(articles)")
        columns = cursor.fetchall()
        print("\nUpdated table structure:")
        for column in columns:
            print(f"  {column[1]} ({column[2]})")
        
    except Exception as e:
        print(f"✗ Error during migration: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    print("SmartNews Database Migration - Adding Image Support")
    print("=" * 50)
    migrate_database()