import pyodbc
import time

# Database connection - UPDATE THESE VALUES
SERVER = r'DESKTOP-3RFRVQU\VERITRAX'  # e.g., 'localhost' or '192.168.1.100'
DATABASE = 'AxTrax1'  # e.g., 'SalesDB'

# Table to monitor
TABLE_NAME = 'dbo.tblEvents'  # e.g., 'Orders'
PRIMARY_KEY = 'IdAutoEvents'  # Your table's primary key column name

# Connection string
conn_str = (
     f'DRIVER={{ODBC Driver 17 for SQL Server}};'
     f'SERVER={SERVER};'
     f'DATABASE={DATABASE};'
     f'Trusted_Connection=yes;'
)

print("=" * 50)
print("Change Tracking Monitor - Simple Test")
print("=" * 50)

# Connect to database
conn = pyodbc.connect(conn_str)
cursor = conn.cursor()

# Get starting version
cursor.execute("SELECT CHANGE_TRACKING_CURRENT_VERSION()")
last_version = cursor.fetchone()[0]
print(f"\nStarting from version: {last_version}")
print(f"Monitoring table: {TABLE_NAME}")
print("\nWaiting for new records... (Press Ctrl+C to stop)\n")

try:
    while True:
        # Check for changes
        query = f"""
            SELECT 
                t.*,
                ct.SYS_CHANGE_VERSION
            FROM {TABLE_NAME} t
            RIGHT OUTER JOIN CHANGETABLE(CHANGES {TABLE_NAME}, ?) AS ct
                ON t.{PRIMARY_KEY} = ct.{PRIMARY_KEY}
            WHERE ct.SYS_CHANGE_OPERATION = 'I'
            ORDER BY ct.SYS_CHANGE_VERSION
        """

        cursor.execute(query, last_version)
        new_records = cursor.fetchall()

        # Process new records
        for record in new_records:
            print(f"🎉 NEW RECORD DETECTED!")
            print(f"   Version: {record.SYS_CHANGE_VERSION}")
            print(f"   Data: {record}")
            print("-" * 50)

            # Update last processed version
            last_version = record.SYS_CHANGE_VERSION

        # Wait 2 seconds before checking again
        time.sleep(2)

except KeyboardInterrupt:
    print("\n\nMonitoring stopped by user.")
finally:
    cursor.close()
    conn.close()
    print("Connection closed.")