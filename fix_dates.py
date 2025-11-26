import sqlite3


def time_travel_db():
    db_path = "data/northwind.sqlite"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print(f"--- Fixing Dates in {db_path} ---")

    # 1. Check current year
    cursor.execute("SELECT OrderDate FROM Orders LIMIT 1")
    first_date = cursor.fetchone()[0]
    print(f"Current Date Sample: {first_date}")

    if "199" in first_date:
        print("Dates are already in the 1990s. No fix needed.")
        conn.close()
        return

    # 2. Shift dates back by 20 years
    # We update OrderDate, RequiredDate, and ShippedDate
    print("Shifting dates back by 20 years...")

    tables_cols = [
        ("Orders", "OrderDate"),
        ("Orders", "RequiredDate"),
        ("Orders", "ShippedDate")
    ]

    try:
        for table, col in tables_cols:
            # SQLite modifier: '-20 years'
            conn.execute(f"UPDATE {table} SET {col} = date({col}, '-20 years') WHERE {col} IS NOT NULL")

        conn.commit()
        print("Success! Dates shifted.")

        # 3. Verify
        cursor.execute("SELECT OrderDate FROM Orders LIMIT 1")
        new_date = cursor.fetchone()[0]
        print(f"New Date Sample: {new_date}")

    except Exception as e:
        print(f"Error executing update: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    time_travel_db()