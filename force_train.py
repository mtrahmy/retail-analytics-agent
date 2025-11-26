import dspy
from agent.dspy_signatures import GenerateSQL
import os

# 1. Define the "Perfect" Examples (The Cheat Sheet)
demos = [
    dspy.Example(
        question="What was the total quantity sold in June 1997?",
        database_schema="Table 'Orders': OrderID, OrderDate... Table 'order_items': OrderID, Quantity...",
        rationale="I need to join Orders and order_items and filter by the date string '1997-06'.",
        sql_query="SELECT SUM(oi.Quantity) FROM order_items oi JOIN Orders o ON oi.OrderID = o.OrderID WHERE strftime('%Y-%m', o.OrderDate) = '1997-06'"
    ).with_inputs("question", "database_schema"),

    dspy.Example(
        question="Which category had the most sales in 1997?",
        database_schema="Table 'Categories': CategoryID, CategoryName... Table 'Products': ProductID, CategoryID...",
        rationale="I need to join Categories, Products, OrderItems, and Orders. Then group by CategoryName and sort descending.",
        sql_query="SELECT c.CategoryName, SUM(oi.Quantity) as Total FROM Categories c JOIN Products p ON c.CategoryID = p.CategoryID JOIN order_items oi ON p.ProductID = oi.ProductID JOIN Orders o ON oi.OrderID = o.OrderID WHERE strftime('%Y', o.OrderDate) = '1997' GROUP BY c.CategoryName ORDER BY Total DESC LIMIT 1"
    ).with_inputs("question", "database_schema"),

    dspy.Example(
        question="Calculate total revenue for Beverages. Revenue is UnitPrice * Quantity * (1-Discount).",
        database_schema="Table 'order_items': UnitPrice, Quantity, Discount... Table 'Products': ProductName, CategoryID...",
        rationale="I must use the specific revenue formula and handle NULL discounts using COALESCE or IFNULL.",
        sql_query="SELECT SUM(oi.UnitPrice * oi.Quantity * (1 - COALESCE(oi.Discount, 0))) FROM order_items oi JOIN Products p ON oi.ProductID = p.ProductID JOIN Categories c ON p.CategoryID = c.CategoryID WHERE c.CategoryName = 'Beverages'"
    ).with_inputs("question", "database_schema"),

    dspy.Example(
        question="Top 3 customers by country.",
        database_schema="Table 'Customers': CustomerID, CompanyName, Country...",
        rationale="This is a simple SELECT with ORDER BY and LIMIT.",
        sql_query="SELECT CompanyName, Country FROM Customers ORDER BY Country LIMIT 3"
    ).with_inputs("question", "database_schema")
]

# 2. Force-Save these into a DSPy Module
print("--- Creating Manual Optimization File ---")

# Initialize the module
sql_module = dspy.ChainOfThought(GenerateSQL)

# Manually attach the demos (This is what the optimizer usually does)
sql_module.demos = demos

# Save to the file your agent is looking for
save_path = "agent/optimized_sql.json"
sql_module.save(save_path)

print(f"[SUCCESS] Manually injected {len(demos)} examples into {save_path}")
print("Your agent is now forced to use these patterns.")