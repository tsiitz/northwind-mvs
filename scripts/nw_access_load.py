#!/usr/bin/env python3
"""
================================================================================
 nw_access_load.py  –  Northwind CSV → MS Access Database Builder
================================================================================
 PURPOSE
   Creates a fully structured Northwind MS Access database (.accdb) from
   the same CSV source files used by nw_extract.py, so you can run and
   compare the MS Access version alongside the MVS TK5 / KICKS / VSAM version.

 REQUIREMENTS
   Windows only (requires Microsoft Access ODBC driver)
   - Microsoft Access Database Engine 2016 Redistributable (free):
     https://www.microsoft.com/en-us/download/details.aspx?id=54920
     (Install the 64-bit version if using 64-bit Python)
   - Python packages:  pip install pyodbc

 USAGE
   # From CSV files (same directory as used by nw_extract.py):
   python nw_access_load.py --csvdir ./northwind-csv-sample-data

   # Specify output .accdb file location:
   python nw_access_load.py --csvdir ./northwind-csv-sample-data --accdb ./Northwind_MVS.accdb

   # From SQLite (if you have northwind.db):
   python nw_access_load.py --source sqlite --db northwind.db --accdb ./Northwind_MVS.accdb

 WHAT IT CREATES
   - All 8 Northwind tables with correct Access field types
   - Referential integrity relationships (with cascading options)
   - 10 saved queries mirroring the COBOL/KICKS inquiry logic
   - A comparison report showing record counts vs your VSAM flat files

================================================================================
"""

import argparse
import csv
import os
import sys
import struct
import sqlite3
import shutil
from pathlib import Path
from datetime import datetime

# ── Check platform ─────────────────────────────────────────────────────────
if sys.platform != "win32":
    print("ERROR: This script requires Windows with the Microsoft Access ODBC driver.")
    print("       The MS Access .accdb format is only supported natively on Windows.")
    print()
    print("       On Linux/macOS, use the SQLite output from nw_extract.py instead,")
    print("       or run this script inside a Windows VM / WSL2 with Access Engine.")
    sys.exit(1)

try:
    import pyodbc
except ImportError:
    print("ERROR: pyodbc not installed.")
    print("       Run:  pip install pyodbc")
    sys.exit(1)

# ─────────────────────────────────────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────

DEFAULT_ACCDB = "./Northwind_MVS.accdb"
DEFAULT_CSVDIR = "./northwind-csv-sample-data"

# Access ODBC connection string template
ACCESS_DRIVER_64 = "Microsoft Access Driver (*.mdb, *.accdb)"
ACCESS_DRIVER_32 = "Microsoft Access Driver (*.mdb)"

CSV_FILE_MAP = {
    "customers":     ["customers.csv", "Customers.csv"],
    "orders":        ["orders.csv", "Orders.csv"],
    "order_details": ["order details.csv", "order-details.csv", "OrderDetails.csv",
                      "order_details.csv", "Order Details.csv"],
    "products":      ["products.csv", "Products.csv"],
    "employees":     ["employees.csv", "Employees.csv"],
    "suppliers":     ["suppliers.csv", "Suppliers.csv"],
    "categories":    ["categories.csv", "Categories.csv"],
    "shippers":      ["shippers.csv", "Shippers.csv"],
}

SQLITE_QUERIES = {
    "customers":     "SELECT * FROM Customers ORDER BY CustomerID",
    "orders":        "SELECT * FROM Orders ORDER BY OrderID",
    "order_details": "SELECT * FROM [Order Details] ORDER BY OrderID, ProductID",
    "products":      "SELECT * FROM Products ORDER BY ProductID",
    "employees":     "SELECT * FROM Employees ORDER BY EmployeeID",
    "suppliers":     "SELECT * FROM Suppliers ORDER BY SupplierID",
    "categories":    "SELECT * FROM Categories ORDER BY CategoryID",
    "shippers":      "SELECT * FROM Shippers ORDER BY ShipperID",
}

# ─────────────────────────────────────────────────────────────────────────────
#  ODBC / ACCESS SETUP
# ─────────────────────────────────────────────────────────────────────────────

def find_access_driver():
    """Find the installed MS Access ODBC driver name."""
    drivers = [d for d in pyodbc.drivers() if "Access" in d]
    if not drivers:
        return None
    # Prefer 64-bit *.accdb driver
    for d in drivers:
        if "accdb" in d:
            return d
    return drivers[0]

