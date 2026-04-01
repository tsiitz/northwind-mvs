      *----------------------------------------------------------------*
      * NWCPORDR - NORTHWIND ORDER MASTER COPYBOOK                   *
      * FILE:  NWMVS.VSAM.ORDRMAST                                   *
      * RECL:  220 BYTES, FIXED                                       *
      * KEY:   OM-ORDER-ID PACKED (4 BYTES, OFFSET 0)                *
      * AIX:   OM-CUST-ID (5 BYTES, OFFSET 4) - BYCUST PATH         *
      *----------------------------------------------------------------*
       01  ORDER-MASTER-RECORD.
           05  OM-ORDER-ID           PIC 9(6) COMP-3.
           05  OM-CUST-ID            PIC X(5).
           05  OM-EMP-ID             PIC 9(4) COMP-3.
           05  OM-ORDER-DATE         PIC 9(8) COMP-3.
           05  OM-REQD-DATE          PIC 9(8) COMP-3.
           05  OM-SHIP-DATE          PIC 9(8) COMP-3.
           05  OM-SHIP-VIA           PIC 9(2) COMP-3.
           05  OM-FREIGHT            PIC 9(7)V99 COMP-3.
           05  OM-SHIP-NAME          PIC X(40).
           05  OM-SHIP-ADDR          PIC X(60).
           05  OM-SHIP-CITY          PIC X(15).
           05  OM-SHIP-REGION        PIC X(15).
           05  OM-SHIP-POST          PIC X(10).
           05  OM-SHIP-COUNTRY       PIC X(15).
           05  OM-STATUS             PIC X(1).
               88  OM-OPEN           VALUE 'O'.
               88  OM-PICKED         VALUE 'P'.
               88  OM-SHIPPED        VALUE 'S'.
               88  OM-CANCELLED      VALUE 'C'.
           05  OM-FILLER             PIC X(3).
      *----------------------------------------------------------------*
      * NWCPDTL - NORTHWIND ORDER DETAIL COPYBOOK                    *
      * FILE:  NWMVS.VSAM.ORDRDETL                                   *
      * RECL:  30 BYTES, FIXED                                        *
      * KEY:   OD-ORDER-ID + OD-SEQ-NO (6 BYTES, OFFSET 0)           *
      *----------------------------------------------------------------*
       01  ORDER-DETAIL-RECORD.
           05  OD-ORDER-ID           PIC 9(6) COMP-3.
           05  OD-SEQ-NO             PIC 9(2) COMP-3.
           05  OD-PROD-ID            PIC 9(4) COMP-3.
           05  OD-UNIT-PRICE         PIC 9(7)V99 COMP-3.
           05  OD-QUANTITY           PIC 9(5) COMP-3.
           05  OD-DISCOUNT           PIC V9(4) COMP-3.
           05  OD-FILLER             PIC X(4).
