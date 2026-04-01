      *----------------------------------------------------------------*
      * NWCPCUST - NORTHWIND CUSTOMER MASTER COPYBOOK                 *
      * FILE:  NWMVS.VSAM.CUSTMAST                                   *
      * RECL:  280 BYTES, FIXED                                       *
      * KEY:   CM-CUST-ID (5 BYTES, OFFSET 0)                       *
      * AIX:   CM-COMPANY-NAME (40 BYTES, OFFSET 5) - BYNAME PATH   *
      *----------------------------------------------------------------*
       01  CUSTOMER-MASTER-RECORD.
           05  CM-CUST-ID            PIC X(5).
           05  CM-COMPANY-NAME       PIC X(40).
           05  CM-CONTACT-NAME       PIC X(30).
           05  CM-CONTACT-TITLE      PIC X(30).
           05  CM-ADDRESS            PIC X(60).
           05  CM-CITY               PIC X(15).
           05  CM-REGION             PIC X(15).
           05  CM-POSTAL-CODE        PIC X(10).
           05  CM-COUNTRY            PIC X(15).
           05  CM-PHONE              PIC X(24).
           05  CM-FAX                PIC X(24).
           05  CM-LAST-UPDATE        PIC 9(8) COMP-3.
           05  CM-FILLER             PIC X(4).
      *                                                               *
      *  RECORD LENGTH VERIFICATION:                                  *
      *  5+40+30+30+60+15+15+10+15+24+24+4(packed)+4 = 276           *
      *  + 4 FILLER = 280 BYTES                                       *
      *----------------------------------------------------------------*