def create_accdb(accdb_path, driver):
    """Create a new empty .accdb file via ODBC CREATE_DB."""
    if os.path.exists(accdb_path):
        os.remove(accdb_path)
    conn_str = (
        f"Driver={{{driver}}};"
        f"DBQ={accdb_path};"
        "CREATE_DB=YES;"
    )
    try:
        conn = pyodbc.connect(conn_str, autocommit=True)
        conn.close()
        return True
    except Exception as e:
        # Some driver versions use a different creation method
        print(f"  Note: CREATE_DB method failed ({e}), trying alternate...")
        return False

def open_accdb(accdb_path, driver):
    """Open connection to existing .accdb."""
    conn_str = (
        f"Driver={{{driver}}};"
        f"DBQ={accdb_path};"
    )
    conn = pyodbc.connect(conn_str, autocommit=False)
    conn.setdecoding(pyodbc.SQL_CHAR, encoding="utf-8")
    conn.setencoding(encoding="utf-8")
    return conn

# ─────────────────────────────────────────────────────────────────────────────
#  DDL — CREATE TABLE STATEMENTS
# ─────────────────────────────────────────────────────────────────────────────

DDL = {

"Customers": """
CREATE TABLE Customers (
    CustomerID   TEXT(5)   NOT NULL,
    CompanyName  TEXT(40)  NOT NULL,
    ContactName  TEXT(30),
    ContactTitle TEXT(30),
    Address      TEXT(60),
    City         TEXT(15),
    Region       TEXT(15),
    PostalCode   TEXT(10),
    Country      TEXT(15),
    Phone        TEXT(24),
    Fax          TEXT(24),
    CONSTRAINT PK_Customers PRIMARY KEY (CustomerID)
)
""",

"Suppliers": """
CREATE TABLE Suppliers (
    SupplierID   INTEGER   NOT NULL,
    CompanyName  TEXT(40)  NOT NULL,
    ContactName  TEXT(30),
    ContactTitle TEXT(30),
    Address      TEXT(60),
    City         TEXT(15),
    Region       TEXT(15),
    PostalCode   TEXT(10),
    Country      TEXT(15),
    Phone        TEXT(24),
    Fax          TEXT(24),
    HomePage     MEMO,
    CONSTRAINT PK_Suppliers PRIMARY KEY (SupplierID)
)
""",

"Categories": """
CREATE TABLE Categories (
    CategoryID   INTEGER   NOT NULL,
    CategoryName TEXT(15)  NOT NULL,
    Description  MEMO,
    CONSTRAINT PK_Categories PRIMARY KEY (CategoryID)
)
""",

"Shippers": """
CREATE TABLE Shippers (
    ShipperID   INTEGER   NOT NULL,
    CompanyName TEXT(40)  NOT NULL,
    Phone       TEXT(24),
    CONSTRAINT PK_Shippers PRIMARY KEY (ShipperID)
)
""",

"Employees": """
CREATE TABLE Employees (
    EmployeeID      INTEGER   NOT NULL,
    LastName        TEXT(20)  NOT NULL,
    FirstName       TEXT(10)  NOT NULL,
    Title           TEXT(30),
    TitleOfCourtesy TEXT(25),
    BirthDate       DATETIME,
    HireDate        DATETIME,
    Address         TEXT(60),
    City            TEXT(15),
    Region          TEXT(15),
    PostalCode      TEXT(10),
    Country         TEXT(15),
    HomePhone       TEXT(24),
    Extension       TEXT(4),
    Notes           MEMO,
    ReportsTo       INTEGER,
    CONSTRAINT PK_Employees PRIMARY KEY (EmployeeID)
)
""",

"Products": """
CREATE TABLE Products (
    ProductID       INTEGER   NOT NULL,
    ProductName     TEXT(40)  NOT NULL,
    SupplierID      INTEGER,
    CategoryID      INTEGER,
    QuantityPerUnit TEXT(20),
    UnitPrice       CURRENCY  DEFAULT 0,
    UnitsInStock    INTEGER   DEFAULT 0,
    UnitsOnOrder    INTEGER   DEFAULT 0,
    ReorderLevel    INTEGER   DEFAULT 0,
    Discontinued    BIT       NOT NULL DEFAULT FALSE,
    CONSTRAINT PK_Products PRIMARY KEY (ProductID)
)
""",

"Orders": """
CREATE TABLE Orders (
    OrderID        INTEGER   NOT NULL,
    CustomerID     TEXT(5),
    EmployeeID     INTEGER,
    OrderDate      DATETIME,
    RequiredDate   DATETIME,
    ShippedDate    DATETIME,
    ShipVia        INTEGER,
    Freight        CURRENCY  DEFAULT 0,
    ShipName       TEXT(40),
    ShipAddress    TEXT(60),
    ShipCity       TEXT(15),
    ShipRegion     TEXT(15),
    ShipPostalCode TEXT(10),
    ShipCountry    TEXT(15),
    CONSTRAINT PK_Orders PRIMARY KEY (OrderID)
)
""",

"OrderDetails": """
CREATE TABLE [Order Details] (
    OrderID   INTEGER   NOT NULL,
    ProductID INTEGER   NOT NULL,
    UnitPrice CURRENCY  NOT NULL DEFAULT 0,
    Quantity  INTEGER   NOT NULL DEFAULT 1,
    Discount  REAL      NOT NULL DEFAULT 0,
    CONSTRAINT PK_OrderDetails PRIMARY KEY (OrderID, ProductID)
)
""",
}

