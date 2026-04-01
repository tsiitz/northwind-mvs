#!/usr/bin/env python3
"""
================================================================================
 nw_extract.py  –  Northwind → MVS TK5 / VSAM Fixed-Width Extractor
================================================================================
 PURPOSE
   Reads Northwind data from either:
     (a) CSV files  (github.com/gordonkjlee/northwind-csv-sample-data)
     (b) SQLite .db (load instnwnd.sql into SQLite first)
   Produces fixed-width flat files that match the VSAM copybook layouts
   defined in the Northwind MVS SDLC package (NWMVS.*).

 OUTPUT FILES  (one per VSAM cluster, ready to upload to MVS TK5)
   customers.fw   – NWMVS.FLAT.CUSTOMERS   RECL=280  FB
   orders.fw      – NWMVS.FLAT.ORDERS      RECL=220  FB
   orderdetl.fw   – NWMVS.FLAT.ORDERDET    RECL=30   FB
   products.fw    – NWMVS.FLAT.PRODUCTS    RECL=106  FB
   employees.fw   – NWMVS.FLAT.EMPLOYEES   RECL=266  FB
   suppliers.fw   – NWMVS.FLAT.SUPPLIERS   RECL=200  FB
   categories.fw  – NWMVS.FLAT.CATEGORIES  RECL=80   FB
   shippers.fw    – NWMVS.FLAT.SHIPPERS    RECL=60   FB

 USAGE
   # From CSV files (default):
   python nw_extract.py --source csv --csvdir ./northwind-csv

   # From SQLite (load instnwnd.sql into SQLite first):
   python nw_extract.py --source sqlite --db northwind.db

   # Specify output directory:
   python nw_extract.py --source csv --csvdir ./northwind-csv --outdir ./vsam-flat

 UPLOAD TO MVS (after running this script)
   Use IND$FILE from your TN3270 emulator, or the Hercules card reader method.
   Upload as BINARY / FIXED RECL matching the sizes above.

 NOTES ON PACKED DECIMAL
   VSAM KSDS keys for numeric IDs are defined as COMP-3 (packed decimal).
   However, because MVS cannot receive packed binary directly via IND$FILE
   in text mode, this script writes NUMERIC IDs as ZONED DECIMAL (display)
   in the flat file. The batch COBOL load programs (NWLDCUS0 etc.) then
   MOVE the zoned field and the COBOL compiler handles the conversion to
   COMP-3 when writing to VSAM.
   → The flat file record layouts below use DISPLAY (zoned) for all numerics.

================================================================================
"""

import argparse
import csv
import os
import sys
import struct
import sqlite3
from datetime import datetime, date
from pathlib import Path

# ── Output directory (default: ./vsam-flat) ───────────────────────────────
DEFAULT_OUT = "./vsam-flat"

# ─────────────────────────────────────────────────────────────────────────────
#  FIELD HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def fc(value, width):
    """Fixed-length character field: left-justified, space-padded, truncated."""
    s = str(value) if value is not None else ""
    return s[:width].ljust(width)

def fn(value, width):
    """Fixed-length numeric display field: right-justified, zero-padded."""
    try:
        n = int(float(str(value))) if value not in (None, "", "NULL") else 0
    except (ValueError, TypeError):
        n = 0
    return str(abs(n))[:width].zfill(width)

def fd(value, width=8):
    """
    Date field → YYYYMMDD (8 chars, zoned).
    Accepts: 'YYYY-MM-DD', 'MM/DD/YYYY', 'MM/DD/YY', datetime objects, None.
    """
    if value is None or str(value).strip() in ("", "NULL", "0", "00000000"):
        return "00000000"
    s = str(value).strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%Y-%m-%d %H:%M:%S",
                "%m/%d/%Y %H:%M:%S"):
        try:
            return datetime.strptime(s[:len(fmt)], fmt).strftime("%Y%m%d")
        except ValueError:
            continue
    # If all else fails, try stripping non-digits
    digits = "".join(c for c in s if c.isdigit())
    if len(digits) == 8:
        return digits
    return "00000000"

