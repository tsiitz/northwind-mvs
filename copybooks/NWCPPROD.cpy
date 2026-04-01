      *----------------------------------------------------------------*
      * NWCPPROD - NORTHWIND PRODUCT MASTER COPYBOOK                 *
      * FILE:  NWMVS.VSAM.PRODMAST                                   *
      * RECL:  106 BYTES, FIXED                                       *
      * KEY:   PM-PROD-ID PACKED (3 BYTES, OFFSET 0)                 *
      * AIX:   PM-CAT-ID PACKED (2 BYTES, OFFSET 6) - BYCAT PATH    *
      *----------------------------------------------------------------*
       01  PRODUCT-MASTER-RECORD.
           05  PM-PROD-ID            PIC 9(4) COMP-3.
           05  PM-PROD-NAME          PIC X(40).
           05  PM-SUPP-ID            PIC 9(4) COMP-3.
           05  PM-CAT-ID             PIC 9(2) COMP-3.
           05  PM-QTY-PER-UNIT       PIC X(20).
           05  PM-UNIT-PRICE         PIC 9(7)V99 COMP-3.
           05  PM-UNITS-IN-STOCK     PIC 9(5) COMP-3.
           05  PM-UNITS-ON-ORDER     PIC 9(5) COMP-3.
           05  PM-REORDER-LEVEL      PIC 9(5) COMP-3.
           05  PM-DISCONTINUED       PIC X(1).
               88  PM-ACTIVE         VALUE 'N'.
               88  PM-DISC           VALUE 'Y'.
           05  PM-FILLER             PIC X(5).
