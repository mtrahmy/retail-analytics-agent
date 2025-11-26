import dspy
from agent.dspy_signatures import GenerateSQL

# "Gold Standard" examples that teach SQLite Date & Join logic
train_examples = [
    # 1. Teaching Date Filtering (Fixes 'strftDir' hallucinations)
    dspy.Example(
        question="What was the total quantity sold in June 1997?",
        database_schema="Table 'Orders': OrderID, OrderDate... Table 'order_items': OrderID, Quantity...",
        sql_query="SELECT SUM(oi.Quantity) FROM order_items oi JOIN Orders o ON oi.OrderID = o.OrderID WHERE strftime('%Y-%m', o.OrderDate) = '1997-06'"
    ).with_inputs("question", "database_schema"),

    # 2. Teaching Category Joins (Fixes 'Summer Beverages' logic)
    dspy.Example(
        question="Which category had the most sales in 1997?",
        database_schema="Table 'Categories': CategoryID, CategoryName... Table 'Products': ProductID, CategoryID...",
        sql_query="SELECT c.CategoryName, SUM(oi.Quantity) as Total FROM Categories c JOIN Products p ON c.CategoryID = p.CategoryID JOIN order_items oi ON p.ProductID = oi.ProductID JOIN Orders o ON oi.OrderID = o.OrderID WHERE strftime('%Y', o.OrderDate) = '1997' GROUP BY c.CategoryName ORDER BY Total DESC LIMIT 1"
    ).with_inputs("question", "database_schema"),

    # 3. Teaching Revenue Calculation (Fixes 'InstanceTypeError' hallucinations)
    dspy.Example(
        question="Calculate total revenue for Beverages. Revenue is UnitPrice * Quantity * (1-Discount).",
        database_schema="Table 'order_items': UnitPrice, Quantity, Discount... Table 'Products': ProductName, CategoryID...",
        sql_query="SELECT SUM(oi.UnitPrice * oi.Quantity * (1 - COALESCE(oi.Discount, 0))) FROM order_items oi JOIN Products p ON oi.ProductID = p.ProductID JOIN Categories c ON p.CategoryID = c.CategoryID WHERE c.CategoryName = 'Beverages'"
    ).with_inputs("question", "database_schema"),

    # 4. Simple Lookup (Keep for balance)
    dspy.Example(
        question="List top 3 customers by country.",
        database_schema="Table 'Customers': CustomerID, CompanyName, Country...",
        sql_query="SELECT CompanyName, Country FROM Customers ORDER BY Country LIMIT 3"
    ).with_inputs("question", "database_schema")
]