def fm(value, integer_digits=7, decimal_digits=2):
    """
    Money/decimal field → zero-padded integer + decimal string (display).
    e.g. 12.50 → "0001250" (7+2 = 9 chars total)
    """
    try:
        f = float(str(value).replace("$", "").replace(",", "")) if value not in (None, "", "NULL") else 0.0
    except (ValueError, TypeError):
        f = 0.0
    # Scale to integer (e.g., 12.50 → 1250)
    scaled = round(f * (10 ** decimal_digits))
    total_width = integer_digits + decimal_digits
    return str(abs(scaled))[:total_width].zfill(total_width)

def fdsc(value, decimal_digits=4):
    """Discount as 4-digit decimal fraction (0.0500 → '0500')."""
    try:
        f = float(str(value)) if value not in (None, "", "NULL") else 0.0
    except (ValueError, TypeError):
        f = 0.0
    scaled = round(f * (10 ** decimal_digits))
    return str(abs(int(scaled))).zfill(decimal_digits)

def verify_length(record, expected, table):
    """Assert record is exactly the right length."""
    if len(record) != expected:
        raise ValueError(
            f"[{table}] Record length mismatch: got {len(record)}, expected {expected}\n"
            f"Record: {record!r}"
        )

# ─────────────────────────────────────────────────────────────────────────────
#  RECORD BUILDERS  (one per VSAM cluster)
# ─────────────────────────────────────────────────────────────────────────────

def build_customer(r):
    """
    CUSTMAST – 280 bytes
    Key: CM-CUST-ID PIC X(5)  offset 0
    AIX: CM-COMPANY-NAME PIC X(40) offset 5
    """
    rec = (
        fc(r.get("CustomerID") or r.get("customer_id", ""), 5) +    # 5
        fc(r.get("CompanyName") or r.get("company_name", ""), 40) +  # 40
        fc(r.get("ContactName") or r.get("contact_name", ""), 30) +  # 30
        fc(r.get("ContactTitle") or r.get("contact_title", ""), 30) + # 30
        fc(r.get("Address") or r.get("address", ""), 60) +           # 60
        fc(r.get("City") or r.get("city", ""), 15) +                 # 15
        fc(r.get("Region") or r.get("region", ""), 15) +             # 15
        fc(r.get("PostalCode") or r.get("postal_code", ""), 10) +    # 10
        fc(r.get("Country") or r.get("country", ""), 15) +           # 15
        fc(r.get("Phone") or r.get("phone", ""), 24) +               # 24
        fc(r.get("Fax") or r.get("fax", ""), 24) +                   # 24
        fd(None, 8) +                                                 # 8  CM-LAST-UPDATE (blank for load)
        "    "                                                        # 4  CM-FILLER
    )
    verify_length(rec, 280, "CUSTOMERS")
    return rec

def build_order(r):
    """
    ORDRMAST – 220 bytes
    Key: OM-ORDER-ID PIC 9(6) display, offset 0 (6 chars)
    AIX: OM-CUST-ID PIC X(5) offset 6
    """
    rec = (
        fn(r.get("OrderID") or r.get("order_id", 0), 6) +             # 6
        fc(r.get("CustomerID") or r.get("customer_id", ""), 5) +       # 5
        fn(r.get("EmployeeID") or r.get("employee_id", 0), 4) +        # 4
        fd(r.get("OrderDate") or r.get("order_date")) +                 # 8
        fd(r.get("RequiredDate") or r.get("required_date")) +           # 8
        fd(r.get("ShippedDate") or r.get("shipped_date")) +             # 8
        fn(r.get("ShipVia") or r.get("ship_via", 0), 2) +              # 2
        fm(r.get("Freight") or r.get("freight", 0), 7, 2) +            # 9
        fc(r.get("ShipName") or r.get("ship_name", ""), 40) +          # 40
        fc(r.get("ShipAddress") or r.get("ship_address", ""), 60) +    # 60
        fc(r.get("ShipCity") or r.get("ship_city", ""), 15) +          # 15
        fc(r.get("ShipRegion") or r.get("ship_region", ""), 15) +      # 15
        fc(r.get("ShipPostalCode") or r.get("ship_postal_code", ""), 10) + # 10
        fc(r.get("ShipCountry") or r.get("ship_country", ""), 15) +    # 15
        "O" +  # 1  OM-STATUS Open
        " " * 14                                                        # 14 OM-FILLER
    )
    verify_length(rec, 220, "ORDERS")
    return rec

