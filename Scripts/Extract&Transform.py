import pyodbc  # For Access database connection
import pandas as pd # hadi terfed Data li 3endec f db wla access w treje3ha Data frame like a table of Data tha can be joined with python....
import os # hadi bach dire operations kima create new file / new folder.....
import warnings
from sqlalchemy import create_engine
from sqlalchemy.engine import URL


# Create SQLAlchemy engine for SQL Server
connection_string = (
    'DRIVER={SQL Server};'
    'SERVER=.;'
    'DATABASE=Northwind;'
    'Trusted_Connection=yes;'
)
connection_url = URL.create(
    "mssql+pyodbc",
    query={"odbc_connect": connection_string}
)
sql_engine = create_engine(connection_url)

#m3a lewel nrej3o les tables te3na data frames bach ne9edro ndirolhom transformation
df_customers = pd.read_sql("SELECT * FROM Customers", sql_engine)
df_employees = pd.read_sql("SELECT * FROM Employees", sql_engine)
df_shippers = pd.read_sql("SELECT * FROM Shippers", sql_engine)
df_suppliers = pd.read_sql("SELECT * FROM Suppliers", sql_engine)
df_order_details = pd.read_sql("SELECT * FROM [Order Details]", sql_engine)  # brackets because of space
df_orders = pd.read_sql("SELECT * FROM Orders", sql_engine)
df_products = pd.read_sql("SELECT * FROM Products", sql_engine)
#df_categories = pd.read_sql("SELECT * FROM Categories", conn)
#df_customer_customer_demo = pd.read_sql("SELECT * FROM CustomerCustomerDemo", conn)
#df_customer_demographics = pd.read_sql("SELECT * FROM CustomerDemographics", conn)
#df_employee_territories = pd.read_sql("SELECT * FROM EmployeeTerritories", conn)
#df_region = pd.read_sql("SELECT * FROM Region", conn)
#df_territories = pd.read_sql("SELECT * FROM Territories", conn)



#os.makedirs("../Data/access", exist_ok= True)

# Access database uses pyodbc directly (SQLAlchemy doesn't support Access)
access_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../Files/Northwind 2012.accdb"))
access_conn = pyodbc.connect(
    r'DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};'
    rf'DBQ={access_file};'
)

customers = pd.read_sql_query("SELECT * FROM [Customers]", access_conn)
order_details = pd.read_sql_query("SELECT * FROM [Order Details]", access_conn)
orders = pd.read_sql_query("SELECT * FROM [Orders]", access_conn)
products = pd.read_sql_query("SELECT * FROM [Products]", access_conn)
purchase_orders = pd.read_sql_query("SELECT * FROM [Purchase Orders]", access_conn)
shippers = pd.read_sql_query("SELECT * FROM [Shippers]", access_conn)
suppliers = pd.read_sql_query("SELECT * FROM [Suppliers]", access_conn)
employees =  pd.read_sql_query("SELECT * FROM [Employees]", access_conn)


#employee_privileges = pd.read_sql_query("SELECT * FROM [Employee Privileges]", conn)
#inventory_transaction_types = pd.read_sql_query("SELECT * FROM [Inventory Transaction Types]", conn)
#inventory_transactions = pd.read_sql_query("SELECT * FROM [Inventory Transactions]", conn)
#invoices = pd.read_sql_query("SELECT * FROM [Invoices]", conn)
#order_details_status = pd.read_sql_query("SELECT * FROM [Order Details Status]", conn)
#orders_status = pd.read_sql_query("SELECT * FROM [Orders Status]", conn)
#orders_tax_status = pd.read_sql_query("SELECT * FROM [Orders Tax Status]", conn)
#privileges = pd.read_sql_query("SELECT * FROM [Privileges]", conn)
#purchase_order_details = pd.read_sql_query("SELECT * FROM [Purchase Order Details]", conn)
#purchase_order_status = pd.read_sql_query("SELECT * FROM [Purchase Order Status]", conn)
#sales_reports = pd.read_sql_query("SELECT * FROM [Sales Reports]", conn)
#strings = pd.read_sql_query("SELECT * FROM [Strings]", conn)

#------------------------------------------------------------------------------------------------------------------------------------



# ACCESS
# Costumers------------------------------------------------------------------------------

for i in [customers, order_details, orders, products, purchase_orders, shippers, suppliers, employees]:
        i.drop_duplicates(inplace=True)

#['Order Date'] = i['Order Date'].str.strip()

customers['ContactName'] = (
    customers['First Name'].fillna('') + ' ' + customers['Last Name'].fillna('')
)
customers['ContactName'] = customers['ContactName'].str.strip().str.replace(r'\s+', ' ', regex=True)
customers.drop(columns=['First Name', 'Last Name'], inplace=True)

customers.rename(columns={'Country/Region':'Country'},inplace=True)
customers.rename(columns={'ID':'CustomerID'},inplace=True)
customers['CustomerID'] = 'A_' + customers['CustomerID'].astype(str)

customers.drop(columns=['E-mail Address','Job Title','Business Phone','Home Phone','Mobile Phone',
                        'Fax Number','Address','City','State/Province','ZIP/Postal Code','Web Page',
                        'Notes','Attachments'],inplace=True)

# ensure output folder for cleaned Access CSVs
os.makedirs("../../Data/access/cleaned", exist_ok=True)
customers.to_csv("../../Data/access/customer.csv", index=False, encoding='utf-8')

#Orders---------------------------------------------------------------------------------------
orders['Shipper ID'] = orders['Shipper ID'].fillna(0).astype(int)
orders['Shipper ID'] = orders['Shipper ID'].astype(int)