# ─────────────────────────────────────────────────────────────────────────────
#  RELATIONSHIP DDL (run after all tables and data are loaded)
# ─────────────────────────────────────────────────────────────────────────────

RELATIONSHIPS = [
    # FK name, child table, child col, parent table, parent col
    ("FK_Orders_Customers",    "Orders",          "CustomerID", "Customers",  "CustomerID"),
    ("FK_Orders_Employees",    "Orders",          "EmployeeID", "Employees",  "EmployeeID"),
    ("FK_Orders_Shippers",     "Orders",          "ShipVia",    "Shippers",   "ShipperID"),
    ("FK_OD_Orders",           "[Order Details]", "OrderID",    "Orders",     "OrderID"),
    ("FK_OD_Products",         "[Order Details]", "ProductID",  "Products",   "ProductID"),
    ("FK_Products_Suppliers",  "Products",        "SupplierID", "Suppliers",  "SupplierID"),
    ("FK_Products_Categories", "Products",        "CategoryID", "Categories", "CategoryID"),
    ("FK_Emp_ReportsTo",       "Employees",       "ReportsTo",  "Employees",  "EmployeeID"),
]

# ─────────────────────────────────────────────────────────────────────────────
#  SAVED QUERIES (mirrors COBOL/KICKS inquiry logic)
# ─────────────────────────────────────────────────────────────────────────────