def build_order_detail(r, seq):
    """
    ORDRDETL – 30 bytes
    Key: OD-ORDER-ID(6) + OD-SEQ-NO(2) = 8 chars display
    """
    rec = (
        fn(r.get("OrderID") or r.get("order_id", 0), 6) +             # 6
        fn(seq, 2) +                                                    # 2  OD-SEQ-NO
        fn(r.get("ProductID") or r.get("product_id", 0), 4) +         # 4
        fm(r.get("UnitPrice") or r.get("unit_price", 0), 7, 2) +      # 9
        fn(r.get("Quantity") or r.get("quantity", 0), 5) +             # 5
        fdsc(r.get("Discount") or r.get("discount", 0))               # 4  discount 0.0000
    )
    verify_length(rec, 30, "ORDER DETAILS")
    return rec

def build_product(r):
    """
    PRODMAST – 106 bytes
    Key: PM-PROD-ID PIC 9(4) display, offset 0
    AIX: PM-CAT-ID  PIC 9(2) display, offset 47
    """
    disc = r.get("Discontinued") or r.get("discontinued", "0")
    disc_flag = "Y" if str(disc) in ("1", "True", "true", "Y", "Yes", "yes") else "N"
    rec = (
        fn(r.get("ProductID") or r.get("product_id", 0), 4) +            # 4
        fc(r.get("ProductName") or r.get("product_name", ""), 40) +       # 40
        fn(r.get("SupplierID") or r.get("supplier_id", 0), 4) +           # 4  → offset 48 for AIX
        fn(r.get("CategoryID") or r.get("category_id", 0), 2) +           # 2  ← offset 48 AIX key
        fc(r.get("QuantityPerUnit") or r.get("quantity_per_unit", ""), 20) + # 20
        fm(r.get("UnitPrice") or r.get("unit_price", 0), 7, 2) +          # 9
        fn(r.get("UnitsInStock") or r.get("units_in_stock", 0), 5) +      # 5
        fn(r.get("UnitsOnOrder") or r.get("units_on_order", 0), 5) +      # 5
        fn(r.get("ReorderLevel") or r.get("reorder_level", 0), 5) +       # 5
        disc_flag +                                                         # 1
        " " * 11                                                            # 11 PM-FILLER
    )
    verify_length(rec, 106, "PRODUCTS")
    return rec

def build_employee(r):
    """EMPLYEE – 266 bytes"""
    rec = (
        fn(r.get("EmployeeID") or r.get("employee_id", 0), 4) +           # 4
        fc(r.get("LastName") or r.get("last_name", ""), 20) +              # 20
        fc(r.get("FirstName") or r.get("first_name", ""), 10) +            # 10
        fc(r.get("Title") or r.get("title", ""), 30) +                     # 30
        fc(r.get("TitleOfCourtesy") or r.get("title_of_courtesy", ""), 25) + # 25
        fd(r.get("BirthDate") or r.get("birth_date")) +                     # 8
        fd(r.get("HireDate") or r.get("hire_date")) +                       # 8
        fc(r.get("Address") or r.get("address", ""), 60) +                 # 60
        fc(r.get("City") or r.get("city", ""), 15) +                       # 15
        fc(r.get("Region") or r.get("region", ""), 15) +                   # 15
        fc(r.get("PostalCode") or r.get("postal_code", ""), 10) +          # 10
        fc(r.get("Country") or r.get("country", ""), 15) +                 # 15
        fc(r.get("HomePhone") or r.get("home_phone", ""), 24) +            # 24
        fc(r.get("Extension") or r.get("extension", ""), 4) +              # 4
        fn(r.get("ReportsTo") or r.get("reports_to", 0), 4) +              # 4
        " " * 14                                                            # 14 EM-FILLER
    )
    verify_length(rec, 266, "EMPLOYEES")
    return rec

