      *================================================================*
      * PROGRAM:  NWRPINV0                                            *
      * SYSTEM:   NORTHWIND MVS MAINFRAME APPLICATION                 *
      * MODULE:   INVENTORY REORDER REPORT (BATCH)                   *
      * JOB:      NWRPINV                                             *
      * FUNCTION: READ PRODMAST VSAM SEQUENTIALLY                    *
      *           PRODUCE REORDER REPORT FOR ALL PRODUCTS WHERE      *
      *           UNITS-IN-STOCK <= REORDER-LEVEL                    *
      * INPUT:    NWMVS.VSAM.PRODMAST   (VSAM KSDS)                  *
      *           NWMVS.VSAM.SUPPLIE    (VSAM KSDS - FOR NAME)       *
      * OUTPUT:   SYSOUT (STANDARD MVS PRINT CLASS)                  *
      *================================================================*
       IDENTIFICATION DIVISION.
       PROGRAM-ID.   NWRPINV0.
       AUTHOR.       NORTHWIND MAINFRAME PROJECT.
       DATE-WRITTEN. 2025-01-01.
      *
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
      *
           SELECT PRODMAST ASSIGN TO PRODMAST
                           ORGANIZATION IS INDEXED
                           ACCESS MODE  IS SEQUENTIAL
                           RECORD KEY   IS PM-PROD-ID
                           FILE STATUS  IS WS-PROD-STATUS.
      *
           SELECT SUPPLIE  ASSIGN TO SUPPLIE
                           ORGANIZATION IS INDEXED
                           ACCESS MODE  IS RANDOM
                           RECORD KEY   IS SP-SUPP-ID
                           FILE STATUS  IS WS-SUPP-STATUS.
      *
           SELECT RPTOUT   ASSIGN TO RPTOUT
                           ORGANIZATION IS SEQUENTIAL
                           FILE STATUS  IS WS-RPT-STATUS.
      *
       DATA DIVISION.
       FILE SECTION.
      *
       FD  PRODMAST
           RECORDING MODE F
           RECORD CONTAINS 106 CHARACTERS.
       01  PRODUCT-MASTER-RECORD.
           05  PM-PROD-ID          PIC 9(4) COMP-3.
           05  PM-PROD-NAME        PIC X(40).
           05  PM-SUPP-ID          PIC 9(4) COMP-3.
           05  PM-CAT-ID           PIC 9(2) COMP-3.
           05  PM-QTY-PER-UNIT     PIC X(20).
           05  PM-UNIT-PRICE       PIC 9(7)V99 COMP-3.
           05  PM-UNITS-IN-STOCK   PIC 9(5) COMP-3.
           05  PM-UNITS-ON-ORDER   PIC 9(5) COMP-3.
           05  PM-REORDER-LEVEL    PIC 9(5) COMP-3.
           05  PM-DISCONTINUED     PIC X(1).
           05  PM-FILLER           PIC X(5).
      *
       FD  SUPPLIE
           RECORDING MODE F
           RECORD CONTAINS 200 CHARACTERS.
       01  SUPPLIER-RECORD.
           05  SP-SUPP-ID          PIC 9(4) COMP-3.
           05  SP-COMPANY-NAME     PIC X(40).
           05  SP-CONTACT-NAME     PIC X(30).
           05  SP-PHONE            PIC X(24).
           05  SP-FILLER           PIC X(102).
      *
       FD  RPTOUT
           RECORDING MODE F
           BLOCK CONTAINS 0 RECORDS
           RECORD CONTAINS 133 CHARACTERS.
       01  RPTOUT-RECORD           PIC X(133).
      *
       WORKING-STORAGE SECTION.
      *
       01  WS-STATUSES.
           05  WS-PROD-STATUS      PIC X(2) VALUE SPACES.
           05  WS-SUPP-STATUS      PIC X(2) VALUE SPACES.
           05  WS-RPT-STATUS       PIC X(2) VALUE SPACES.
      *
       01  WS-FLAGS.
           05  WS-EOF-FLAG         PIC X(1) VALUE 'N'.
               88  WS-EOF           VALUE 'Y'.
      *
       01  WS-COUNTERS.
           05  WS-PROD-READ        PIC 9(5) VALUE ZEROS.
           05  WS-REORDER-COUNT    PIC 9(5) VALUE ZEROS.
           05  WS-LINES-PER-PAGE   PIC 9(3) VALUE ZEROS.
           05  WS-PAGE-COUNT       PIC 9(5) VALUE ZEROS.
           05  WS-LINE-COUNT       PIC 9(3) VALUE ZEROS.
      *
       01  WS-WORK.
           05  WS-PROD-ID-DISP     PIC ZZZ9.
           05  WS-PRICE-DISP       PIC Z,ZZ9.99.
           05  WS-STOCK-DISP       PIC ZZ,ZZ9.
           05  WS-ONORD-DISP       PIC ZZ,ZZ9.
           05  WS-REORD-DISP       PIC ZZ,ZZ9.
           05  WS-SHORTAGE         PIC S9(7) VALUE ZEROS.
           05  WS-SHORTAGE-DISP    PIC SZ,ZZ9-.
      *
       01  WS-DATE                 PIC X(10) VALUE SPACES.
      *
      *  PRINT LINE LAYOUTS
       01  RL-HDR1.
           05  FILLER              PIC X(10) VALUE SPACES.
           05  FILLER              PIC X(45)
               VALUE 'NORTHWIND MAINFRAME APPLICATION'.
           05  FILLER              PIC X(20) VALUE SPACES.
           05  FILLER              PIC X(5)  VALUE 'PAGE '.
           05  RL-PAGE             PIC ZZZ9.
           05  FILLER              PIC X(49) VALUE SPACES.
      *
       01  RL-HDR2.
           05  FILLER              PIC X(35) VALUE SPACES.
           05  FILLER              PIC X(40)
               VALUE 'INVENTORY REORDER REQUIREMENTS REPORT'.
           05  FILLER              PIC X(8)  VALUE '  DATE: '.
           05  RL-DATE             PIC X(10).
           05  FILLER              PIC X(40) VALUE SPACES.
      *
       01  RL-HDR3.
           05  FILLER              PIC X(133)
               VALUE '  PROD-ID  PRODUCT-NAME                      X
      SUPPLIER                    PRICE   IN-STCK ON-ORD  REORD  SHRTGE'.
      *
       01  RL-HDR4.
           05  FILLER              PIC X(133)
               VALUE '  -------  --------X
