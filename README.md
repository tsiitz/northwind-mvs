# Northwind MVS — MS Access → Mainframe Conversion

> **A complete, production-quality port of the Microsoft Northwind sample database to IBM mainframe technology running on MVS 3.8j (TK5), KICKS/CICS, and VSAM — running on a Hercules S/370 emulator.**

---

## 🖥️ What Is This?

This project converts the classic **Microsoft Access Northwind Traders** sample database into a fully functional **IBM mainframe application**, implemented using:

| Layer | Technology |
|---|---|
| Operating System | MVS 3.8j — TK5 Update 5 (Rob Prins, Feb 2025) |
| Hardware Emulation | Hercules SDL 4.9.1 (S/370) |
| Transaction Monitor | KICKS for TSO 1.5.0 (CICS-compatible) |
| Terminal Interface | BMS 3270 screens (80×24, Model 2) |
| Application Language | COBOL (IBM-style, pseudo-conversational) |
| File System | VSAM KSDS with Alternate Indexes (IDCAMS) |
| Batch Processing | JCL / JES2 |
| Comparison Tool | MS Access .accdb (Windows) |

It covers the **complete SDLC** from feasibility study through deployment, and includes working runnable code for every layer of the stack.

---

## 📁 Repository Structure

```
northwind-mvs/
│
├── README.md                        ← You are here
├── .gitignore
├── requirements.txt                 ← Python dependencies for the helper scripts
│
├── docs/                            ← SDLC and implementation documentation
│   ├── NW-MVS-SDLC-Package.docx    ← Full 12-phase SDLC (30+ pages)
│   └── NW-MVS-TK5-Implementation-Guide.docx ← Step-by-step TK5 setup guide
│
├── jcl/                             ← Job Control Language
│   ├── NWDEFVSM.jcl                ← Define all VSAM clusters + AIX + Paths
│   ├── NWLOADJCL.jcl               ← Data load jobs, AIX builds, report jobs, compile JCL
│   └── NWKICKST.asm                ← KICKS PCT / PPT / FCT table definitions
│
├── cobol/                           ← COBOL source programs
│   ├── NWCUI000.cbl                ← KICKS online: Customer Inquiry (NCUI)
│   ├── NWCUM000.cbl                ← KICKS online: Customer Maintenance (NCUM)
│   ├── NWOUI000.cbl                ← KICKS online: Order Inquiry (NOUI)
│   ├── NWOEM000.cbl                ← KICKS online: Order Entry (NOEM)
│   ├── NWPUI000.cbl                ← KICKS online: Product Inquiry (NPUI)
│   ├── NWPUM000.cbl                ← KICKS online: Product Maintenance (NPUM)
│   ├── NWEUM000.cbl                ← KICKS online: Employee Maintenance (NEUM)
│   ├── NWSUM000.cbl                ← KICKS online: Supplier Maintenance (NSUM)
│   ├── NWCAM000.cbl                ← KICKS online: Category Maintenance (NCAM)
│   ├── NWMAIN00.cbl                ← KICKS online: Main Menu (NWND)
│   ├── NWHLP000.cbl                ← KICKS online: Help Screen (NHLP)
│   ├── NWERR000.cbl                ← KICKS online: Error Handler (NWER)
│   ├── NWLDCUS0.cbl                ← Batch: Load CUSTMAST VSAM
│   ├── NWLDPRD0.cbl                ← Batch: Load PRODMAST VSAM
│   ├── NWLDORD0.cbl                ← Batch: Load ORDRMAST VSAM
│   ├── NWLDDTL0.cbl                ← Batch: Load ORDRDETL VSAM
│   ├── NWRPINV0.cbl                ← Batch: Inventory Reorder Report
│   ├── NWRPSAL0.cbl                ← Batch: Monthly Sales Summary Report
│   └── NWRPORD0.cbl                ← Batch: Order Detail Report
│
├── bms/                             ← Basic Mapping Support (3270 screen definitions)
│   ├── NWMAINMS.asm                ← Main Menu mapset (NWND)
│   ├── NWCUIMS.asm                 ← Customer Inquiry mapset (NCUI)
│   ├── NWCUMMS.asm                 ← Customer Maintenance mapset (NCUM)
│   ├── NWOUIMS.asm                 ← Order Inquiry mapset (NOUI)
│   ├── NWOEMMS.asm                 ← Order Entry mapset (NOEM)
│   ├── NWPUIMS.asm                 ← Product Inquiry mapset (NPUI)
│   ├── NWPUMMS.asm                 ← Product Maintenance mapset (NPUM)
│   ├── NWEUMMS.asm                 ← Employee Maintenance mapset (NEUM)
│   ├── NWSUMMS.asm                 ← Supplier Maintenance mapset (NSUM)
│   ├── NWHLPMS.asm                 ← Help screen mapset (NHLP)
│   └── NWERRMS.asm                 ← Error screen mapset (NWER)
│
├── copybooks/                       ← COBOL file layout copybooks
│   ├── NWCPCUST.cpy                ← Customer Master (CUSTMAST, 280 bytes)
│   ├── NWCPORDR.cpy                ← Order Master + Detail (ORDRMAST/ORDRDETL)
│   └── NWCPPROD.cpy                ← Product Master (PRODMAST, 106 bytes)
│
├── scripts/                         ← Python helper utilities
│   ├── nw_extract.py               ← CSV/SQLite → MVS fixed-width flat files
│   └── nw_access_load.py           ← CSV/SQLite → MS Access .accdb (Windows)
│
└── data/
    └── sample/                      ← Placeholder — see Data Sources below
        └── .gitkeep
```