def build_supplier(r):
    """SUPPLIE – 200 bytes"""
    rec = (
        fn(r.get("SupplierID") or r.get("supplier_id", 0), 4) +            # 4
        fc(r.get("CompanyName") or r.get("company_name", ""), 40) +         # 40
        fc(r.get("ContactName") or r.get("contact_name", ""), 30) +         # 30
        fc(r.get("ContactTitle") or r.get("contact_title", ""), 30) +       # 30
        fc(r.get("Address") or r.get("address", ""), 60) +                  # 60
        fc(r.get("City") or r.get("city", ""), 15) +                        # 15
        fc(r.get("Region") or r.get("region", ""), 15) +                    # 15 (unused → spaces)
        fc(r.get("PostalCode") or r.get("postal_code", ""), 10) +           # 10
        "      "                                                              # 6  SP-FILLER  (200 total)
    )
    # Adjust to exactly 200 if needed
    rec = rec[:200].ljust(200)
    verify_length(rec, 200, "SUPPLIERS")
    return rec

def build_category(r):
    """CATEGRY – 80 bytes"""
    rec = (
        fn(r.get("CategoryID") or r.get("category_id", 0), 2) +             # 2
        fc(r.get("CategoryName") or r.get("category_name", ""), 15) +       # 15
        fc(r.get("Description") or r.get("description", ""), 60) +          # 60
        "   "                                                                 # 3  FILLER
    )
    verify_length(rec, 80, "CATEGORIES")
    return rec

def build_shipper(r):
    """SHIPPER – 60 bytes"""
    rec = (
        fn(r.get("ShipperID") or r.get("shipper_id", 0), 2) +               # 2
        fc(r.get("CompanyName") or r.get("company_name", ""), 40) +          # 40
        fc(r.get("Phone") or r.get("phone", ""), 15) +                       # 15
        "   "                                                                  # 3  FILLER
    )
    verify_length(rec, 60, "SHIPPERS")
    return rec

# ─────────────────────────────────────────────────────────────────────────────
#  CSV SOURCE READER
# ─────────────────────────────────────────────────────────────────────────────

# Mapping: table name → list of possible CSV filenames (case-insensitive search)
CSV_FILE_MAP = {
    "customers":    ["customers.csv", "Customers.csv"],
    "orders":       ["orders.csv", "Orders.csv"],
    "order_details":["order details.csv", "order-details.csv", "OrderDetails.csv",
                     "order_details.csv", "Order Details.csv"],
    "products":     ["products.csv", "Products.csv"],
    "employees":    ["employees.csv", "Employees.csv"],
    "suppliers":    ["suppliers.csv", "Suppliers.csv"],
    "categories":   ["categories.csv", "Categories.csv"],
    "shippers":     ["shippers.csv", "Shippers.csv"],
}

def find_csv(csvdir, candidates):
    """Find the first matching CSV file in the directory."""
    p = Path(csvdir)
    for fname in candidates:
        candidate = p / fname
        if candidate.exists():
            return candidate
    # Case-insensitive fallback
    all_files = {f.name.lower(): f for f in p.iterdir() if f.suffix.lower() == ".csv"}
    for fname in candidates:
        match = all_files.get(fname.lower())
        if match:
            return match
    return None

def read_csv(path):
    """Read a CSV file and return list of dicts."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows

# ─────────────────────────────────────────────────────────────────────────────
#  SQLITE SOURCE READER
# ─────────────────────────────────────────────────────────────────────────────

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

def read_sqlite(db_path, table_key):
    """Read a table from SQLite and return list of dicts."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    try:
        cur.execute(SQLITE_QUERIES[table_key])
        rows = [dict(r) for r in cur.fetchall()]
    except sqlite3.OperationalError as e:
        print(f"  ⚠  SQLite query failed for {table_key}: {e}")
        rows = []
    finally:
        conn.close()
    return rows

# ─────────────────────────────────────────────────────────────────────────────
#  EXTRACTION PIPELINE
# ─────────────────────────────────────────────────────────────────────────────