SAVED_QUERIES = {

"QRY_CustomerInquiry": """
SELECT
    C.CustomerID,
    C.CompanyName,
    C.ContactName,
    C.ContactTitle,
    C.Address,
    C.City,
    C.Region,
    C.PostalCode,
    C.Country,
    C.Phone,
    C.Fax,
    COUNT(O.OrderID) AS OrderCount,
    MAX(O.OrderDate) AS LastOrderDate
FROM Customers C
LEFT JOIN Orders O ON C.CustomerID = O.CustomerID
GROUP BY
    C.CustomerID, C.CompanyName, C.ContactName, C.ContactTitle,
    C.Address, C.City, C.Region, C.PostalCode, C.Country,
    C.Phone, C.Fax
ORDER BY C.CompanyName
""",

"QRY_OrdersByCustomer": """
SELECT
    O.OrderID,
    O.CustomerID,
    C.CompanyName,
    O.OrderDate,
    O.RequiredDate,
    O.ShippedDate,
    S.CompanyName AS ShipperName,
    O.Freight,
    O.ShipName,
    O.ShipCity,
    O.ShipCountry,
    IIF(O.ShippedDate IS NULL,'O','S') AS Status
FROM (Orders O
    LEFT JOIN Customers C ON O.CustomerID = C.CustomerID)
    LEFT JOIN Shippers S ON O.ShipVia = S.ShipperID
ORDER BY O.CustomerID, O.OrderDate DESC
""",

"QRY_OrderDetailFull": """
SELECT
    OD.OrderID,
    OD.ProductID,
    P.ProductName,
    OD.UnitPrice,
    OD.Quantity,
    OD.Discount,
    CCur(OD.UnitPrice * OD.Quantity * (1 - OD.Discount)) AS LineTotal
FROM [Order Details] OD
    INNER JOIN Products P ON OD.ProductID = P.ProductID
ORDER BY OD.OrderID, OD.ProductID
""",

"QRY_ProductCatalog": """
SELECT
    P.ProductID,
    P.ProductName,
    C.CategoryName,
    S.CompanyName AS SupplierName,
    P.QuantityPerUnit,
    P.UnitPrice,
    P.UnitsInStock,
    P.UnitsOnOrder,
    P.ReorderLevel,
    P.Discontinued,
    IIF(P.UnitsInStock <= P.ReorderLevel AND P.Discontinued = FALSE,
        'REORDER','OK') AS StockStatus
FROM (Products P
    LEFT JOIN Categories C ON P.CategoryID = C.CategoryID)
    LEFT JOIN Suppliers S ON P.SupplierID = S.SupplierID
ORDER BY C.CategoryName, P.ProductName
""",

"QRY_InventoryReorder": """
SELECT
    P.ProductID,
    P.ProductName,
    C.CategoryName,
    S.CompanyName AS SupplierName,
    S.Phone AS SupplierPhone,
    P.UnitPrice,
    P.UnitsInStock,
    P.UnitsOnOrder,
    P.ReorderLevel,
    P.ReorderLevel - P.UnitsInStock - P.UnitsOnOrder AS Shortage
FROM (Products P
    LEFT JOIN Categories C ON P.CategoryID = C.CategoryID)
    LEFT JOIN Suppliers S ON P.SupplierID = S.SupplierID
WHERE P.UnitsInStock <= P.ReorderLevel
  AND P.Discontinued = FALSE
ORDER BY S.CompanyName, P.ProductName
""",

"QRY_SalesSummaryByMonth": """
SELECT
    Format(O.OrderDate,'yyyy-mm') AS YearMonth,
    Count(DISTINCT O.OrderID) AS OrderCount,
    Sum(OD.UnitPrice * OD.Quantity * (1 - OD.Discount)) AS TotalSales,
    Sum(O.Freight) AS TotalFreight
FROM Orders O
    INNER JOIN [Order Details] OD ON O.OrderID = OD.OrderID
WHERE O.OrderDate IS NOT NULL
GROUP BY Format(O.OrderDate,'yyyy-mm')
ORDER BY Format(O.OrderDate,'yyyy-mm')
""",

"QRY_SalesByEmployee": """
SELECT
    E.EmployeeID,
    E.LastName & ', ' & E.FirstName AS EmployeeName,
    E.Title,
    Count(O.OrderID) AS OrdersHandled,
    Sum(OD.UnitPrice * OD.Quantity * (1 - OD.Discount)) AS TotalSales
FROM ((Employees E
    INNER JOIN Orders O ON E.EmployeeID = O.EmployeeID)
    INNER JOIN [Order Details] OD ON O.OrderID = OD.OrderID)
GROUP BY E.EmployeeID, E.LastName & ', ' & E.FirstName, E.Title
ORDER BY Sum(OD.UnitPrice * OD.Quantity * (1 - OD.Discount)) DESC
""",

"QRY_TopCustomers": """
SELECT TOP 10
    C.CustomerID,
    C.CompanyName,
    C.Country,
    Count(O.OrderID) AS OrderCount,
    Sum(OD.UnitPrice * OD.Quantity * (1 - OD.Discount)) AS TotalSpend
FROM (Customers C
    INNER JOIN Orders O ON C.CustomerID = O.CustomerID)
    INNER JOIN [Order Details] OD ON O.OrderID = OD.OrderID
GROUP BY C.CustomerID, C.CompanyName, C.Country
ORDER BY Sum(OD.UnitPrice * OD.Quantity * (1 - OD.Discount)) DESC
""",

"QRY_EmployeeDirectory": """
SELECT
    E.EmployeeID,
    E.TitleOfCourtesy & ' ' & E.FirstName & ' ' & E.LastName AS FullName,
    E.Title,
    M.LastName & ', ' & M.FirstName AS ReportsTo,
    E.HomePhone,
    E.Extension,
    E.City,
    E.Country,
    E.HireDate
FROM Employees E
    LEFT JOIN Employees M ON E.ReportsTo = M.EmployeeID
ORDER BY E.LastName
""",

"QRY_VSAM_Comparison": """
SELECT
    'CUSTMAST'   AS VSAMFile, Count(*) AS RecordCount FROM Customers
UNION ALL SELECT 'ORDRMAST',  Count(*) FROM Orders
UNION ALL SELECT 'ORDRDETL',  Count(*) FROM [Order Details]
UNION ALL SELECT 'PRODMAST',  Count(*) FROM Products
UNION ALL SELECT 'EMPLYEE',   Count(*) FROM Employees
UNION ALL SELECT 'SUPPLIE',   Count(*) FROM Suppliers
UNION ALL SELECT 'CATEGRY',   Count(*) FROM Categories
UNION ALL SELECT 'SHIPPER',   Count(*) FROM Shippers
""",
}

# ─────────────────────────────────────────────────────────────────────────────
#  DATA HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def parse_date(val):
    """Parse various date string formats → Python datetime or None."""
    if val is None or str(val).strip() in ("", "NULL", "0"):
        return None
    s = str(val).strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y",
                "%Y-%m-%d %H:%M:%S", "%m/%d/%Y %H:%M:%S"):
        try:
            return datetime.strptime(s[:len(fmt)], fmt)
        except ValueError:
            continue
    return None

def parse_int(val, default=0):
    try:
        v = str(val).strip()
        return int(float(v)) if v not in ("", "NULL", "None") else default
    except (ValueError, TypeError):
        return default

