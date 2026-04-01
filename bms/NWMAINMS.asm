         TITLE 'NORTHWIND MAINFRAME - BMS MAPSETS'
*----------------------------------------------------------------*
* NWMAINMS - NORTHWIND MAIN MENU MAPSET                         *
* ASSEMBLER SOURCE FOR MVS TK4- KICKS BMS                       *
* ASSEMBLE WITH: KICKS BMSMAP UTILITY OR HLASM                  *
*----------------------------------------------------------------*
NWMAINMS DFHMSD TYPE=&SYSPARM,                                  X
               LANG=COBOL,                                       X
               MODE=INOUT,                                       X
               TERM=3270,                                        X
               CTRL=FREEKB,                                      X
               STORAGE=AUTO,                                     X
               TIOAPFX=YES
*----------------------------------------------------------------*
* MAIN MENU MAP - NWMAINM                                       *
*----------------------------------------------------------------*
NWMAINM  DFHMDI SIZE=(24,80),LINE=1,COLUMN=1
*  ROW 1 - TITLE
         DFHMDF POS=(1,1),ATTRB=(ASKIP,BRT),LENGTH=8,           X
               INITIAL='NW-MAIN '
         DFHMDF POS=(1,10),ATTRB=(ASKIP,BRT),LENGTH=38,         X
               INITIAL='NORTHWIND MAINFRAME APPLICATION SYSTEM'
MMDATE   DFHMDF POS=(1,55),ATTRB=(ASKIP,NORM),LENGTH=10
*  ROW 2 - SUBTITLE
         DFHMDF POS=(2,1),ATTRB=(ASKIP,NORM),LENGTH=8,          X
               INITIAL='NWND    '
         DFHMDF POS=(2,10),ATTRB=(ASKIP,NORM),LENGTH=30,        X
               INITIAL='MAIN MENU'
MMTIME   DFHMDF POS=(2,55),ATTRB=(ASKIP,NORM),LENGTH=8
*  ROW 3 - SEPARATOR
         DFHMDF POS=(3,1),ATTRB=(ASKIP,NORM),LENGTH=79,         X
               INITIAL='-------------------------------------------X
--------------------------------------'
*  ROW 5 - HEADING
         DFHMDF POS=(5,5),ATTRB=(ASKIP,BRT),LENGTH=40,          X
               INITIAL='NORTHWIND DATABASE SYSTEM - MAIN MENU'
         DFHMDF POS=(6,5),ATTRB=(ASKIP,NORM),LENGTH=40,         X
               INITIAL='======================================'
*  ROW 8 - CUSTOMER SECTION
         DFHMDF POS=(8,5),ATTRB=(ASKIP,BRT),LENGTH=20,          X
               INITIAL='CUSTOMER FUNCTIONS:'
         DFHMDF POS=(9,5),ATTRB=(ASKIP,NORM),LENGTH=40,         X
               INITIAL='  1  CUSTOMER INQUIRY          (NCUI)'
         DFHMDF POS=(10,5),ATTRB=(ASKIP,NORM),LENGTH=40,        X
               INITIAL='  2  CUSTOMER MAINTENANCE      (NCUM)'
*  ROW 12 - ORDER SECTION
         DFHMDF POS=(12,5),ATTRB=(ASKIP,BRT),LENGTH=20,         X
               INITIAL='ORDER FUNCTIONS:'
         DFHMDF POS=(13,5),ATTRB=(ASKIP,NORM),LENGTH=40,        X
               INITIAL='  3  ORDER INQUIRY             (NOUI)'
         DFHMDF POS=(14,5),ATTRB=(ASKIP,NORM),LENGTH=40,        X
               INITIAL='  4  NEW ORDER ENTRY           (NOEM)'
*  ROW 16 - PRODUCT SECTION
         DFHMDF POS=(16,5),ATTRB=(ASKIP,BRT),LENGTH=25,         X
               INITIAL='PRODUCT/INVENTORY FUNCTIONS:'
         DFHMDF POS=(17,5),ATTRB=(ASKIP,NORM),LENGTH=40,        X
               INITIAL='  5  PRODUCT CATALOG INQUIRY   (NPUI)'
         DFHMDF POS=(18,5),ATTRB=(ASKIP,NORM),LENGTH=40,        X
               INITIAL='  6  PRODUCT MAINTENANCE       (NPUM)'
