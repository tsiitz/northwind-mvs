# Contributing to Northwind MVS

Thank you for your interest in contributing! This project aims to be the most
complete, well-documented example of a classic IBM mainframe COBOL/VSAM/CICS
application built from a familiar modern data source.

## What We're Looking For

### High Priority
- **Remaining COBOL programs** — several stubs are listed in `cobol/` but not yet
  fully implemented (NWCUM000, NWOUI000, NWOEM000, NWPUI000, NWPUM000,
  NWEUM000, NWSUM000, NWCAM000, NWMAIN00, NWHLP000, NWERR000,
  NWLDPRD0, NWLDORD0, NWLDDTL0, NWRPSAL0, NWRPORD0)
- **BMS mapsets** — most mapsets beyond NWMAINMS and NWCUIMS still need their
  full source
- **JCL PROC library** — a `NWMVS.PROCLIB` with standard compile/linkedit procs

### Medium Priority
- REXX or CLIST utilities for interactive TK5 administration
- A VSAM backup/restore automation script (IDCAMS REPRO)
- Automated record-count verification job comparing VSAM vs flat file

### Nice to Have
- GitHub Actions workflow for offline JCL/COBOL syntax checking
- A DASD space calculator (Python) based on record counts
- A TK5 Docker compose file for one-command setup

---

## Coding Standards

### COBOL
- IBM COBOL-74 / COBOL-85 compatible syntax
- Column 8 for Division/Section/Paragraph names (Area A)
- Column 12 for statements (Area B)
- All VSAM I/O followed immediately by file-status evaluation
- EXEC CICS HANDLE CONDITION NOT used — use RESP/RESP2 only
- COMMAREA always checked for EIBCALEN > 0 before access
- All programs end with `END PROGRAM programname.`

### BMS
- All mapsets target 3270 Model 2 (80 columns × 24 rows)
- Row 1–2: title bar, Row 3: separator, Rows 4–20: data area
- Row 22: message field, Rows 23–24: PF key legend
- Use `DFHMSD TYPE=&SYSPARM` to support both MAP and DSECT assembly

### JCL
- Job names follow `NWxxxxxxx` 8-character convention
- All jobs include `CLASS=A,MSGCLASS=X,MSGLEVEL=(1,1)`
- Inline `/*` delimiters on all DD `*` datasets
- Comments use `//*` and describe the step purpose

### Python
- Python 3.8+ compatible
- No third-party dependencies except `pyodbc` (Windows-only, Access script)
- Include docstrings on all functions
- `argparse` for CLI — no positional-only arguments

---

## Pull Request Process

1. Fork the repository and create a branch: `git checkout -b feature/NWOUI000-order-inquiry`
2. Follow the coding standards above
3. Test COBOL programs by compiling and running on MVS TK5 before submitting
4. Update `README.md` if adding new programs (update the file tree and TRANSID table)
5. Open a PR with a clear description of what was added/changed and which
   TRANSID or report it implements

---

## Issues

Use GitHub Issues to report:
- Bugs in the Python extraction scripts
- VSAM record layout discrepancies
- JCL that produces unexpected return codes on TK5
- Documentation errors or gaps

Please include your TK5 version (Update 4 or 5), Hercules version, and OS.

---

## Questions

If you're new to mainframe development, the following resources are excellent
starting points before contributing:

- **Jay Moseley's site**: https://www.jaymoseley.com/hercules/ — the definitive
  MVS 3.8j reference for hobbyists
- **Moshix YouTube**: https://www.youtube.com/@moshix — video tutorials for TK4-/TK5
- **KICKS documentation**: http://www.kicksfortso.com — Mike Noel's KICKS user guide
- **CBT Tape**: https://www.cbttape.org — enormous library of MVS utilities and examples