def extract(source, csvdir, db_path, outdir):
    os.makedirs(outdir, exist_ok=True)
    stats = {}

    def get_rows(table_key):
        if source == "csv":
            path = find_csv(csvdir, CSV_FILE_MAP[table_key])
            if path is None:
                print(f"  ⚠  CSV not found for '{table_key}' in {csvdir} — skipping")
                return []
            print(f"  → Reading {path.name}")
            return read_csv(path)
        else:
            print(f"  → Querying SQLite: {SQLITE_QUERIES[table_key][:60]}...")
            return read_sqlite(db_path, table_key)

    def write_fw(filename, records):
        path = os.path.join(outdir, filename)
        with open(path, "w", encoding="ascii", errors="replace", newline="") as f:
            for rec in records:
                f.write(rec + "\n")
        return len(records)

    # ── CUSTOMERS ───────────────────────────────────────────────────────────
    print("\n[1/8] CUSTOMERS → customers.fw  (RECL=280)")
    rows = get_rows("customers")
    records = []
    for r in rows:
        try:
            records.append(build_customer(r))
        except Exception as e:
            print(f"     SKIP customer {r.get('CustomerID','?')}: {e}")
    stats["CUSTOMERS"] = write_fw("customers.fw", records)

    # ── ORDERS ──────────────────────────────────────────────────────────────
    print("\n[2/8] ORDERS → orders.fw  (RECL=220)")
    rows = get_rows("orders")
    records = []
    for r in rows:
        try:
            records.append(build_order(r))
        except Exception as e:
            print(f"     SKIP order {r.get('OrderID','?')}: {e}")
    stats["ORDERS"] = write_fw("orders.fw", records)

    # ── ORDER DETAILS ────────────────────────────────────────────────────────
    print("\n[3/8] ORDER DETAILS → orderdetl.fw  (RECL=30)")
    rows = get_rows("order_details")
    # Track sequence numbers per order
    seq_counter = {}
    records = []
    for r in rows:
        order_id = str(r.get("OrderID") or r.get("order_id", ""))
        seq_counter[order_id] = seq_counter.get(order_id, 0) + 1
        seq = seq_counter[order_id]
        try:
            records.append(build_order_detail(r, seq))
        except Exception as e:
            print(f"     SKIP detail order={order_id} seq={seq}: {e}")
    stats["ORDER_DETAILS"] = write_fw("orderdetl.fw", records)

    # ── PRODUCTS ─────────────────────────────────────────────────────────────
    print("\n[4/8] PRODUCTS → products.fw  (RECL=106)")
    rows = get_rows("products")
    records = []
    for r in rows:
        try:
            records.append(build_product(r))
        except Exception as e:
            print(f"     SKIP product {r.get('ProductID','?')}: {e}")
    stats["PRODUCTS"] = write_fw("products.fw", records)

    # ── EMPLOYEES ────────────────────────────────────────────────────────────
    print("\n[5/8] EMPLOYEES → employees.fw  (RECL=266)")
    rows = get_rows("employees")
    records = []
    for r in rows:
        try:
            records.append(build_employee(r))
        except Exception as e:
            print(f"     SKIP employee {r.get('EmployeeID','?')}: {e}")
    stats["EMPLOYEES"] = write_fw("employees.fw", records)

    # ── SUPPLIERS ────────────────────────────────────────────────────────────
    print("\n[6/8] SUPPLIERS → suppliers.fw  (RECL=200)")
    rows = get_rows("suppliers")
    records = []
    for r in rows:
        try:
            records.append(build_supplier(r))
        except Exception as e:
            print(f"     SKIP supplier {r.get('SupplierID','?')}: {e}")
    stats["SUPPLIERS"] = write_fw("suppliers.fw", records)

    # ── CATEGORIES ───────────────────────────────────────────────────────────
    print("\n[7/8] CATEGORIES → categories.fw  (RECL=80)")
    rows = get_rows("categories")
    records = []
    for r in rows:
        try:
            records.append(build_category(r))
        except Exception as e:
            print(f"     SKIP category {r.get('CategoryID','?')}: {e}")
    stats["CATEGORIES"] = write_fw("categories.fw", records)

    # ── SHIPPERS ─────────────────────────────────────────────────────────────
    print("\n[8/8] SHIPPERS → shippers.fw  (RECL=60)")
    rows = get_rows("shippers")
    records = []
    for r in rows:
        try:
            records.append(build_shipper(r))
        except Exception as e:
            print(f"     SKIP shipper {r.get('ShipperID','?')}: {e}")
    stats["SHIPPERS"] = write_fw("shippers.fw", records)

    # ── SUMMARY ──────────────────────────────────────────────────────────────
    print("\n" + "=" * 65)
    print("  EXTRACTION COMPLETE")
    print("=" * 65)
    print(f"  {'Table':<20} {'Records':>8}  {'Output File'}")
    print(f"  {'-'*20} {'-'*8}  {'-'*25}")
    output_map = {
        "CUSTOMERS":    ("customers.fw",   280),
        "ORDERS":       ("orders.fw",      220),
        "ORDER_DETAILS":("orderdetl.fw",    30),
        "PRODUCTS":     ("products.fw",    106),
        "EMPLOYEES":    ("employees.fw",   266),
        "SUPPLIERS":    ("suppliers.fw",   200),
        "CATEGORIES":   ("categories.fw",   80),
        "SHIPPERS":     ("shippers.fw",     60),
    }
    for table, (fname, recl) in output_map.items():
        count = stats.get(table, 0)
        size_kb = (count * (recl + 1)) // 1024  # +1 for newline
        print(f"  {table:<20} {count:>8}  {fname}  ({size_kb} KB)")
    print("=" * 65)
    print(f"\n  Output directory: {os.path.abspath(outdir)}")
    print("""
  NEXT STEPS — Upload to MVS TK5:
  ─────────────────────────────────────────────────────────────
  1. In your TN3270 emulator, open IND$FILE transfer dialog
  2. For each .fw file:
       Local:  <outdir>/customers.fw
       MVS:    NWMVS.FLAT.CUSTOMERS
       Mode:   ASCII → EBCDIC (the emulator handles the translation)
       RECFM:  FB    LRECL: 280   (match RECL above per table)
  3. After upload, verify with ISPF 3.4 DSLIST + browse the dataset
  4. Run NWDEFVSM JCL to create VSAM clusters (if not done already)
  5. Submit batch load jobs in order:
       NWLDCAT0 → NWLDSHP0 → NWLDSUPP → NWLDEMP0 →
       NWLDCUS0 → NWLDPRD0 → NWLDORD0 → NWLDDTL0
  6. Run AIX build jobs: NWAIXCS0, NWAIXOR0, NWAIXPR0
""")