-----------------------------  -----X
----------------------------  ------  -------  ------  -----  ------'.
      *
       01  RL-DETAIL.
           05  FILLER              PIC X(2)  VALUE SPACES.
           05  RL-PROD-ID          PIC ZZZ9.
           05  FILLER              PIC X(2)  VALUE SPACES.
           05  RL-PROD-NAME        PIC X(30).
           05  FILLER              PIC X(2)  VALUE SPACES.
           05  RL-SUPP-NAME        PIC X(30).
           05  FILLER              PIC X(2)  VALUE SPACES.
           05  RL-PRICE            PIC Z,ZZ9.99.
           05  FILLER              PIC X(2)  VALUE SPACES.
           05  RL-IN-STOCK         PIC ZZ,ZZ9.
           05  FILLER              PIC X(2)  VALUE SPACES.
           05  RL-ON-ORDER         PIC ZZ,ZZ9.
           05  FILLER              PIC X(2)  VALUE SPACES.
           05  RL-REORD-LVL        PIC ZZ,ZZ9.
           05  FILLER              PIC X(2)  VALUE SPACES.
           05  RL-SHORTAGE         PIC SZ,ZZ9-.
           05  FILLER              PIC X(18) VALUE SPACES.
      *
       01  RL-TOTAL.
           05  FILLER              PIC X(50) VALUE SPACES.
           05  FILLER              PIC X(25)
               VALUE 'TOTAL ITEMS TO REORDER: '.
           05  RL-TOT-COUNT        PIC ZZZ,ZZ9.
           05  FILLER              PIC X(51) VALUE SPACES.
      *
       PROCEDURE DIVISION.
      *================================================================*
      *  0000-MAIN                                                     *
      *================================================================*
       0000-MAIN.
           PERFORM 1000-INIT
           PERFORM 2000-PROCESS-LOOP
             UNTIL WS-EOF
           PERFORM 9000-TERMINATION
           STOP RUN.
      *
      *================================================================*
      *  1000-INIT                                                     *
      *================================================================*
       1000-INIT.
           OPEN INPUT  PRODMAST
           OPEN INPUT  SUPPLIE
           OPEN OUTPUT RPTOUT
           MOVE 55 TO WS-LINES-PER-PAGE
           MOVE 0  TO WS-LINE-COUNT
           ACCEPT WS-DATE FROM DATE YYYYMMDD
      *
           PERFORM 1100-PRINT-HEADERS
      *
           PERFORM 2100-READ-PROD.
      *
       1100-PRINT-HEADERS.
           ADD 1 TO WS-PAGE-COUNT
           MOVE WS-PAGE-COUNT   TO RL-PAGE  IN RL-HDR1
           MOVE WS-DATE         TO RL-DATE  IN RL-HDR2
           MOVE RL-HDR1         TO RPTOUT-RECORD
           WRITE RPTOUT-RECORD AFTER ADVANCING PAGE
           MOVE RL-HDR2         TO RPTOUT-RECORD
           WRITE RPTOUT-RECORD AFTER ADVANCING 1
           MOVE SPACES          TO RPTOUT-RECORD
           WRITE RPTOUT-RECORD AFTER ADVANCING 1
           MOVE RL-HDR3         TO RPTOUT-RECORD
           WRITE RPTOUT-RECORD AFTER ADVANCING 1
           MOVE RL-HDR4         TO RPTOUT-RECORD
           WRITE RPTOUT-RECORD AFTER ADVANCING 1
           MOVE 5 TO WS-LINE-COUNT.
      *
      *================================================================*
      *  2000-PROCESS-LOOP                                             *
      *================================================================*
       2000-PROCESS-LOOP.
           IF PM-DISCONTINUED = 'N' AND
              PM-UNITS-IN-STOCK <= PM-REORDER-LEVEL
             PERFORM 2200-LOOKUP-SUPPLIER
             PERFORM 2300-PRINT-DETAIL
             ADD 1 TO WS-REORDER-COUNT
           END-IF
           PERFORM 2100-READ-PROD.
      *
       2100-READ-PROD.
           READ PRODMAST
           AT END MOVE 'Y' TO WS-EOF-FLAG
           NOT AT END ADD 1 TO WS-PROD-READ
           END-READ.
      *
       2200-LOOKUP-SUPPLIER.
           MOVE PM-SUPP-ID    TO SP-SUPP-ID
           READ SUPPLIE
             INVALID KEY
               MOVE 'SUPPLIER NOT FOUND          ' TO SP-COMPANY-NAME
           END-READ.
      *
       2300-PRINT-DETAIL.
           IF WS-LINE-COUNT >= WS-LINES-PER-PAGE
             PERFORM 1100-PRINT-HEADERS
           END-IF
           MOVE PM-PROD-ID        TO RL-PROD-ID    IN RL-DETAIL
           MOVE PM-PROD-NAME(1:30) TO RL-PROD-NAME IN RL-DETAIL
           MOVE SP-COMPANY-NAME(1:30) TO RL-SUPP-NAME IN RL-DETAIL
           MOVE PM-UNIT-PRICE     TO RL-PRICE      IN RL-DETAIL
           MOVE PM-UNITS-IN-STOCK TO RL-IN-STOCK   IN RL-DETAIL
           MOVE PM-UNITS-ON-ORDER TO RL-ON-ORDER   IN RL-DETAIL
           MOVE PM-REORDER-LEVEL  TO RL-REORD-LVL  IN RL-DETAIL
           COMPUTE WS-SHORTAGE =
             PM-REORDER-LEVEL - PM-UNITS-IN-STOCK - PM-UNITS-ON-ORDER
           MOVE WS-SHORTAGE       TO RL-SHORTAGE   IN RL-DETAIL
           MOVE RL-DETAIL         TO RPTOUT-RECORD
           WRITE RPTOUT-RECORD AFTER ADVANCING 1
           ADD 1 TO WS-LINE-COUNT.
      *
      *================================================================*
      *  9000-TERMINATION                                              *
      *================================================================*
       9000-TERMINATION.
           MOVE SPACES          TO RPTOUT-RECORD
           WRITE RPTOUT-RECORD AFTER ADVANCING 2
           MOVE WS-REORDER-COUNT TO RL-TOT-COUNT IN RL-TOTAL
           MOVE RL-TOTAL        TO RPTOUT-RECORD
           WRITE RPTOUT-RECORD AFTER ADVANCING 1
           CLOSE PRODMAST
           CLOSE SUPPLIE
           CLOSE RPTOUT
           DISPLAY 'NWRPINV0: PRODUCTS READ='     WS-PROD-READ
           DISPLAY 'NWRPINV0: REORDER ITEMS='     WS-REORDER-COUNT
           STOP RUN.
      *
       END PROGRAM NWRPINV0.