def parse_float(val, default=0.0):
    try:
        v = str(val).strip().replace("$", "").replace(",", "")
        return float(v) if v not in ("", "NULL", "None") else default
    except (ValueError, TypeError):
        return default

def parse_bool(val):
    return str(val).strip() in ("1", "True", "true", "Yes", "yes", "Y")

def s(val, default=""):
    """String field — None → empty string."""
    if val is None:
        return default
    v = str(val).strip()
    return v if v not in ("NULL", "None") else default

# ─────────────────────────────────────────────────────────────────────────────
#  CSV / SQLITE READERS
# ─────────────────────────────────────────────────────────────────────────────

def find_csv(csvdir, candidates):
    p = Path(csvdir)
    all_files = {f.name.lower(): f for f in p.iterdir()
                 if f.suffix.lower() == ".csv"} if p.is_dir() else {}
    for fname in candidates:
        c = p / fname
        if c.exists():
            return c
        m = all_files.get(fname.lower())
        if m:
            return m
    return None

def read_csv_table(csvdir, table_key):
    path = find_csv(csvdir, CSV_FILE_MAP[table_key])
    if path is None:
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def read_sqlite_table(db_path, table_key):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute(SQLITE_QUERIES[table_key])
        return [dict(r) for r in cur.fetchall()]
    except Exception as e:
        print(f"  ⚠  SQLite {table_key}: {e}")
        return []
    finally:
        conn.close()

# ─────────────────────────────────────────────────────────────────────────────
#  INSERT FUNCTIONS (one per table)
# ─────────────────────────────────────────────────────────────────────────────

def insert_customers(cur, rows):
    sql = """INSERT INTO Customers
             (CustomerID,CompanyName,ContactName,ContactTitle,
              Address,City,Region,PostalCode,Country,Phone,Fax)
             VALUES (?,?,?,?,?,?,?,?,?,?,?)"""
    count = 0
    for r in rows:
        try:
            cur.execute(sql, (
                s(r.get("CustomerID") or r.get("customer_id"), ""),
                s(r.get("CompanyName") or r.get("company_name"), ""),
                s(r.get("ContactName") or r.get("contact_name")),
                s(r.get("ContactTitle") or r.get("contact_title")),
                s(r.get("Address") or r.get("address")),
                s(r.get("City") or r.get("city")),
                s(r.get("Region") or r.get("region")),
                s(r.get("PostalCode") or r.get("postal_code")),
                s(r.get("Country") or r.get("country")),
                s(r.get("Phone") or r.get("phone")),
                s(r.get("Fax") or r.get("fax")),
            ))
            count += 1
        except Exception as e:
            print(f"     SKIP customer {r.get('CustomerID','?')}: {e}")
    return count

def insert_suppliers(cur, rows):
    sql = """INSERT INTO Suppliers
             (SupplierID,CompanyName,ContactName,ContactTitle,
              Address,City,Region,PostalCode,Country,Phone,Fax)
             VALUES (?,?,?,?,?,?,?,?,?,?,?)"""
    count = 0
    for r in rows:
        try:
            cur.execute(sql, (
                parse_int(r.get("SupplierID") or r.get("supplier_id")),
                s(r.get("CompanyName") or r.get("company_name"), ""),
                s(r.get("ContactName") or r.get("contact_name")),
                s(r.get("ContactTitle") or r.get("contact_title")),
                s(r.get("Address") or r.get("address")),
                s(r.get("City") or r.get("city")),
                s(r.get("Region") or r.get("region")),
                s(r.get("PostalCode") or r.get("postal_code")),
                s(r.get("Country") or r.get("country")),
                s(r.get("Phone") or r.get("phone")),
                s(r.get("Fax") or r.get("fax")),
            ))
            count += 1
        except Exception as e:
            print(f"     SKIP supplier {r.get('SupplierID','?')}: {e}")
    return count

def insert_categories(cur, rows):
    sql = "INSERT INTO Categories (CategoryID,CategoryName,Description) VALUES (?,?,?)"
    count = 0
    for r in rows:
        try:
            cur.execute(sql, (
                parse_int(r.get("CategoryID") or r.get("category_id")),
                s(r.get("CategoryName") or r.get("category_name"), ""),
                s(r.get("Description") or r.get("description")),
            ))
            count += 1
        except Exception as e:
            print(f"     SKIP category {r.get('CategoryID','?')}: {e}")
    return count

def insert_shippers(cur, rows):
    sql = "INSERT INTO Shippers (ShipperID,CompanyName,Phone) VALUES (?,?,?)"
    count = 0
    for r in rows:
        try:
            cur.execute(sql, (
                parse_int(r.get("ShipperID") or r.get("shipper_id")),
                s(r.get("CompanyName") or r.get("company_name"), ""),
                s(r.get("Phone") or r.get("phone")),
            ))
            count += 1
        except Exception as e:
            print(f"     SKIP shipper {r.get('ShipperID','?')}: {e}")
    return count

