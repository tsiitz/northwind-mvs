//NWDEFVSM JOB (NWMVS),'DEFINE VSAM FILES',
//         CLASS=A,MSGCLASS=X,MSGLEVEL=(1,1),
//         NOTIFY=&SYSUID
//*-------------------------------------------------------------------*
//*  NORTHWIND MVS - DEFINE ALL VSAM CLUSTERS AND ALTERNATE INDEXES   *
//*  RUN ONCE BEFORE ANY OTHER JOB                                    *
//*-------------------------------------------------------------------*
//DEFVSAM  EXEC PGM=IDCAMS
//SYSPRINT DD SYSOUT=*
//SYSIN    DD *
 /***************************************************************/
 /*  STEP 1: DELETE OLD CLUSTERS IF THEY EXIST (IGNORE ERRORS)  */
 /***************************************************************/
  DELETE NWMVS.VSAM.CUSTMAST CLUSTER PURGE
  IF LASTCC = 0 OR LASTCC = 8 THEN DO

  DELETE NWMVS.VSAM.ORDRMAST CLUSTER PURGE
  DELETE NWMVS.VSAM.ORDRDETL CLUSTER PURGE
  DELETE NWMVS.VSAM.PRODMAST CLUSTER PURGE
  DELETE NWMVS.VSAM.EMPLYEE  CLUSTER PURGE
  DELETE NWMVS.VSAM.SUPPLIE  CLUSTER PURGE
  DELETE NWMVS.VSAM.CATEGRY  CLUSTER PURGE
  DELETE NWMVS.VSAM.SHIPPER  CLUSTER PURGE

 /***************************************************************/
 /*  STEP 2: DEFINE CUSTMAST - KEY=CUSTID(5), RECL=280          */
 /***************************************************************/
  DEFINE CLUSTER (                               -
    NAME(NWMVS.VSAM.CUSTMAST)                   -
    RECORDS(500 100)                             -
    RECORDSIZE(280 280)                          -
    KEYS(5 0)                                    -
    INDEXED KSDS REUSE                           -
    SHAREOPTIONS(2 3))                           -
  DATA   (NAME(NWMVS.VSAM.CUSTMAST.DATA)        -
    CONTROLINTERVALSIZE(4096))                   -
  INDEX  (NAME(NWMVS.VSAM.CUSTMAST.INDEX))

 /***************************************************************/
 /*  STEP 3: DEFINE ORDRMAST - KEY=ORDERID PACKED(4), RECL=220  */
 /*  NOTE: PACKED 9(6) = 4 bytes, starts at offset 0            */
 /***************************************************************/
  DEFINE CLUSTER (                               -
    NAME(NWMVS.VSAM.ORDRMAST)                   -
    RECORDS(1000 200)                            -
    RECORDSIZE(220 220)                          -
    KEYS(4 0)                                    -
    INDEXED KSDS REUSE                           -
    SHAREOPTIONS(2 3))                           -
  DATA   (NAME(NWMVS.VSAM.ORDRMAST.DATA)        -
    CONTROLINTERVALSIZE(4096))                   -
  INDEX  (NAME(NWMVS.VSAM.ORDRMAST.INDEX))

 /***************************************************************/
 /*  STEP 4: DEFINE ORDRDETL - COMPOSITE KEY(8) = ORDERID+SEQ  */
 /*  PACKED 9(6) ORDER-ID (4 bytes) + PACKED 9(2) SEQ (2 bytes)*/
 /***************************************************************/
  DEFINE CLUSTER (                               -
    NAME(NWMVS.VSAM.ORDRDETL)                   -
    RECORDS(3000 500)                            -
    RECORDSIZE(30 30)                            -
    KEYS(6 0)                                    -
    INDEXED KSDS REUSE                           -
    SHAREOPTIONS(2 3))                           -
  DATA   (NAME(NWMVS.VSAM.ORDRDETL.DATA)        -
    CONTROLINTERVALSIZE(4096))                   -
  INDEX  (NAME(NWMVS.VSAM.ORDRDETL.INDEX))

 /***************************************************************/
 /*  STEP 5: DEFINE PRODMAST - KEY=PRODID PACKED(3), RECL=106   */
 /***************************************************************/
  DEFINE CLUSTER (                               -
    NAME(NWMVS.VSAM.PRODMAST)                   -
    RECORDS(200 50)                              -
    RECORDSIZE(106 106)                          -
    KEYS(3 0)                                    -
    INDEXED KSDS REUSE                           -
    SHAREOPTIONS(2 3))                           -
  DATA   (NAME(NWMVS.VSAM.PRODMAST.DATA)        -
    CONTROLINTERVALSIZE(4096))                   -
  INDEX  (NAME(NWMVS.VSAM.PRODMAST.INDEX))

 /***************************************************************/
 /*  STEP 6: DEFINE EMPLYEE - KEY=EMPID PACKED(3), RECL=266     */
 /***************************************************************/
  DEFINE CLUSTER (                               -
    NAME(NWMVS.VSAM.EMPLYEE)                     -
    RECORDS(100 20)                              -
    RECORDSIZE(266 266)                          -
    KEYS(3 0)                                    -
    INDEXED KSDS REUSE                           -
    SHAREOPTIONS(2 3))                           -
  DATA   (NAME(NWMVS.VSAM.EMPLYEE.DATA)         -
    CONTROLINTERVALSIZE(4096))                   -
  INDEX  (NAME(NWMVS.VSAM.EMPLYEE.INDEX))

 /***************************************************************/
 /*  STEP 7: DEFINE SUPPLIE - KEY=SUPPID PACKED(3), RECL=200    */
 /***************************************************************/
  DEFINE CLUSTER (                               -
    NAME(NWMVS.VSAM.SUPPLIE)                     -
    RECORDS(100 20)                              -
    RECORDSIZE(200 200)                          -
    KEYS(3 0)                                    -
    INDEXED KSDS REUSE                           -
    SHAREOPTIONS(2 3))                           -
  DATA   (NAME(NWMVS.VSAM.SUPPLIE.DATA)         -
    CONTROLINTERVALSIZE(4096))                   -
  INDEX  (NAME(NWMVS.VSAM.SUPPLIE.INDEX))

 /***************************************************************/
 /*  STEP 8: DEFINE CATEGRY - KEY=CATID PACKED(2), RECL=80      */
 /***************************************************************/
  DEFINE CLUSTER (                               -
    NAME(NWMVS.VSAM.CATEGRY)                     -
    RECORDS(50 10)                               -
    RECORDSIZE(80 80)                            -
    KEYS(2 0)                                    -
    INDEXED KSDS REUSE                           -
    SHAREOPTIONS(2 3))                           -
  DATA   (NAME(NWMVS.VSAM.CATEGRY.DATA)         -
    CONTROLINTERVALSIZE(4096))                   -
  INDEX  (NAME(NWMVS.VSAM.CATEGRY.INDEX))

 /***************************************************************/
 /*  STEP 9: DEFINE SHIPPER - KEY=SHIPID PACKED(2), RECL=60     */
 /***************************************************************/
  DEFINE CLUSTER (                               -
    NAME(NWMVS.VSAM.SHIPPER)                     -
    RECORDS(20 5)                                -
    RECORDSIZE(60 60)                            -
    KEYS(2 0)                                    -
    INDEXED KSDS REUSE                           -
    SHAREOPTIONS(2 3))                           -
  DATA   (NAME(NWMVS.VSAM.SHIPPER.DATA)         -
    CONTROLINTERVALSIZE(4096))                   -
  INDEX  (NAME(NWMVS.VSAM.SHIPPER.INDEX))

 /***************************************************************/
 /*  STEP 10: DEFINE ALTERNATE INDEX - CUSTMAST BY NAME         */
 /***************************************************************/
  DEFINE AIX (                                   -
    NAME(NWMVS.AIX.CUST.BYNAME)                 -
    RELATE(NWMVS.VSAM.CUSTMAST)                  -
    KEYS(40 5)                                   -
    RECORDSIZE(50 50)                            -
    NONUNIQUEKEY UPGRADE                         -
    SHAREOPTIONS(2 3))                           -
  DATA   (NAME(NWMVS.AIX.CUST.BYNAME.DATA))     -
  INDEX  (NAME(NWMVS.AIX.CUST.BYNAME.INDEX))

  DEFINE PATH (                                  -
    NAME(NWMVS.PATH.CUST.BYNAME)                -
    PATHENTRY(NWMVS.AIX.CUST.BYNAME)             -
    UPDATE)

 /***************************************************************/
 /*  STEP 11: DEFINE ALTERNATE INDEX - ORDRMAST BY CUSTID       */
 /***************************************************************/
  DEFINE AIX (                                   -
    NAME(NWMVS.AIX.ORDR.BYCUST)                 -
    RELATE(NWMVS.VSAM.ORDRMAST)                  -
    KEYS(5 4)                                    -
    RECORDSIZE(14 14)                            -
    NONUNIQUEKEY UPGRADE                         -
    SHAREOPTIONS(2 3))                           -
  DATA   (NAME(NWMVS.AIX.ORDR.BYCUST.DATA))     -
  INDEX  (NAME(NWMVS.AIX.ORDR.BYCUST.INDEX))

  DEFINE PATH (                                  -
    NAME(NWMVS.PATH.ORDR.BYCUST)                -
    PATHENTRY(NWMVS.AIX.ORDR.BYCUST)             -
    UPDATE)

 /***************************************************************/
 /*  STEP 12: DEFINE ALTERNATE INDEX - PRODMAST BY CATID        */
 /***************************************************************/
  DEFINE AIX (                                   -
    NAME(NWMVS.AIX.PROD.BYCAT)                  -
    RELATE(NWMVS.VSAM.PRODMAST)                  -
    KEYS(2 6)                                    -
    RECORDSIZE(10 10)                            -
    NONUNIQUEKEY UPGRADE                         -
    SHAREOPTIONS(2 3))                           -
  DATA   (NAME(NWMVS.AIX.PROD.BYCAT.DATA))      -
  INDEX  (NAME(NWMVS.AIX.PROD.BYCAT.INDEX))

  DEFINE PATH (                                  -
    NAME(NWMVS.PATH.PROD.BYCAT)                 -
    PATHENTRY(NWMVS.AIX.PROD.BYCAT)              -
    UPDATE)

  END
/*
//*-------------------------------------------------------------------*
//*  LIST ALL DEFINED CLUSTERS FOR VERIFICATION                       *
//*-------------------------------------------------------------------*
//LISTCAT  EXEC PGM=IDCAMS
//SYSPRINT DD SYSOUT=*
//SYSIN    DD *
  LISTCAT ENTRIES(NWMVS.*) ALL
/*
