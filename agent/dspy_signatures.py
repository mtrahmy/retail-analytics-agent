import dspy
from pydantic import BaseModel, Field
from typing import Literal


# --- 1. Router Module ---
class RouterSignature(dspy.Signature):
    """
    Classify the question into one of three categories:
    - 'rag': Questions about policies, dates, string definitions, or text documents.
    - 'sql': Questions requiring calculations (sums, counts, averages) on database tables (Orders, Products, etc.).
    - 'hybrid': Questions that need BOTH a text definition (e.g. 'Summer 1997 dates') AND a database calculation.
    """
    question = dspy.InputField(desc="The user's query.")
    classification = dspy.OutputField(desc="One of: 'rag', 'sql', 'hybrid'")


# --- 2. SQL Generation Module ---
class GenerateSQL(dspy.Signature):
    """
    Convert a natural language question into a VALID SQLite query.
    - Use 'order_items' view instead of "Order Details".
    - Use 'strftime' for date operations if needed.
    - Return ONLY the SQL string.
    """
    question = dspy.InputField()
    database_schema = dspy.InputField(desc="The available database schema.") # <--- RENAMED
    sql_query = dspy.OutputField(desc="The executable SQLite query string.")


# --- 3. Synthesizer (Final Answer) Module ---
class SynthesizerSignature(dspy.Signature):
    """
    Generate a final answer based on the context and SQL results.
    - strictly follow the 'format_hint' (e.g. return an integer, or a JSON object).
    - include specific citations to database tables or document chunks used.
    """
    question = dspy.InputField()
    format_hint = dspy.InputField(desc="The expected output format (e.g., int, float, json).")

    # Context inputs (optional depending on path)
    retrieved_docs = dspy.InputField(desc="Snippets from text documents.", optional=True)
    sql_query = dspy.InputField(desc="The SQL query executed.", optional=True)
    sql_result = dspy.InputField(desc="The rows returned by the database.", optional=True)

    # Outputs
    final_answer = dspy.OutputField(desc="The precise answer matching format_hint.")
    explanation = dspy.OutputField(desc="A short 1-2 sentence explanation.")
    citations = dspy.OutputField(desc="List of sources used (e.g. ['Orders', 'product_policy::chunk1']).")


# --- Setup Function (to be called later) ---
def setup_dspy():
    # We will configure the Language Model here later
    # For now, we just return true to confirm import works
    return True