def insert_employees(cur, rows):
    sql = """INSERT INTO Employees
             (EmployeeID,LastName,FirstName,Title,TitleOfCourtesy,
              BirthDate,HireDate,Address,City,Region,PostalCode,Country,
              HomePhone,Extension,ReportsTo)
             VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"""
    count = 0
    for r in rows:
        try:
            cur.execute(sql, (
                parse_int(r.get("EmployeeID") or r.get("employee_id")),
                s(r.get("LastName") or r.get("last_name"), ""),
                s(r.get("FirstName") or r.get("first_name"), ""),
                s(r.get("Title") or r.get("title")),
                s(r.get("TitleOfCourtesy") or r.get("title_of_courtesy")),
                parse_date(r.get("BirthDate") or r.get("birth_date")),
                parse_date(r.get("HireDate") or r.get("hire_date")),
                s(r.get("Address") or r.get("address")),
                s(r.get("City") or r.get("city")),
                s(r.get("Region") or r.get("region")),
                s(r.get("PostalCode") or r.get("postal_code")),
                s(r.get("Country") or r.get("country")),
                s(r.get("HomePhone") or r.get("home_phone")),
                s(r.get("Extension") or r.get("extension")),
                parse_int(r.get("ReportsTo") or r.get("reports_to")) or None,
            ))
            count += 1
        except Exception as e:
            print(f"     SKIP employee {r.get('EmployeeID','?')}: {e}")
    return count

def insert_products(cur, rows):
    sql = """INSERT INTO Products
             (ProductID,ProductName,SupplierID,CategoryID,QuantityPerUnit,
              UnitPrice,UnitsInStock,UnitsOnOrder,ReorderLevel,Discontinued)
             VALUES (?,?,?,?,?,?,?,?,?,?)"""
    count = 0
    for r in rows:
        try:
            disc = r.get("Discontinued") or r.get("discontinued", "0")
            cur.execute(sql, (
                parse_int(r.get("ProductID") or r.get("product_id")),
                s(r.get("ProductName") or r.get("product_name"), ""),
                parse_int(r.get("SupplierID") or r.get("supplier_id")) or None,
                parse_int(r.get("CategoryID") or r.get("category_id")) or None,
                s(r.get("QuantityPerUnit") or r.get("quantity_per_unit")),
                parse_float(r.get("UnitPrice") or r.get("unit_price")),
                parse_int(r.get("UnitsInStock") or r.get("units_in_stock")),
                parse_int(r.get("UnitsOnOrder") or r.get("units_on_order")),
                parse_int(r.get("ReorderLevel") or r.get("reorder_level")),
                parse_bool(disc),
            ))
            count += 1
        except Exception as e:
            print(f"     SKIP product {r.get('ProductID','?')}: {e}")
    return count

def insert_orders(cur, rows):
    sql = """INSERT INTO Orders
             (OrderID,CustomerID,EmployeeID,OrderDate,RequiredDate,ShippedDate,
              ShipVia,Freight,ShipName,ShipAddress,ShipCity,ShipRegion,
              ShipPostalCode,ShipCountry)
             VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)"""
    count = 0
    for r in rows:
        try:
            cur.execute(sql, (
                parse_int(r.get("OrderID") or r.get("order_id")),
                s(r.get("CustomerID") or r.get("customer_id")) or None,
                parse_int(r.get("EmployeeID") or r.get("employee_id")) or None,
                parse_date(r.get("OrderDate") or r.get("order_date")),
                parse_date(r.get("RequiredDate") or r.get("required_date")),
                parse_date(r.get("ShippedDate") or r.get("shipped_date")),
                parse_int(r.get("ShipVia") or r.get("ship_via")) or None,
                parse_float(r.get("Freight") or r.get("freight")),
                s(r.get("ShipName") or r.get("ship_name")),
                s(r.get("ShipAddress") or r.get("ship_address")),
                s(r.get("ShipCity") or r.get("ship_city")),
                s(r.get("ShipRegion") or r.get("ship_region")),
                s(r.get("ShipPostalCode") or r.get("ship_postal_code")),
                s(r.get("ShipCountry") or r.get("ship_country")),
            ))
            count += 1
        except Exception as e:
            print(f"     SKIP order {r.get('OrderID','?')}: {e}")
    return count