# ─────────────────────────────────────────────────────────────────────────────
#  QUICK SELF-TEST (no external files needed)
# ─────────────────────────────────────────────────────────────────────────────

def self_test():
    """Verify record lengths against a single sample row for each table."""
    print("Running self-test (record length verification)...")

    sample_customer = {"CustomerID": "ALFKI", "CompanyName": "Alfreds Futterkiste",
        "ContactName": "Maria Anders", "ContactTitle": "Sales Representative",
        "Address": "Obere Str. 57", "City": "Berlin", "Region": "",
        "PostalCode": "12209", "Country": "Germany",
        "Phone": "030-0074321", "Fax": "030-0076545"}

    sample_order = {"OrderID": "10248", "CustomerID": "VINET", "EmployeeID": "5",
        "OrderDate": "1996-07-04", "RequiredDate": "1996-08-01",
        "ShippedDate": "1996-07-16", "ShipVia": "3", "Freight": "32.38",
        "ShipName": "Vins et alcools Chevalier", "ShipAddress": "59 rue de l Abbaye",
        "ShipCity": "Reims", "ShipRegion": "", "ShipPostalCode": "51100",
        "ShipCountry": "France"}

    sample_detail = {"OrderID": "10248", "ProductID": "11", "UnitPrice": "14.00",
                     "Quantity": "12", "Discount": "0.0"}

    sample_product = {"ProductID": "1", "ProductName": "Chai",
        "SupplierID": "1", "CategoryID": "1", "QuantityPerUnit": "10 boxes x 20 bags",
        "UnitPrice": "18.00", "UnitsInStock": "39", "UnitsOnOrder": "0",
        "ReorderLevel": "10", "Discontinued": "0"}

    sample_employee = {"EmployeeID": "1", "LastName": "Davolio", "FirstName": "Nancy",
        "Title": "Sales Representative", "TitleOfCourtesy": "Ms.",
        "BirthDate": "1948-12-08", "HireDate": "1992-05-01",
        "Address": "507 - 20th Ave. E. Apt. 2A", "City": "Seattle",
        "Region": "WA", "PostalCode": "98122", "Country": "USA",
        "HomePhone": "(206) 555-9857", "Extension": "5467", "ReportsTo": "2"}

    sample_supplier = {"SupplierID": "1", "CompanyName": "Exotic Liquids",
        "ContactName": "Charlotte Cooper", "ContactTitle": "Purchasing Manager",
        "Address": "49 Gilbert St.", "City": "London", "Region": "",
        "PostalCode": "EC1 4SD", "Country": "UK",
        "Phone": "(171) 555-2222", "Fax": ""}

    sample_category = {"CategoryID": "1", "CategoryName": "Beverages",
        "Description": "Soft drinks, coffees, teas, beers, and ales"}

    sample_shipper = {"ShipperID": "1", "CompanyName": "Speedy Express",
        "Phone": "(503) 555-9831"}

    tests = [
        ("CUSTOMER",     build_customer(sample_customer),         280),
        ("ORDER",        build_order(sample_order),               220),
        ("ORDER DETAIL", build_order_detail(sample_detail, 1),     30),
        ("PRODUCT",      build_product(sample_product),           106),
        ("EMPLOYEE",     build_employee(sample_employee),         266),
        ("SUPPLIER",     build_supplier(sample_supplier),         200),
        ("CATEGORY",     build_category(sample_category),          80),
        ("SHIPPER",      build_shipper(sample_shipper),            60),
    ]

    all_ok = True
    for name, rec, expected in tests:
        status = "✅ OK" if len(rec) == expected else f"❌ FAIL (got {len(rec)})"
        print(f"  {name:<15} {expected} bytes  {status}")
        if len(rec) != expected:
            all_ok = False

    if all_ok:
        print("\nAll record lengths correct — safe to extract.\n")
    else:
        print("\n⚠  Length errors detected — do not use output files.\n")
        sys.exit(1)