*  ROW 20 - OPTION ENTRY
         DFHMDF POS=(20,5),ATTRB=(ASKIP,NORM),LENGTH=18,        X
               INITIAL='  SELECT OPTION:  '
MMOPT    DFHMDF POS=(20,23),ATTRB=(UNPROT,NUM,IC),LENGTH=2,     X
               INITIAL='  '
         DFHMDF POS=(20,26),ATTRB=ASKIP,LENGTH=1,INITIAL=' '
*  ROW 22 - MESSAGE AREA
         DFHMDF POS=(22,1),ATTRB=(ASKIP,NORM),LENGTH=6,         X
               INITIAL='MSG:  '
MMMSG    DFHMDF POS=(22,7),ATTRB=(ASKIP,BRT),LENGTH=72
*  ROW 23-24 - PF KEY LEGEND
         DFHMDF POS=(23,1),ATTRB=(ASKIP,NORM),LENGTH=79,        X
               INITIAL='-------------------------------------------X
--------------------------------------'
         DFHMDF POS=(24,1),ATTRB=(ASKIP,NORM),LENGTH=60,        X
               INITIAL='PF1=HELP  PF3=EXIT  PF12=CANCEL'
         DFHMSD TYPE=FINAL
         END
*----------------------------------------------------------------*
* NWCUIMS - CUSTOMER INQUIRY MAPSET                             *
*----------------------------------------------------------------*
NWCUIMS  DFHMSD TYPE=&SYSPARM,                                  X
               LANG=COBOL,                                       X
               MODE=INOUT,                                       X
               TERM=3270,                                        X
               CTRL=FREEKB,                                      X
               STORAGE=AUTO,                                     X
               TIOAPFX=YES
NWCUIMAP DFHMDI SIZE=(24,80),LINE=1,COLUMN=1
*  ROW 1 - TITLE
         DFHMDF POS=(1,1),ATTRB=(ASKIP,BRT),LENGTH=8,           X
               INITIAL='NW-NCUI '
         DFHMDF POS=(1,10),ATTRB=(ASKIP,BRT),LENGTH=35,        X
               INITIAL='NORTHWIND - CUSTOMER INQUIRY'
CUDATE   DFHMDF POS=(1,55),ATTRB=(ASKIP,NORM),LENGTH=10
         DFHMDF POS=(2,10),ATTRB=(ASKIP,NORM),LENGTH=35,        X
               INITIAL='CUSTOMER MASTER FILE DISPLAY'
CUTIME   DFHMDF POS=(2,55),ATTRB=(ASKIP,NORM),LENGTH=8
         DFHMDF POS=(3,1),ATTRB=(ASKIP,NORM),LENGTH=79,         X
               INITIAL='-------------------------------------------X
--------------------------------------'
*  SEARCH AREA ROW 5
         DFHMDF POS=(5,3),ATTRB=(ASKIP,NORM),LENGTH=15,         X
               INITIAL='SEARCH BY ID:  '
CUSCHID  DFHMDF POS=(5,19),ATTRB=(UNPROT,IC),LENGTH=5,          X
               INITIAL='     '
         DFHMDF POS=(5,25),ATTRB=ASKIP,LENGTH=1,INITIAL=' '
         DFHMDF POS=(5,27),ATTRB=(ASKIP,NORM),LENGTH=8,         X
               INITIAL='OR NAME:'
CUSCHNAM DFHMDF POS=(5,36),ATTRB=UNPROT,LENGTH=30,              X
               INITIAL='                              '
         DFHMDF POS=(5,67),ATTRB=ASKIP,LENGTH=1,INITIAL=' '
*  DATA DISPLAY ROWS 7-17
         DFHMDF POS=(7,3),ATTRB=(ASKIP,NORM),LENGTH=15,         X
               INITIAL='CUSTOMER ID   :'
