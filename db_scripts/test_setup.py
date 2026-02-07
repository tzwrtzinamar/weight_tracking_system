"""
Test script to verify configuration and database connection
"""
import logging

logging.basicConfig(level=logging.INFO)

print("=" * 60)
print("Testing Configuration and Setup")
print("=" * 60)

# Test 1: Load settings
print("\n1. Testing settings...")
try:
    from config import settings

    settings.validate_settings()
    print("   ✓ Settings loaded successfully")
    print(f"     - Server: {settings.DB_SERVER}")
    print(f"     - Database: {settings.DB_NAME}")
    print(f"     - Events Table: {settings.TABLE_EVENTS}")
    print(f"     - Employees Table: {settings.TABLE_EMPLOYEES}")
    print(f"     - Poll Interval: {settings.POLL_INTERVAL}s")
except Exception as e:
    print(f"   ✗ Settings error: {e}")
    exit(1)

# Test 2: Database connection
print("\n2. Testing database connection...")
try:
    from config.database import test_connection

    if test_connection():
        print("   ✓ Database connection successful")
    else:
        print("   ✗ Database connection failed")
        exit(1)
except Exception as e:
    print(f"   ✗ Database error: {e}")
    exit(1)

# Test 3: Check Change Tracking
print("\n3. Testing Change Tracking...")
try:
    from config.database import get_connection

    conn = get_connection()
    cursor = conn.cursor()

    # Check if change tracking is enabled on database
    cursor.execute("""
                   SELECT is_change_tracking_enabled
                   FROM sys.databases
                   WHERE name = ?
                   """, settings.DB_NAME)

    result = cursor.fetchone()
    if result and result[0] == 1:
        print("   ✓ Change Tracking enabled on database")
    else:
        print("   ✗ Change Tracking NOT enabled on database")
        print("     Run: ALTER DATABASE [YourDB] SET CHANGE_TRACKING = ON")

    # Check if change tracking is enabled on table
    cursor.execute(f"""
        SELECT t.name, ct.is_track_columns_updated_on
        FROM sys.change_tracking_tables ct
        INNER JOIN sys.tables t ON ct.object_id = t.object_id
        WHERE t.name = ?
    """, settings.TABLE_EVENTS.split('.')[-1])

    result = cursor.fetchone()
    if result:
        print(f"   ✓ Change Tracking enabled on {settings.TABLE_EVENTS}")
    else:
        print(f"   ✗ Change Tracking NOT enabled on {settings.TABLE_EVENTS}")
        print(f"     Run: ALTER TABLE {settings.TABLE_EVENTS} ENABLE CHANGE_TRACKING")

    cursor.close()
    conn.close()

except Exception as e:
    print(f"   ⚠ Could not check Change Tracking: {e}")

print("\n" + "=" * 60)
print("✓ Setup verification complete!")
print("=" * 60)
print("\nNext steps:")
print("1. Copy .env.example to .env and configure your settings")
print("2. Ensure Change Tracking is enabled (see above)")
print("3. Run: python main.py")