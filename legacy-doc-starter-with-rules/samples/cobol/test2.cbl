       IDENTIFICATION DIVISION.
       PROGRAM-ID. ORDER-PROCESSOR.
       AUTHOR. CHATGPT.
       DATE-WRITTEN. 2025-08-19.

       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT ORDER-FILE ASSIGN TO "ORDERS.DAT"
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT CUST-FILE ASSIGN TO "CUSTOMERS.DAT"
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT REPORT-FILE ASSIGN TO "ORDER.REP"
               ORGANIZATION IS LINE SEQUENTIAL.

       DATA DIVISION.
       FILE SECTION.
       FD ORDER-FILE.
       01 ORDER-REC.
           05 ORDER-ID        PIC 9(5).
           05 ORDER-CUST      PIC X(10).
           05 ORDER-AMOUNT    PIC 9(7)V99.

       FD CUST-FILE.
       01 CUST-REC.
           05 CUST-ID         PIC X(10).
           05 CUST-NAME       PIC X(20).

       FD REPORT-FILE.
       01 REPORT-REC PIC X(80).

       WORKING-STORAGE SECTION.
       77 WS-EOF-ORDERS     PIC X VALUE "N".
       77 WS-EOF-CUSTS      PIC X VALUE "N".
       77 WS-TOTAL-ORDERS   PIC 9(7) VALUE 0.
       77 WS-LINE           PIC X(80).

       PROCEDURE DIVISION.
       MAIN-PARA.
           OPEN INPUT ORDER-FILE CUST-FILE
                OUTPUT REPORT-FILE
           PERFORM UNTIL WS-EOF-ORDERS = "Y"
               READ ORDER-FILE
                   AT END MOVE "Y" TO WS-EOF-ORDERS
                   NOT AT END
                       PERFORM PROCESS-ORDER
               END-READ
           END-PERFORM
           PERFORM GENERATE-REPORT
           CLOSE ORDER-FILE CUST-FILE REPORT-FILE
           STOP RUN.

       PROCESS-ORDER.
           IF ORDER-AMOUNT > 1000
               PERFORM APPLY-DISCOUNT
           END-IF
           ADD 1 TO WS-TOTAL-ORDERS.

       APPLY-DISCOUNT.
           COMPUTE ORDER-AMOUNT = ORDER-AMOUNT * 0.95.

       GENERATE-REPORT.
           MOVE "ORDER REPORT" TO WS-LINE
           WRITE REPORT-REC FROM WS-LINE
           PERFORM UNTIL WS-EOF-CUSTS = "Y"
               READ CUST-FILE
                   AT END MOVE "Y" TO WS-EOF-CUSTS
                   NOT AT END
                       PERFORM LIST-CUST-ORDERS
               END-READ
           END-PERFORM.

       LIST-CUST-ORDERS.
           STRING "Customer: " CUST-NAME DELIMITED BY SIZE
                  " Orders: " WS-TOTAL-ORDERS DELIMITED BY SIZE
                  INTO WS-LINE
           END-STRING
           WRITE REPORT-REC FROM WS-LINE.
