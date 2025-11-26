import sqlite3
import pandas as pd
import os

# --- FIX: Go up 3 levels because we are now in agent/tools/ ---
# File is at: project/agent/tools/sqlite_tool.py
# Level 1 up: project/agent/tools
# Level 2 up: project/agent
# Level 3 up: project/ (Root)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "northwind.sqlite")


def get_existing_tables(conn):
    """Helper to list all actual tables in the DB."""
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    return [row[0] for row in cursor.fetchall()]


def init_views():
    """
    Safely creates 'order_items' view only if needed.
    """
    # Ensure DB exists before connecting
    if not os.path.exists(DB_PATH):
        print(f"Warning: Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    try:
        tables = get_existing_tables(conn)

        # Handle "Order Details" -> "order_items"
        if "Order Details" in tables:
            conn.execute('CREATE VIEW IF NOT EXISTS order_items AS SELECT * FROM "Order Details";')
        elif "OrderDetails" in tables:
            conn.execute('CREATE VIEW IF NOT EXISTS order_items AS SELECT * FROM OrderDetails;')

        conn.commit()
    except Exception as e:
        print(f"View Initialization Warning: {e}")
    finally:
        conn.close()


def get_schema_info() -> str:
    """
    Returns a clean schema summary for the LLM.
    """
    if not os.path.exists(DB_PATH):
        return "Error: Database file not found."

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    target_names = ["Orders", "Products", "Customers", "Categories", "Suppliers", "order_items"]
    schema_lines = ["Database Schema:"]

    cursor.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view');")
    all_items = [r[0] for r in cursor.fetchall()]

    for target in target_names:
        actual_name = next((x for x in all_items if x.lower() == target.lower()), None)

        if actual_name:
            try:
                cursor.execute(f"PRAGMA table_info('{actual_name}')")
                columns = cursor.fetchall()
                if columns:
                    col_strs = [f"{col[1]} ({col[2]})" for col in columns]
                    schema_lines.append(f"- Table '{target}': {', '.join(col_strs)}")
            except Exception:
                continue

    conn.close()
    return "\n".join(schema_lines)


def execute_sql_query(query: str):
    if not query.strip().lower().startswith("select"):
        return None, "Error: Only SELECT queries are permitted."

    if not os.path.exists(DB_PATH):
        return None, "Error: Database file not found."

    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query(query, conn)
        return df.to_dict(orient="records"), None
    except Exception as e:
        return None, str(e)
    finally:
        conn.close()


# Initialize on import
init_views()