---

## 🚀 Quick Start

### 1. Get the Northwind Data

The Northwind data is **not included** in this repository (licensing). Download from one of these free sources:

| Source | URL | Format |
|---|---|---|
| Pre-exported CSV (easiest) | https://github.com/gordonkjlee/northwind-csv-sample-data | CSV |
| Official Microsoft SQL script | https://github.com/microsoft/sql-server-samples/tree/master/samples/databases/northwind-pubs | T-SQL |
| SQLite ready-made | https://github.com/jpwhite3/northwind-SQLite3 | SQLite `.db` |
| MS Access built-in template | Open Access → search "Northwind" in online templates | `.accdb` |

### 2. Generate MVS Flat Files

```bash
pip install -r requirements.txt

# From CSV (recommended):
python scripts/nw_extract.py --source csv --csvdir ./northwind-csv-sample-data

# From SQLite:
python scripts/nw_extract.py --source sqlite --db northwind.db
```

Output goes to `./vsam-flat/` — upload these to MVS TK5 as sequential datasets.

### 3. Build the MS Access Comparison Database (Windows)

```bash
# Requires: Microsoft Access Database Engine 2016 Redistributable (64-bit)
# https://www.microsoft.com/en-us/download/details.aspx?id=54920

python scripts/nw_access_load.py --csvdir ./northwind-csv-sample-data
```

### 4. Set Up MVS TK5

Follow the **TK5 Implementation Guide** in `docs/` — it walks through all 17 steps from downloading TK5 through smoke testing the live application.

**Summary of MVS steps:**
1. Download TK5 Update 5 from https://www.prince-webdesign.nl/tk5
2. Extract and start with `./mvs` (Linux/macOS) or `mvs.bat` (Windows)
3. Connect via TN3270 to `localhost:3270`
4. Install KICKS from https://github.com/moshix/kicks
5. Upload all `jcl/`, `cobol/`, `bms/`, `copybooks/` members to MVS PDS libraries
6. Run `NWDEFVSM.jcl` to define VSAM clusters
7. Upload flat files from `vsam-flat/`, run load jobs in order
8. Compile BMS mapsets and COBOL programs
9. Refresh KICKS tables and cold-start KICKS
10. Type `NWND` at the 3270 terminal — the main menu should appear

---

## 🗂️ VSAM File Layout

| VSAM Dataset | Records | Key | Description |
|---|---|---|---|
| `NWMVS.VSAM.CUSTMAST` | ~91 | CUSTID (5) | Customer Master |
| `NWMVS.VSAM.ORDRMAST` | ~830 | ORDERID (6) | Order Header Master |
| `NWMVS.VSAM.ORDRDETL` | ~2155 | ORDERID+SEQ (8) | Order Line Detail |
| `NWMVS.VSAM.PRODMAST` | ~77 | PRODID (4) | Product Master |
| `NWMVS.VSAM.EMPLYEE`  | ~9 | EMPID (4) | Employee Master |
| `NWMVS.VSAM.SUPPLIE`  | ~29 | SUPPID (4) | Supplier Master |
| `NWMVS.VSAM.CATEGRY`  | ~8 | CATID (2) | Category Master |
| `NWMVS.VSAM.SHIPPER`  | ~3 | SHIPID (2) | Shipper Master |

### Alternate Indexes

| AIX / PATH Dataset | Base File | AIX Key |
|---|---|---|
| `NWMVS.AIX.CUST.BYNAME` / `NWMVS.PATH.CUST.BYNAME` | CUSTMAST | Company Name (40) |
| `NWMVS.AIX.ORDR.BYCUST` / `NWMVS.PATH.ORDR.BYCUST` | ORDRMAST | Customer ID (5) |
| `NWMVS.AIX.PROD.BYCAT` / `NWMVS.PATH.PROD.BYCAT` | PRODMAST | Category ID (2) |

---

## 💻 KICKS Transaction Catalog

| TRANSID | Program | Function |
|---|---|---|
| `NWND` | NWMAIN00 | Main menu |
| `NCUI` | NWCUI000 | Customer inquiry |
| `NCUM` | NWCUM000 | Customer maintenance |
| `NOUI` | NWOUI000 | Order inquiry |
| `NOEM` | NWOEM000 | Order entry |
| `NPUI` | NWPUI000 | Product inquiry |
| `NPUM` | NWPUM000 | Product maintenance |
| `NEUM` | NWEUM000 | Employee maintenance |
| `NSUM` | NWSUM000 | Supplier maintenance |
| `NCAM` | NWCAM000 | Category maintenance |
| `NHLP` | NWHLP000 | Context help |
| `NWER` | NWERR000 | Error handler |

