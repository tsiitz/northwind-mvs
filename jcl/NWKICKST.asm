*================================================================*
*  NORTHWIND MVS - KICKS PROGRAM/TRANSACTION TABLE DEFINITIONS  *
*  FILE: NWKICKST.asm                                           *
*  ASSEMBLE WITH KICKS TABLE ASSEMBLY JCL                       *
*  THEN COLD-START KICKS TO ACTIVATE NEW ENTRIES                *
*================================================================*
*
*  KICKS PCT - PROGRAM CONTROL TABLE                            *
*  MAPS 4-CHARACTER TRANSID -> PROGRAM NAME                     *
*
NWPCT    DFHPCT TYPE=INITIAL
*
*  MAIN MENU
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NWND,                                    X
               PROGRAM=NWMAIN00
*
*  CUSTOMER FUNCTIONS
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NCUI,                                    X
               PROGRAM=NWCUI000
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NCUM,                                    X
               PROGRAM=NWCUM000
*
*  ORDER FUNCTIONS
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NOUI,                                    X
               PROGRAM=NWOUI000
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NOEM,                                    X
               PROGRAM=NWOEM000
*
*  PRODUCT FUNCTIONS
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NPUI,                                    X
               PROGRAM=NWPUI000
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NPUM,                                    X
               PROGRAM=NWPUM000
*
*  EMPLOYEE FUNCTIONS
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NEUI,                                    X
               PROGRAM=NWEUI000
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NEUM,                                    X
               PROGRAM=NWEUM000
*
*  SUPPLIER FUNCTIONS
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NSUI,                                    X
               PROGRAM=NWSUI000
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NSUM,                                    X
               PROGRAM=NWSUM000
*
*  CATEGORY MAINTENANCE
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NCAM,                                    X
               PROGRAM=NWCAM000
*
*  HELP AND ERROR
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NHLP,                                    X
               PROGRAM=NWHLP000
         DFHPCT TYPE=ENTRY,                                     X
               TRANSID=NWER,                                    X
               PROGRAM=NWERR000
*
         DFHPCT TYPE=FINAL
*
*================================================================*
*  KICKS PPT - PROCESSING PROGRAM TABLE                         *
*  MAPS PROGRAM NAME -> LOAD MODULE ATTRIBUTES                  *
*================================================================*
*
NWPPT    DFHPPT TYPE=INITIAL
*
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWMAIN00,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWCUI000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWCUM000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWOUI000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWOEM000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWPUI000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWPUM000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWEUI000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWEUM000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWSUI000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWSUM000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWCAM000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWHLP000,                                X
               PGMLANG=COBOL
         DFHPPT TYPE=ENTRY,                                     X
               PROGRAM=NWERR000,                                X
               PGMLANG=COBOL
*
         DFHPPT TYPE=FINAL
*
*================================================================*
*  KICKS FCT - FILE CONTROL TABLE                               *
*  MAPS DATASET NAME -> VSAM CLUSTER / PATH                     *
*================================================================*
*
NWFCT    DFHFCT TYPE=INITIAL
*
         DFHFCT TYPE=FILE,                                      X
               DATASET=CUSTMAST,                                X
               ACCMETH=VSAM,                                    X
               SERVREQ=(GET,PUT,ADD,DELETE,BROWSE),             X
               FILSTAT=(ENABLED,CLOSED),                        X
               DSNAME=NWMVS.VSAM.CUSTMAST
*
         DFHFCT TYPE=FILE,                                      X
               DATASET=CUSTBYNM,                                X
               ACCMETH=VSAM,                                    X
               SERVREQ=(GET,BROWSE),                            X
               FILSTAT=(ENABLED,CLOSED),                        X
               DSNAME=NWMVS.PATH.CUST.BYNAME
*
         DFHFCT TYPE=FILE,                                      X
               DATASET=ORDRMAST,                                X
               ACCMETH=VSAM,                                    X
               SERVREQ=(GET,PUT,ADD,DELETE,BROWSE),             X
               FILSTAT=(ENABLED,CLOSED),                        X
               DSNAME=NWMVS.VSAM.ORDRMAST
*
         DFHFCT TYPE=FILE,                                      X
               DATASET=ORDRBCUS,                                X
               ACCMETH=VSAM,                                    X
               SERVREQ=(GET,BROWSE),                            X
               FILSTAT=(ENABLED,CLOSED),                        X
               DSNAME=NWMVS.PATH.ORDR.BYCUST
*
         DFHFCT TYPE=FILE,                                      X
               DATASET=ORDRDETL,                                X
               ACCMETH=VSAM,                                    X
               SERVREQ=(GET,PUT,ADD,DELETE,BROWSE),             X
               FILSTAT=(ENABLED,CLOSED),                        X
               DSNAME=NWMVS.VSAM.ORDRDETL
*
         DFHFCT TYPE=FILE,                                      X
               DATASET=PRODMAST,                                X
               ACCMETH=VSAM,                                    X
               SERVREQ=(GET,PUT,ADD,DELETE,BROWSE),             X
               FILSTAT=(ENABLED,CLOSED),                        X
               DSNAME=NWMVS.VSAM.PRODMAST
*
         DFHFCT TYPE=FILE,                                      X
               DATASET=PRODBCAT,                                X
               ACCMETH=VSAM,                                    X
               SERVREQ=(GET,BROWSE),                            X
               FILSTAT=(ENABLED,CLOSED),                        X
               DSNAME=NWMVS.PATH.PROD.BYCAT
*
         DFHFCT TYPE=FILE,                                      X
               DATASET=EMPLYEE,                                 X
               ACCMETH=VSAM,                                    X
               SERVREQ=(GET,PUT,ADD,DELETE,BROWSE),             X
               FILSTAT=(ENABLED,CLOSED),                        X
               DSNAME=NWMVS.VSAM.EMPLYEE
*
         DFHFCT TYPE=FILE,                                      X
               DATASET=SUPPLIE,                                 X
               ACCMETH=VSAM,                                    X
               SERVREQ=(GET,PUT,ADD,DELETE,BROWSE),             X
               FILSTAT=(ENABLED,CLOSED),                        X
               DSNAME=NWMVS.VSAM.SUPPLIE
*
         DFHFCT TYPE=FILE,                                      X
               DATASET=CATEGRY,                                 X
               ACCMETH=VSAM,                                    X
               SERVREQ=(GET,PUT,ADD,DELETE,BROWSE),             X
               FILSTAT=(ENABLED,CLOSED),                        X
               DSNAME=NWMVS.VSAM.CATEGRY
*
         DFHFCT TYPE=FILE,                                      X
               DATASET=SHIPPER,                                 X
               ACCMETH=VSAM,                                    X
               SERVREQ=(GET,BROWSE),                            X
               FILSTAT=(ENABLED,CLOSED),                        X
               DSNAME=NWMVS.VSAM.SHIPPER
*
         DFHFCT TYPE=FINAL
         END