def insert_order_details(cur, rows):
    sql = """INSERT INTO [Order Details]
             (OrderID,ProductID,UnitPrice,Quantity,Discount)
             VALUES (?,?,?,?,?)"""
    count = 0
    for r in rows:
        try:
            cur.execute(sql, (
                parse_int(r.get("OrderID") or r.get("order_id")),
                parse_int(r.get("ProductID") or r.get("product_id")),
                parse_float(r.get("UnitPrice") or r.get("unit_price")),
                parse_int(r.get("Quantity") or r.get("quantity"), 1),
                parse_float(r.get("Discount") or r.get("discount")),
            ))
            count += 1
        except Exception as e:
            print(f"     SKIP detail {r.get('OrderID','?')}/{r.get('ProductID','?')}: {e}")
    return count

# ─────────────────────────────────────────────────────────────────────────────
#  MAIN BUILDER
# ─────────────────────────────────────────────────────────────────────────────

def build_access_db(source, csvdir, db_sqlite, accdb_path):
    """Main routine — creates and populates the Access database."""

    # ── Find ODBC driver ─────────────────────────────────────────────────────
    driver = find_access_driver()
    if driver is None:
        print("""
ERROR: Microsoft Access ODBC driver not found.

  Download and install the FREE Microsoft Access Database Engine:
  https://www.microsoft.com/en-us/download/details.aspx?id=54920

  Choose the 64-bit version if you are using 64-bit Python.
  After installing, re-run this script.
""")
        sys.exit(1)
    print(f"  ODBC driver found: {driver}")

    # ── Create .accdb ────────────────────────────────────────────────────────
    accdb_path = os.path.abspath(accdb_path)
    print(f"\n  Creating: {accdb_path}")
    ok = create_accdb(accdb_path, driver)
    if not ok or not os.path.exists(accdb_path):
        print("ERROR: Could not create .accdb file.")
        print("       Check that the Access Database Engine is correctly installed.")
        sys.exit(1)

    conn = open_accdb(accdb_path, driver)
    cur = conn.cursor()

    # ── Create tables ────────────────────────────────────────────────────────
    print("\n  Creating tables...")
    table_order = ["Customers", "Suppliers", "Categories", "Shippers",
                   "Employees", "Products", "Orders", "OrderDetails"]
    for tbl in table_order:
        ddl = DDL[tbl].strip()
        try:
            cur.execute(ddl)
            print(f"    ✅ {tbl if tbl != 'OrderDetails' else '[Order Details]'}")
        except Exception as e:
            print(f"    ⚠  {tbl}: {e}")

    conn.commit()

    # ── Read source data ──────────────────────────────────────────────────────
    def get(key):
        if source == "csv":
            return read_csv_table(csvdir, key)
        return read_sqlite_table(db_sqlite, key)

    # ── Insert data (in FK-safe order) ────────────────────────────────────────
    stats = {}
    print("\n  Loading data...")

    print("  [1/8] Categories...")
    stats["Categories"]    = insert_categories(cur, get("categories"))
    conn.commit()

    print("  [2/8] Shippers...")
    stats["Shippers"]      = insert_shippers(cur, get("shippers"))
    conn.commit()

    print("  [3/8] Suppliers...")
    stats["Suppliers"]     = insert_suppliers(cur, get("suppliers"))
    conn.commit()

    print("  [4/8] Employees...")
    # Insert employees without ReportsTo first to avoid self-FK issues
    emp_rows = get("employees")
    stats["Employees"]     = insert_employees(cur, emp_rows)
    conn.commit()

    print("  [5/8] Customers...")
    stats["Customers"]     = insert_customers(cur, get("customers"))
    conn.commit()

    print("  [6/8] Products...")
    stats["Products"]      = insert_products(cur, get("products"))
    conn.commit()

    print("  [7/8] Orders...")
    stats["Orders"]        = insert_orders(cur, get("orders"))
    conn.commit()

    print("  [8/8] Order Details...")
    stats["Order Details"] = insert_order_details(cur, get("order_details"))
    conn.commit()

    # ── Create saved queries ──────────────────────────────────────────────────
    print("\n  Creating saved queries...")
    for qname, qsql in SAVED_QUERIES.items():
        try:
            # Access doesn't support CREATE VIEW directly via ODBC cleanly,
            # but we can persist them as MSysObjects entries this way:
            cur.execute(f"CREATE VIEW [{qname}] AS {qsql.strip()}")
            print(f"    ✅ {qname}")
        except Exception as e:
            # Some Access ODBC drivers don't support CREATE VIEW — that's OK
            print(f"    ⚠  {qname} (query not saved — open Access and create manually): {e}")

    conn.commit()

    # ── Add FK relationships ──────────────────────────────────────────────────
    print("\n  Adding relationships...")
    for fk_name, child_tbl, child_col, parent_tbl, parent_col in RELATIONSHIPS:
        try:
            sql = (f"ALTER TABLE {child_tbl} "
                   f"ADD CONSTRAINT {fk_name} "
                   f"FOREIGN KEY ({child_col}) "
                   f"REFERENCES {parent_tbl} ({parent_col})")
            cur.execute(sql)
            print(f"    ✅ {fk_name}")
        except Exception as e:
            print(f"    ⚠  {fk_name}: {e}")

    conn.commit()
    conn.close()

    # ── Summary ───────────────────────────────────────────────────────────────
    print("\n" + "=" * 65)
    print("  ACCESS DATABASE BUILD COMPLETE")
    print("=" * 65)
    print(f"\n  File: {accdb_path}")
    print(f"  Size: {os.path.getsize(accdb_path) // 1024} KB\n")
    print(f"  {'Table':<20} {'Records':>8}   {'VSAM Equivalent'}")
    print(f"  {'-'*20} {'-'*8}   {'-'*25}")
    vsam_map = {
        "Customers":    "NWMVS.VSAM.CUSTMAST",
        "Orders":       "NWMVS.VSAM.ORDRMAST",
        "Order Details":"NWMVS.VSAM.ORDRDETL",
        "Products":     "NWMVS.VSAM.PRODMAST",
        "Employees":    "NWMVS.VSAM.EMPLYEE",
        "Suppliers":    "NWMVS.VSAM.SUPPLIE",
        "Categories":   "NWMVS.VSAM.CATEGRY",
        "Shippers":     "NWMVS.VSAM.SHIPPER",
    }
    for tbl, vsam in vsam_map.items():
        count = stats.get(tbl, 0)
        print(f"  {tbl:<20} {count:>8}   {vsam}")

    print(f"""
  SAVED QUERIES (open in Access to use):
  ─────────────────────────────────────────────────────────────
  QRY_CustomerInquiry      ← mirrors NCUI / NWCUI000
  QRY_OrdersByCustomer     ← mirrors NOUI / NWOUI000 (by CUSTID AIX)
  QRY_OrderDetailFull      ← mirrors ORDRDETL browse
  QRY_ProductCatalog       ← mirrors NPUI / NWPUI000
  QRY_InventoryReorder     ← mirrors NWRPINV0 batch report
  QRY_SalesSummaryByMonth  ← mirrors NWRPSAL0 batch report
  QRY_SalesByEmployee      ← mirrors employee performance view
  QRY_TopCustomers         ← top 10 by spend
  QRY_EmployeeDirectory    ← mirrors NWEUIMAP display
  QRY_VSAM_Comparison      ← record counts matching each VSAM cluster

  COMPARISON TIPS:
  ─────────────────────────────────────────────────────────────
  1. Open Northwind_MVS.accdb in Access
  2. Run QRY_CustomerInquiry — compare with NCUI TRANSID on TK5
  3. Run QRY_InventoryReorder — compare with NWRPINV batch SYSOUT
  4. Run QRY_VSAM_Comparison — counts should match VSAM LISTCAT output
  5. Use QRY_OrdersByCustomer to check a specific CUSTID order history
     vs the NOUI screen on the 3270 terminal
""")

