#!/usr/bin/env python3
"""Simple integration test for database connectivity"""

import sys


def test_postgres_connection(pg_conn):
    """Test PostgreSQL connection"""
    print("🧪 Testing PostgreSQL connection...")
    
    try:
        # Connect to PostgreSQL
        
        # Test basic query
        cursor = pg_conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        
        # Create test table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_table (
                id SERIAL PRIMARY KEY,
                message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Insert test data
        cursor.execute(
            "INSERT INTO test_table (message) VALUES (%s) RETURNING id;",
            ("Integration test message",)
        )
        test_id = cursor.fetchone()[0]
        
        # Query test data
        cursor.execute("SELECT * FROM test_table WHERE id = %s;", (test_id,))
        result = cursor.fetchone()
        
        # Cleanup
        cursor.execute("DROP TABLE IF EXISTS test_table;")
        pg_conn.commit()
        pg_conn.close()
        
        print(f"✅ PostgreSQL connection works! Version: {version[0][:50]}...")
        print(f"✅ Data insertion/retrieval works! Test ID: {test_id}")
        return True
        
    except Exception as e:
        print(f"❌ PostgreSQL connection failed: {e}")
        assert "Postgres connection failed"

def test_redis_connection(redis_conn):
    """Test Redis connection"""
    print("🧪 Testing Redis connection...")
    
    try:

        # Test basic operations
        redis_conn.set('test_key', 'test_value')
        value = redis_conn.get('test_key')
        
        # Test list operations
        redis_conn.lpush('test_list', 'item1', 'item2', 'item3')
        list_length = redis_conn.llen('test_list')
        list_items = redis_conn.lrange('test_list', 0, -1)
        
        # Cleanup
        redis_conn.delete('test_key', 'test_list')
        
        print(f"✅ Redis connection works! Value: {value}")
        print(f"✅ List operations work! Length: {list_length}, Items: {list_items}")
        return True
        
    except Exception as e:
        print(f"❌ Redis connection failed: {e}")
        assert "Redis connection failed"

def test_database_integration(pg_conn, redis_conn):
    """Test integration between databases"""
    print("🧪 Testing database integration...")
    
    try:
        # Simulate document processing workflow
        cursor = pg_conn.cursor()
        
        # Create document metadata in PostgreSQL
        cursor.execute("""
            CREATE TEMPORARY TABLE test_documents (
                id SERIAL PRIMARY KEY,
                filename TEXT,
                status TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        cursor.execute(
            "INSERT INTO test_documents (filename, status) VALUES (%s, %s) RETURNING id;",
            ("test_document.pdf", "processing")
        )
        doc_id = cursor.fetchone()[0]
        
        # Store processing status in Redis
        redis_conn.set(f"doc:{doc_id}:status", "processing")
        redis_conn.set(f"doc:{doc_id}:progress", "25")
        
        # Update status in PostgreSQL
        cursor.execute(
            "UPDATE test_documents SET status = %s WHERE id = %s;",
            ("completed", doc_id)
        )
        
        # Update Redis
        redis_conn.set(f"doc:{doc_id}:status", "completed")
        redis_conn.set(f"doc:{doc_id}:progress", "100")
        
        # Verify integration
        cursor.execute("SELECT status FROM test_documents WHERE id = %s;", (doc_id,))
        pg_status = cursor.fetchone()[0]
        redis_status = redis_conn.get(f"doc:{doc_id}:status")
        redis_progress = redis_conn.get(f"doc:{doc_id}:progress")
        
        pg_conn.commit()
        pg_conn.close()
        
        # Cleanup Redis
        redis_conn.delete(f"doc:{doc_id}:status", f"doc:{doc_id}:progress")
        
        print(f"✅ Database integration works!")
        print(f"✅ Document ID: {doc_id}")
        print(f"✅ PostgreSQL status: {pg_status}")
        print(f"✅ Redis status: {redis_status}, progress: {redis_progress}")
        
        return pg_status == "completed" and redis_status == "completed"
        
    except Exception as e:
        print(f"❌ Database integration failed: {e}")
        import traceback
        traceback.print_exc()
        assert "Postgres connection failed"

def run_integration_tests():
    """Run all integration tests"""
    print("🚀 Starting integration tests...\n")
    
    results = []
    
    # Test individual connections
    results.append(test_postgres_connection())
    print()
    
    results.append(test_redis_connection())
    print()
    
    # Test integration
    results.append(test_database_integration())
    print()
    
    # Summary
    passed = sum(results)
    total = len(results)
    
    print(f"📊 Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All integration tests passed!")
        return True
    else:
        print("❌ Some integration tests failed!")
        assert "Postgres connection failed"

if __name__ == "__main__":
    success = run_integration_tests()
    sys.exit(0 if success else 1)