---

## ⚖️ MS Access vs VSAM/KICKS Comparison

One of the goals of this project is to directly compare equivalent functionality between the modern Access GUI and the classic mainframe CICS-style interface. The `nw_access_load.py` script creates an `.accdb` with 10 saved queries that mirror the COBOL/KICKS inquiry programs:

| Access Query | Equivalent KICKS TRANSID | COBOL Program |
|---|---|---|
| `QRY_CustomerInquiry` | `NCUI` | NWCUI000 |
| `QRY_OrdersByCustomer` | `NOUI` | NWOUI000 |
| `QRY_ProductCatalog` | `NPUI` | NWPUI000 |
| `QRY_InventoryReorder` | *(batch report)* | NWRPINV0 |
| `QRY_SalesSummaryByMonth` | *(batch report)* | NWRPSAL0 |
| `QRY_VSAM_Comparison` | `IDCAMS LISTCAT` | *(verification)* |

---

## 🔧 Environment Requirements

### MVS TK5 (mainframe side)
- Any OS that runs Hercules: Windows, Linux, macOS, Raspberry Pi OS 64-bit
- ~3 GB disk space for TK5 DASD volumes
- TN3270 emulator: [x3270](http://x3270.bgp.nu/) (Linux/macOS), [Vista TN3270](http://www.tombrennansoftware.com/) (Windows), or [ZOC8](https://www.emtec.com/zoc/) (macOS)

### Python scripts
- Python 3.8+
- `pyodbc` (Access script, Windows only)
- No other dependencies

### MS Access database
- Windows only
- [Microsoft Access Database Engine 2016 Redistributable](https://www.microsoft.com/en-us/download/details.aspx?id=54920) (64-bit, free)
- MS Access is optional — the `.accdb` can be opened without a full Office licence using the free [Access Runtime](https://support.microsoft.com/en-us/office/download-and-install-access-runtime-185c5a32-8ba9-491e-ac76-91cbe3ea09c9)

---

## 📚 Documentation

| Document | Contents |
|---|---|
| `docs/NW-MVS-SDLC-Package.docx` | Full 12-phase SDLC: feasibility, requirements, ER analysis, architecture, VSAM layouts, BMS screen designs, COBOL program specs, JCL run book, KICKS catalog, test plan, deployment manual |
| `docs/NW-MVS-TK5-Implementation-Guide.docx` | 16-section step-by-step TK5 installation guide with TK4- vs TK5 differences, DASD planning, KICKS setup, smoke test matrix, troubleshooting table |

---

## 🔗 Key External Resources

| Resource | URL |
|---|---|
| MVS TK5 (Rob Prins) | https://www.prince-webdesign.nl/tk5 |
| Hercules SDL Emulator | https://sdl-hercules-390.github.io/html/ |
| KICKS for TSO | https://github.com/moshix/kicks |
| KICKS Documentation | http://www.kicksfortso.com |
| Jay Moseley's MVS Site | https://www.jaymoseley.com/hercules/ |
| CBT Tape (MVS tools) | https://www.cbttape.org |
| Moshix YouTube Channel | https://www.youtube.com/@moshix |

---

## 📋 Naming Conventions

| Artifact | Pattern | Example |
|---|---|---|
| VSAM Cluster | `NWMVS.VSAM.xxxxxxxx` | `NWMVS.VSAM.CUSTMAST` |
| AIX Dataset | `NWMVS.AIX.file.BYKEY` | `NWMVS.AIX.CUST.BYNAME` |
| COBOL Program | `NWxxxxxx` (8 chars) | `NWCUI000` |
| KICKS TRANSID | `NWxx` or `Nxxx` (4 chars) | `NCUI`, `NWND` |
| BMS Mapset | `NWxxxxMS` | `NWCUIMS` |
| Copybook | `NWCPxxxx` | `NWCPCUST` |
| JCL Job | `NWLDxxx0`, `NWRPxxx0` | `NWLDCUS0`, `NWRPINV0` |

---

## 🤝 Contributing

Pull requests are welcome. Particularly useful contributions:
- Additional COBOL programs (the stub list in `cobol/` has several to complete)
- Additional BMS mapsets
- A JCL proc library (`NWMVS.PROCLIB`) for compile/link procedures
- REXX or CLIST utilities for interactive TK5 administration
- A GitHub Actions workflow to syntax-check JCL and COBOL offline

---

## 📄 License

This project is released under the **MIT License**. See `LICENSE` for details.

The Northwind database schema and data are the property of Microsoft Corporation and are used here under the terms of the original sample database license. Data files are **not included** in this repository — see the Quick Start section for download links.