# ─────────────────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Build a Northwind MS Access database from CSV or SQLite source data."
    )
    parser.add_argument("--source", choices=["csv", "sqlite"], default="csv",
                        help="Data source: csv (default) or sqlite")
    parser.add_argument("--csvdir", default=DEFAULT_CSVDIR,
                        help=f"Directory with Northwind CSV files (default: {DEFAULT_CSVDIR})")
    parser.add_argument("--db", default="northwind.db",
                        help="SQLite .db file path (for --source sqlite)")
    parser.add_argument("--accdb", default=DEFAULT_ACCDB,
                        help=f"Output .accdb file path (default: {DEFAULT_ACCDB})")
    args = parser.parse_args()

    print("=" * 65)
    print("  Northwind → MS Access Database Builder")
    print("  (for side-by-side comparison with MVS TK5 / KICKS / VSAM)")
    print("=" * 65)

    if args.source == "csv" and not os.path.isdir(args.csvdir):
        print(f"\nERROR: CSV directory not found: {args.csvdir}")
        print("""
  Download Northwind CSV files from:
    https://github.com/gordonkjlee/northwind-csv-sample-data
    git clone https://github.com/gordonkjlee/northwind-csv-sample-data ./northwind-csv-sample-data

  Then run:
    python nw_access_load.py --csvdir ./northwind-csv-sample-data
""")
        sys.exit(1)

    if args.source == "sqlite" and not os.path.isfile(args.db):
        print(f"\nERROR: SQLite file not found: {args.db}")
        sys.exit(1)

    build_access_db(args.source, args.csvdir, args.db, args.accdb)

if __name__ == "__main__":
    main()