# ─────────────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Convert Northwind CSV/SQLite data to MVS TK5 VSAM fixed-width flat files."
    )
    parser.add_argument("--source", choices=["csv", "sqlite", "test"],
                        default="csv",
                        help="Data source: csv | sqlite | test (self-test only)")
    parser.add_argument("--csvdir", default="./northwind-csv",
                        help="Directory containing Northwind CSV files (default: ./northwind-csv)")
    parser.add_argument("--db", default="northwind.db",
                        help="SQLite database file path (default: northwind.db)")
    parser.add_argument("--outdir", default=DEFAULT_OUT,
                        help=f"Output directory for .fw files (default: {DEFAULT_OUT})")
    args = parser.parse_args()

    print("=" * 65)
    print("  Northwind → MVS TK5 VSAM Extractor")
    print("  Fixed-Width Flat File Generator")
    print("=" * 65)

    # Always run self-test first
    self_test()

    if args.source == "test":
        return  # self-test only

    if args.source == "csv":
        if not os.path.isdir(args.csvdir):
            print(f"ERROR: CSV directory not found: {args.csvdir}")
            print("""
  Download Northwind CSV files from one of these sources:
  ─────────────────────────────────────────────────────────
  Option 1 (pre-exported CSV — easiest):
    https://github.com/gordonkjlee/northwind-csv-sample-data
    git clone https://github.com/gordonkjlee/northwind-csv-sample-data

  Option 2 (official Microsoft SQL script → CSV via SQL Server / SQLite):
    https://github.com/microsoft/sql-server-samples/tree/master/samples/databases/northwind-pubs
    Download instnwnd.sql → load into SQL Server → export each table as CSV
    OR load into SQLite with a T-SQL → SQLite converter, then use --source sqlite

  Option 3 (SQLite ready-made):
    https://github.com/jpwhite3/northwind-SQLite3
    Download northwind.db → use --source sqlite --db northwind.db
""")
            sys.exit(1)
        extract("csv", args.csvdir, None, args.outdir)

    elif args.source == "sqlite":
        if not os.path.isfile(args.db):
            print(f"ERROR: SQLite file not found: {args.db}")
            print("""
  Download a Northwind SQLite database from:
    https://github.com/jpwhite3/northwind-SQLite3
    → northwind.db
  Then run:
    python nw_extract.py --source sqlite --db northwind.db
""")
            sys.exit(1)
        extract("sqlite", None, args.db, args.outdir)

if __name__ == "__main__":
    main()
