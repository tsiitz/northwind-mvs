      *================================================================*
      * PROGRAM:  NWLDCUS0                                            *
      * SYSTEM:   NORTHWIND MVS MAINFRAME APPLICATION                 *
      * MODULE:   BATCH CUSTOMER MASTER VSAM LOADER                  *
      * JOB:      NWLDCUS                                             *
      * FUNCTION: READ CSV FLAT FILE (FROM ACCESS EXPORT)            *
      *           WRITE RECORDS TO NWMVS.VSAM.CUSTMAST               *
      * INPUT:    NWMVS.FLAT.CUSTOMERS   (FB, LRECL=280)             *
      * OUTPUT:   NWMVS.VSAM.CUSTMAST    (VSAM KSDS)                 *
      * SYSOUT:   LOAD STATISTICS AND ERROR REPORT                   *
      * RC=0:     ALL RECORDS LOADED SUCCESSFULLY                     *
      * RC=4:     SOME RECORDS SKIPPED (SEE SYSOUT)                  *
      * RC=8:     FATAL ERROR (VSAM OPEN FAILED OR MAJOR DATA ERROR) *
      *================================================================*
       IDENTIFICATION DIVISION.
       PROGRAM-ID.   NWLDCUS0.
       AUTHOR.       NORTHWIND MAINFRAME PROJECT.
       DATE-WRITTEN. 2025-01-01.
      *
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
      *
           SELECT CUSTFLAT ASSIGN TO CUSTFLAT
                           ORGANIZATION IS SEQUENTIAL
                           ACCESS MODE  IS SEQUENTIAL
                           FILE STATUS  IS WS-FLAT-STATUS.
      *
           SELECT CUSTMAST ASSIGN TO CUSTMAST
                           ORGANIZATION IS INDEXED
                           ACCESS MODE  IS RANDOM
                           RECORD KEY   IS CM-CUST-ID
                           FILE STATUS  IS WS-VSAM-STATUS.
      *
       DATA DIVISION.
       FILE SECTION.
      *
       FD  CUSTFLAT
           RECORDING MODE F
           BLOCK CONTAINS 0 RECORDS
           RECORD CONTAINS 280 CHARACTERS.
       01  CUSTFLAT-RECORD         PIC X(280).
      *
       FD  CUSTMAST
           RECORDING MODE F
           RECORD CONTAINS 280 CHARACTERS.
       01  CUSTOMER-MASTER-RECORD.
           05  CM-CUST-ID          PIC X(5).
           05  CM-COMPANY-NAME     PIC X(40).
           05  CM-CONTACT-NAME     PIC X(30).
           05  CM-CONTACT-TITLE    PIC X(30).
           05  CM-ADDRESS          PIC X(60).
           05  CM-CITY             PIC X(15).
           05  CM-REGION           PIC X(15).
           05  CM-POSTAL-CODE      PIC X(10).
           05  CM-COUNTRY          PIC X(15).
           05  CM-PHONE            PIC X(24).
           05  CM-FAX              PIC X(24).
           05  CM-LAST-UPDATE      PIC 9(8) COMP-3.
           05  CM-FILLER           PIC X(4).
      *
       WORKING-STORAGE SECTION.
      *
       01  WS-FILE-STATUSES.
           05  WS-FLAT-STATUS      PIC X(2)   VALUE SPACES.
           05  WS-VSAM-STATUS      PIC X(2)   VALUE SPACES.
      *
       01  WS-COUNTERS.
           05  WS-RECS-READ        PIC 9(7)   VALUE ZEROS.
           05  WS-RECS-WRITTEN     PIC 9(7)   VALUE ZEROS.
           05  WS-RECS-DUPED       PIC 9(7)   VALUE ZEROS.
           05  WS-RECS-ERRORS      PIC 9(7)   VALUE ZEROS.
      *
       01  WS-FLAGS.
           05  WS-EOF-FLAG         PIC X(1)   VALUE 'N'.
               88  WS-EOF           VALUE 'Y'.
           05  WS-ABORT-FLAG       PIC X(1)   VALUE 'N'.
               88  WS-ABORT         VALUE 'Y'.
      *
       01  WS-RETURN-CODE          PIC S9(4)  VALUE 0 COMP.
      *
       01  WS-PRINT-LINE           PIC X(133) VALUE SPACES.
      *
       01  WS-REPORT-HEADER.
           05  FILLER              PIC X(20)
                                   VALUE 'NWLDCUS0 - NORTHWIND'.
           05  FILLER              PIC X(30)
                                   VALUE ' CUSTOMER MASTER LOAD REPORT'.
           05  FILLER              PIC X(20) VALUE SPACES.
      *
       01  WS-LOAD-DATE            PIC X(10)  VALUE SPACES.
      *
       PROCEDURE DIVISION.
      *================================================================*
      *  0000-MAIN - CONTROL PARAGRAPH                                *
      *================================================================*
       0000-MAIN.
           PERFORM 1000-INIT
           IF NOT WS-ABORT
             PERFORM 2000-PROCESS-LOOP
               UNTIL WS-EOF OR WS-ABORT
           END-IF
           PERFORM 9000-TERMINATION
           MOVE WS-RETURN-CODE     TO RETURN-CODE
           STOP RUN.
      *
      *================================================================*
      *  1000-INIT - OPEN FILES AND PRINT HEADERS                     *
      *================================================================*
       1000-INIT.
           OPEN INPUT CUSTFLAT
           IF WS-FLAT-STATUS NOT = '00'
             DISPLAY 'NWLDCUS0 - FATAL: CANNOT OPEN CUSTFLAT '
                     'STATUS=' WS-FLAT-STATUS
             MOVE 'Y'  TO WS-ABORT-FLAG
             MOVE 8    TO WS-RETURN-CODE
             STOP RUN
           END-IF
      *
           OPEN OUTPUT CUSTMAST
           IF WS-VSAM-STATUS NOT = '00'
             DISPLAY 'NWLDCUS0 - FATAL: CANNOT OPEN CUSTMAST VSAM '
                     'STATUS=' WS-VSAM-STATUS
             MOVE 'Y'  TO WS-ABORT-FLAG
             MOVE 8    TO WS-RETURN-CODE
             STOP RUN
           END-IF
      *
           DISPLAY '================================================'
           DISPLAY ' NWLDCUS0 NORTHWIND CUSTOMER MASTER LOAD'
           DISPLAY ' LOADING: NWMVS.VSAM.CUSTMAST'
           DISPLAY '================================================'.
      *
      *================================================================*
      *  2000-PROCESS-LOOP - READ AND WRITE EACH RECORD               *
      *================================================================*
       2000-PROCESS-LOOP.
           PERFORM 2100-READ-FLAT
           IF NOT WS-EOF
             PERFORM 2200-VALIDATE-RECORD
             IF NOT WS-ABORT
               PERFORM 2300-WRITE-VSAM
             END-IF
           END-IF.
      *
       2100-READ-FLAT.
           READ CUSTFLAT INTO CUSTOMER-MASTER-RECORD
           AT END
             MOVE 'Y' TO WS-EOF-FLAG
           NOT AT END
             ADD 1 TO WS-RECS-READ
           END-READ
           IF WS-FLAT-STATUS NOT = '00' AND WS-FLAT-STATUS NOT = '10'
             DISPLAY 'NWLDCUS0 - READ ERROR STATUS=' WS-FLAT-STATUS
               ' ON RECORD ' WS-RECS-READ
             MOVE 8 TO WS-RETURN-CODE
             MOVE 'Y' TO WS-ABORT-FLAG
           END-IF.
      *
       2200-VALIDATE-RECORD.
      *    VALIDATE CUSTOMER ID IS NOT SPACES
           IF CM-CUST-ID = SPACES
             ADD 1 TO WS-RECS-ERRORS
             DISPLAY 'NWLDCUS0 - SKIP: BLANK CUSTID ON RECORD '
                     WS-RECS-READ
             MOVE 4 TO WS-RETURN-CODE
             PERFORM 2000-PROCESS-LOOP
           END-IF
      *    VALIDATE COMPANY NAME IS NOT SPACES
           IF CM-COMPANY-NAME = SPACES
             ADD 1 TO WS-RECS-ERRORS
             DISPLAY 'NWLDCUS0 - SKIP: BLANK COMPANY NM CUSTID='
                     CM-CUST-ID
             MOVE 4 TO WS-RETURN-CODE
             PERFORM 2000-PROCESS-LOOP
           END-IF.
      *
       2300-WRITE-VSAM.
           WRITE CUSTOMER-MASTER-RECORD
           EVALUATE WS-VSAM-STATUS
             WHEN '00'
               ADD 1 TO WS-RECS-WRITTEN
             WHEN '22'
      *         DUPLICATE KEY
               ADD 1 TO WS-RECS-DUPED
               DISPLAY 'NWLDCUS0 - DUP: CUSTID=' CM-CUST-ID
               MOVE 4 TO WS-RETURN-CODE
             WHEN OTHER
               DISPLAY 'NWLDCUS0 - VSAM WRITE ERROR '
                       'STATUS=' WS-VSAM-STATUS
                       ' CUSTID=' CM-CUST-ID
               MOVE 8    TO WS-RETURN-CODE
               MOVE 'Y'  TO WS-ABORT-FLAG
           END-EVALUATE.
      *
      *================================================================*
      *  9000-TERMINATION - CLOSE FILES AND PRINT STATS               *
      *================================================================*
       9000-TERMINATION.
           CLOSE CUSTFLAT
           CLOSE CUSTMAST
           DISPLAY '================================================'
           DISPLAY ' NWLDCUS0 LOAD STATISTICS'
           DISPLAY '  RECORDS READ    : ' WS-RECS-READ
           DISPLAY '  RECORDS WRITTEN : ' WS-RECS-WRITTEN
           DISPLAY '  DUPLICATES SKIP : ' WS-RECS-DUPED
           DISPLAY '  ERRORS SKIPPED  : ' WS-RECS-ERRORS
           DISPLAY '  RETURN CODE     : ' WS-RETURN-CODE
           DISPLAY '================================================'
           IF WS-RETURN-CODE = 0
             DISPLAY '  LOAD COMPLETED SUCCESSFULLY'
           ELSE
             DISPLAY '  LOAD COMPLETED WITH WARNINGS OR ERRORS'
           END-IF
           DISPLAY '================================================'.
      *
       END PROGRAM NWLDCUS0.
