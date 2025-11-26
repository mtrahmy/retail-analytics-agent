import dspy
from dspy.teleprompt import BootstrapFewShot
from agent.dspy_signatures import GenerateSQL
from agent.tools.sqlite_tool import execute_sql_query
from train_sql import train_examples
import os

# 1. Setup Model (Same as before)
lm = dspy.LM(
    model='ollama_chat/phi3.5:3.8b-mini-instruct-q4_K_M',
    api_base='http://localhost:11434',
    temperature=0.0
)
dspy.configure(lm=lm)


# 2. Define the Metric (How do we know if it worked?)
def sql_metric(example, prediction, trace=None):
    """
    Returns True if the generated SQL is valid SQLite and runs without error.
    """
    sql = prediction.sql_query
    # Basic cleanup
    sql = sql.replace("```sql", "").replace("```", "").strip()

    # Check 1: Did it generate instructions instead of code? (Common Phi-3 error)
    if "Instruction" in sql or "Solution" in sql:
        return False

    # Check 2: Does it execute?
    results, error = execute_sql_query(sql)
    if error:
        return False  # Fail
    return True  # Pass


# 3. Run the Optimizer
print("--- Starting DSPy Optimization ---")
print("This may take 2-3 minutes as it 'learns' from your examples...")

# BootstrapFewShot automatically adds examples to the prompt
teleprompter = BootstrapFewShot(metric=sql_metric, max_bootstrapped_demos=4, max_labeled_demos=4)

# We want to optimize the GenerateSQL signature
failed_module = dspy.ChainOfThought(GenerateSQL)

# Run optimization
optimized_program = teleprompter.compile(failed_module, trainset=train_examples)

# 4. Save the result
save_path = "agent/optimized_sql.json"
optimized_program.save(save_path)
print(f"\n[SUCCESS] Optimized Agent saved to {save_path}")