CUCUSTID DFHMDF POS=(7,19),ATTRB=(ASKIP,BRT),LENGTH=5
         DFHMDF POS=(8,3),ATTRB=(ASKIP,NORM),LENGTH=15,         X
               INITIAL='COMPANY NAME  :'
CUCOMPNM DFHMDF POS=(8,19),ATTRB=(ASKIP,NORM),LENGTH=40
         DFHMDF POS=(9,3),ATTRB=(ASKIP,NORM),LENGTH=15,         X
               INITIAL='CONTACT       :'
CUCONTCT DFHMDF POS=(9,19),ATTRB=(ASKIP,NORM),LENGTH=30
         DFHMDF POS=(9,51),ATTRB=(ASKIP,NORM),LENGTH=7,         X
               INITIAL='TITLE: '
CUTITLE  DFHMDF POS=(9,58),ATTRB=(ASKIP,NORM),LENGTH=20
         DFHMDF POS=(10,3),ATTRB=(ASKIP,NORM),LENGTH=15,        X
               INITIAL='ADDRESS       :'
CUADDR   DFHMDF POS=(10,19),ATTRB=(ASKIP,NORM),LENGTH=55
         DFHMDF POS=(11,3),ATTRB=(ASKIP,NORM),LENGTH=15,        X
               INITIAL='CITY          :'
CUCITY   DFHMDF POS=(11,19),ATTRB=(ASKIP,NORM),LENGTH=15
         DFHMDF POS=(11,36),ATTRB=(ASKIP,NORM),LENGTH=8,        X
               INITIAL='REGION: '
CUREGION DFHMDF POS=(11,44),ATTRB=(ASKIP,NORM),LENGTH=15
         DFHMDF POS=(12,3),ATTRB=(ASKIP,NORM),LENGTH=15,        X
               INITIAL='POSTAL CODE   :'
CUPOSTCD DFHMDF POS=(12,19),ATTRB=(ASKIP,NORM),LENGTH=10
         DFHMDF POS=(12,31),ATTRB=(ASKIP,NORM),LENGTH=9,        X
               INITIAL='COUNTRY: '
CUCOUNTY DFHMDF POS=(12,40),ATTRB=(ASKIP,NORM),LENGTH=15
         DFHMDF POS=(13,3),ATTRB=(ASKIP,NORM),LENGTH=15,        X
               INITIAL='PHONE         :'
CUPHONE  DFHMDF POS=(13,19),ATTRB=(ASKIP,NORM),LENGTH=24
         DFHMDF POS=(14,3),ATTRB=(ASKIP,NORM),LENGTH=15,        X
               INITIAL='FAX           :'
CUFAX    DFHMDF POS=(14,19),ATTRB=(ASKIP,NORM),LENGTH=24
         DFHMDF POS=(16,3),ATTRB=(ASKIP,NORM),LENGTH=17,        X
               INITIAL='ORDERS ON FILE: '
CUORDCNT DFHMDF POS=(16,20),ATTRB=(ASKIP,BRT),LENGTH=5
         DFHMDF POS=(16,27),ATTRB=(ASKIP,NORM),LENGTH=17,       X
               INITIAL='LAST ORDER DATE:'
CULSTORD DFHMDF POS=(16,45),ATTRB=(ASKIP,NORM),LENGTH=10
*  MESSAGE ROW 22
         DFHMDF POS=(22,1),ATTRB=(ASKIP,NORM),LENGTH=6,         X
               INITIAL='MSG:  '
CUMSG    DFHMDF POS=(22,7),ATTRB=(ASKIP,BRT),LENGTH=72
*  PF KEY LEGEND ROWS 23-24
         DFHMDF POS=(23,1),ATTRB=(ASKIP,NORM),LENGTH=79,        X
               INITIAL='-------------------------------------------X
--------------------------------------'
         DFHMDF POS=(24,1),ATTRB=(ASKIP,NORM),LENGTH=70,        X
               INITIAL='PF1=HELP  PF3=EXIT  PF5=ORDERS  PF7=PREVX
  PF8=NEXT  PF12=CANCEL'
         DFHMSD TYPE=FINAL
         END