orders['Order Date'] = pd.to_datetime(orders['Order Date']).dt.strftime('%Y-%m-%d')
orders['Shipped Date'] = pd.to_datetime(orders['Shipped Date']).dt.strftime('%Y-%m-%d')

cols_to_drop = [
    'Ship Name', 'Ship Address', 'Ship City', 'Ship State/Province',
    'Ship ZIP/Postal Code', 'Ship Country/Region',
    'Taxes', 'Payment Type', 'Paid Date',
    'Notes', 'Tax Rate', 'Tax Status', 'Status ID'
]
orders.drop(columns=[c for c in cols_to_drop if c in orders.columns], inplace=True)




orders.columns = orders.columns.str.replace(' ','',regex = False)
orders['OrderID'] = 'A_' + orders['OrderID'].astype(str)
orders['CustomerID'] = 'A_' + orders['CustomerID'].astype(str)
orders['EmployeeID'] = 'A_' + orders['EmployeeID'].astype(str)

orders.to_csv('../../Data/access/order.csv', index=False)

# Employees (Access) — create FullName and drop unwanted contact columns
employees.rename(columns={'ID':'EmployeeID'},inplace=True)
employees['EmployeeID'] = 'A_' + employees['EmployeeID'].astype(str)

if 'First Name' in employees.columns or 'Last Name' in employees.columns:
    employees['FullName'] = (
        employees.get('First Name', '').fillna('') + ' ' + employees.get('Last Name', '').fillna('')
    ).str.strip()
    # drop the original name columns if they exist
    employees.drop(columns=[c for c in ['First Name', 'Last Name'] if c in employees.columns], inplace=True)

cols_to_remove = [
    'E-mail Address','Job Title','Business Phone','Home Phone','Mobile Phone',
    'Fax Number','Address','City','State/Province','ZIP/Postal Code',
    'Country/Region','Web Page','Notes','Attachments','Company'
]
employees.drop(columns=[c for c in cols_to_remove if c in employees.columns], inplace=True)

# persist cleaned access employees to cleaned output folder
employees.to_csv("../../Data/access/employees.csv", index=False, encoding='utf-8')


# SQL
for i in [df_customers,df_employees,df_shippers,df_suppliers,df_order_details,df_orders ,df_products]:
    i.drop_duplicates(inplace=True)

# Ensure output directories exist
os.makedirs("../../Data/sql_server", exist_ok=True)
os.makedirs("../../Data/access/cleaned", exist_ok=True)
os.makedirs("../../Data/access", exist_ok=True)



# Customer ----------------------------------
df_customers.rename(columns={'CompanyName':'Company'},inplace=True)
cols_to_drop = [
    'ContactTitle','Address','City','Region','PostalCode','Phone','Fax'
]
df_customers.drop(columns=[c for c in cols_to_drop if c in df_customers.columns], inplace=True)

df_customers['CustomerIntID'] = df_customers['CustomerID'].astype('category').cat.codes
customer_id_map = dict(zip(df_customers['CustomerID'], df_customers['CustomerIntID']))
df_customers.drop(columns=['CustomerID'] , inplace=True)
df_customers.rename(columns={'CustomerIntID':'CustomerID'},inplace=True)
df_customers['CustomerID'] = 'S_' + df_customers['CustomerID'].astype(str)

df_customers.to_csv('../../Data/sql_server/sqlcustomers.csv',index=False)
print("Saved SQL Server sqlcustomers.csv")
#Employee-----------------------------------------------

if 'FirstName' in df_employees.columns or 'LastName' in df_employees.columns:
    df_employees['FullName'] = (
        df_employees.get('FirstName', '').fillna('') + ' ' + df_employees.get('LastName', '').fillna('')
    ).str.strip()
    # drop the original name columns if they exist
    df_employees.drop(columns=[c for c in ['FirstName', 'LastName'] if c in df_employees.columns], inplace=True)

cols_to_drop = [
    'Title','TitleOfCourtesy','BirthDate','HireDate','Address','City','Region','PostalCode','Country','HomePhone','Extension','Photo','Notes','PhotoPath','ReportsTo'
]
df_employees.drop(columns=[c for c in cols_to_drop if c in df_employees.columns], inplace=True)
df_employees['EmployeeID'] = 'S_' + df_employees['EmployeeID'].astype(str)


df_employees.to_csv('../../Data/sql_server/sqlemployees.csv',index=False)

#Orders
df_orders.rename(columns={'Freight':'ShippingFee'},inplace=True)
df_orders.rename(columns={'ShipVia':'ShipperID'},inplace=True)
df_orders['ShipperID'] = orders['ShipperID'].fillna(0).astype(int)
df_orders['ShippedDate'] = pd.to_datetime(df_orders['ShippedDate'], errors='coerce')
df_orders['CustomerIntID'] = df_orders['CustomerID'].map(customer_id_map)
df_orders = df_orders.drop(columns=['CustomerID'])

df_orders.rename(columns={'CustomerIntID':'CustomerID'},inplace=True)
# Prefix CustomerID with 'S_' to match the customer dimension
df_orders['CustomerID'] = 'S_' + df_orders['CustomerID'].astype(str)
# Prefix EmployeeID with 'S_' as well
df_orders['EmployeeID'] = 'S_' + df_orders['EmployeeID'].astype(str)


cols_to_drop = [
    'RequiredDate','ShipName','ShipAddress','ShipCity','ShipRegion','ShipPostalCode','ShipCountry'
]
df_orders.drop(columns=[c for c in cols_to_drop if c in df_orders.columns], inplace=True)
df_orders.to_csv('../../Data/sql_server/sqlorders.csv',index=False)












#os.makedirs("../Data/sql_server", exist_ok=True)

# Dispose engine and close connection
sql_engine.dispose()
access_conn.close()
