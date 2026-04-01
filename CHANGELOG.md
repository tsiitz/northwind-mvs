# Changelog

All notable changes to this project will be documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [1.0.0] — Initial Release

### Added
**SDLC Documentation**
- `docs/NW-MVS-SDLC-Package.docx` — Full 12-phase SDLC covering feasibility,
  requirements, ER analysis, architecture, VSAM file layouts, BMS screen
  designs, COBOL program specs, JCL run book, KICKS transaction catalog,
  development standards, test plan, and deployment/operations manual
- `docs/NW-MVS-TK5-Implementation-Guide.docx` — 16-section step-by-step guide
  for deploying the application on MVS TK5 Update 5

**JCL**
- `jcl/NWDEFVSM.jcl` — IDCAMS definitions for all 8 VSAM KSDS clusters,
  3 Alternate Indexes, and 3 PATH entries
- `jcl/NWLOADJCL.jcl` — Batch load jobs (CUSTMAST, PRODMAST, ORDRMAST,
  ORDRDETL), AIX build jobs, report jobs, COBOL compile/linkedit JCL
- `jcl/NWKICKST.asm` — KICKS PCT, PPT, and FCT table assembly source for
  all 15 TRANSIDs

**COBOL Programs**
- `cobol/NWCUI000.cbl` — Full pseudo-conversational Customer Inquiry (NCUI):
  VSAM direct read, AIX browse by name, PF7/PF8 scroll, PF5 transfer to orders
- `cobol/NWLDCUS0.cbl` — Batch Customer Master loader with validation,
  duplicate-key handling, and load statistics report
- `cobol/NWRPINV0.cbl` — Inventory Reorder Report: sequential VSAM browse,
  supplier lookup, formatted 133-column print lines

**BMS Mapsets**
- `bms/NWMAINMS.asm` — Main Menu (NWND) and Customer Inquiry (NCUI) mapsets

**Copybooks**
- `copybooks/NWCPCUST.cpy` — Customer Master record layout (280 bytes)
- `copybooks/NWCPORDR.cpy` — Order Master (220 bytes) and Order Detail (30 bytes)
- `copybooks/NWCPPROD.cpy` — Product Master record layout (106 bytes)

**Python Scripts**
- `scripts/nw_extract.py` — Converts Northwind CSV or SQLite data to
  fixed-width flat files matching all VSAM copybook layouts. Includes
  built-in self-test verifying all 8 record lengths. Supports CSV and
  SQLite sources.
- `scripts/nw_access_load.py` — Builds a complete MS Access .accdb from
  the same CSV/SQLite source. Creates all 8 tables with referential
  integrity, plus 10 saved queries mirroring COBOL/KICKS inquiry logic
  (Windows only, requires Access Database Engine)

**Repository Infrastructure**
- `README.md` — Full project documentation with quick start, VSAM layout
  table, TRANSID catalog, comparison guide, and resource links
- `CONTRIBUTING.md` — Coding standards and contribution guidelines
- `CHANGELOG.md` — This file
- `LICENSE` — MIT license with Northwind and third-party notices
- `.gitignore` — Excludes DASD images, generated flat files, Access .accdb,
  Python cache, editor files
- `requirements.txt` — Python dependencies (pyodbc for Access script)
- `data/sample/.gitkeep` — Placeholder for sample data directory

---

## [Unreleased]

### Planned
- Remaining COBOL online programs: NWCUM000, NWOUI000, NWOEM000, NWPUI000,
  NWPUM000, NWEUM000, NWSUM000, NWCAM000, NWMAIN00, NWHLP000, NWERR000
- Remaining batch loaders: NWLDPRD0, NWLDORD0, NWLDDTL0
- Remaining batch reports: NWRPSAL0, NWRPORD0
- Remaining BMS mapsets: NWCUMMS, NWOUIMS, NWOEMMS, NWPUIMS, NWPUMMS,
  NWEUMMS, NWSUMMS, NWHLPMS, NWERRMS
- Additional copybooks: NWCPEMP, NWCPSUPP, NWCPCAT, NWCPSHIP
- JCL PROC library (NWMVS.PROCLIB)
- GitHub Actions workflow for offline syntax validation
