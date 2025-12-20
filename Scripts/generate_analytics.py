import pandas as pd
import os

# Ensure analytics directory exists
analytics_path = "../Data/analytics"
os.makedirs(analytics_path, exist_ok=True)

# Reload warehouse data
print("Loading warehouse data...")
customers = pd.read_csv("../Data/warehouse/DimCustomer.csv")
employees = pd.read_csv("../Data/warehouse/DimEmployee.csv")
orders = pd.read_csv("../Data/warehouse/Order_Fact.csv")
time_dim = pd.read_csv("../Data/warehouse/DimTime.csv")

# Strip column names
customers.columns = customers.columns.str.strip()
employees.columns = employees.columns.str.strip()
orders.columns = orders.columns.str.strip()
time_dim.columns = time_dim.columns.str.strip()

orders['ShippedDateKey'] = orders['ShippedDateKey'].astype(int)

# Regenerate all analytics files
print("Regenerating analytics files with both Access and SQL Server data...")

# Shipped summary
shipped_summary = pd.DataFrame({
    'ShippedStatus': ['Shipped', 'NotShipped'],
    'Count': [
        (orders['ShippedDateKey'] != 1011900).sum(),
        (orders['ShippedDateKey'] == 1011900).sum()
    ]
})
shipped_summary.to_csv("../Data/analytics/shipped_summary.csv", index=False)
print(f"✓ shipped_summary.csv: {len(shipped_summary)} rows")

# Shipped by employee
shipped_by_employee = orders[orders['ShippedDateKey'] != 1011900]\
    .groupby('EmployeeID').size().reset_index(name='ShippedCount')
shipped_by_employee = shipped_by_employee.merge(employees[['EmployeeID','FullName']], on='EmployeeID')
shipped_by_employee.to_csv("../Data/analytics/shipped_by_employee.csv", index=False)
print(f"✓ shipped_by_employee.csv: {len(shipped_by_employee)} rows")

# Shipped by customer
shipped_by_customer = orders[orders['ShippedDateKey'] != 1011900]\
    .groupby('CustomerID').size().reset_index(name='ShippedCount')
shipped_by_customer = shipped_by_customer.merge(customers[['CustomerID','Company']], on='CustomerID')
shipped_by_customer.to_csv("../Data/analytics/shipped_by_customer.csv", index=False)
print(f"✓ shipped_by_customer.csv: {len(shipped_by_customer)} rows")

# Shipped by country
shipped_by_country = orders[orders['ShippedDateKey'] != 1011900]\
    .merge(customers[['CustomerID','Country']], on='CustomerID')\
    .groupby('Country').size().reset_index(name='ShippedCount')
shipped_by_country.to_csv("../Data/analytics/shipped_by_country.csv", index=False)
print(f"✓ shipped_by_country.csv: {len(shipped_by_country)} rows")

# Shipped by company
shipped_by_company = orders[orders['ShippedDateKey'] != 1011900]\
    .merge(customers[['CustomerID','Company']], on='CustomerID')\
    .groupby('Company').size().reset_index(name='ShippedCount')
shipped_by_company.to_csv("../Data/analytics/shipped_by_company.csv", index=False)
print(f"✓ shipped_by_company.csv: {len(shipped_by_company)} rows")

# Not shipped by employee
not_shipped_by_employee = orders[orders['ShippedDateKey'] == 1011900]\
    .groupby('EmployeeID').size().reset_index(name='NotShippedCount')
not_shipped_by_employee = not_shipped_by_employee.merge(employees[['EmployeeID','FullName']], on='EmployeeID')
not_shipped_by_employee.to_csv("../Data/analytics/not_shipped_by_employee.csv", index=False)
print(f"✓ not_shipped_by_employee.csv: {len(not_shipped_by_employee)} rows")

# Not shipped by customer
not_shipped_by_customer = orders[orders['ShippedDateKey'] == 1011900]\
    .groupby('CustomerID').size().reset_index(name='NotShippedCount')
not_shipped_by_customer = not_shipped_by_customer.merge(customers[['CustomerID','Company']], on='CustomerID')
not_shipped_by_customer.to_csv("../Data/analytics/not_shipped_by_customer.csv", index=False)
print(f"✓ not_shipped_by_customer.csv: {len(not_shipped_by_customer)} rows")

# Not shipped by country
not_shipped_by_country = orders[orders['ShippedDateKey'] == 1011900]\
    .merge(customers[['CustomerID','Country']], on='CustomerID')\
    .groupby('Country').size().reset_index(name='NotShippedCount')
not_shipped_by_country.to_csv("../Data/analytics/not_shipped_by_country.csv", index=False)
print(f"✓ not_shipped_by_country.csv: {len(not_shipped_by_country)} rows")

# Not shipped by company
not_shipped_by_company = orders[orders['ShippedDateKey'] == 1011900]\
    .merge(customers[['CustomerID','Company']], on='CustomerID')\
    .groupby('Company').size().reset_index(name='NotShippedCount')
not_shipped_by_company.to_csv("../Data/analytics/not_shipped_by_company.csv", index=False)
print(f"✓ not_shipped_by_company.csv: {len(not_shipped_by_company)} rows")
print(f"\nSample not shipped companies:\n{not_shipped_by_company.head(10)}")

# Time-based analytics
shipped_orders = orders[orders['ShippedDateKey'] != 1011900]
shipped_orders = shipped_orders.merge(
    time_dim[['DateKey', 'Year', 'Month']], 
    left_on='ShippedDateKey', 
    right_on='DateKey', 
    how='left'
)

shipped_per_year = shipped_orders.groupby('Year').size().reset_index(name='ShippedCount')
shipped_per_year = shipped_per_year.sort_values(by='ShippedCount', ascending=False)
shipped_per_year.to_csv("../Data/analytics/most_shipped_per_year.csv", index=False)
print(f"✓ most_shipped_per_year.csv: {len(shipped_per_year)} rows")

shipped_per_month = shipped_orders.groupby('Month').size().reset_index(name='ShippedCount')
shipped_per_month = shipped_per_month.sort_values(by='ShippedCount', ascending=False)
shipped_per_month.to_csv("../Data/analytics/most_shipped_per_month.csv", index=False)
print(f"✓ most_shipped_per_month.csv: {len(shipped_per_month)} rows")

print("\n✅ All analytics files regenerated successfully!")

