       IDENTIFICATION DIVISION.
       PROGRAM-ID. PAYROLL-MANAGER.
       AUTHOR. CHATGPT.
       INSTALLATION. TEST-SUITE.
       DATE-WRITTEN. 2025-08-19.

       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT EMP-FILE ASSIGN TO "EMPLOYEE.DAT"
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT DEPT-FILE ASSIGN TO "DEPARTMENT.DAT"
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT REPORT-FILE ASSIGN TO "PAYROLL.REP"
               ORGANIZATION IS LINE SEQUENTIAL.

       DATA DIVISION.
       FILE SECTION.
       FD EMP-FILE.
       01 EMP-REC.
           05 EMP-ID      PIC X(05).
           05 EMP-NAME    PIC X(20).
           05 EMP-HOURS   PIC 9(03).
           05 EMP-RATE    PIC 9(03)V99.
           05 EMP-DEPT    PIC X(03).

       FD DEPT-FILE.
       01 DEPT-REC.
           05 DEPT-ID     PIC X(03).
           05 DEPT-NAME   PIC X(20).
           05 DEPT-MGR    PIC X(20).

       FD REPORT-FILE.
       01 REPORT-REC     PIC X(80).

       WORKING-STORAGE SECTION.
       77 TOTAL-PAY         PIC 9(7)V99 VALUE 0.
       77 WS-LINE           PIC X(80).
       77 WS-PAY            PIC 9(5)V99.
       77 WS-TAX            PIC 9(5)V99.
       77 WS-NET            PIC 9(5)V99.
       77 WS-EOF-EMP        PIC X VALUE "N".
       77 WS-EOF-DEPT       PIC X VALUE "N".
       77 WS-DEPT-NAME      PIC X(20).

       PROCEDURE DIVISION.
       MAIN-PARA.
           OPEN INPUT EMP-FILE DEPT-FILE
                OUTPUT REPORT-FILE
           PERFORM UNTIL WS-EOF-EMP = "Y"
              READ EMP-FILE
                 AT END MOVE "Y" TO WS-EOF-EMP
                 NOT AT END
                    PERFORM CALCULATE-PAY
                    PERFORM WRITE-REPORT
              END-READ
           END-PERFORM
           PERFORM SUMMARY-PARA
           CLOSE EMP-FILE DEPT-FILE REPORT-FILE
           STOP RUN.

       CALCULATE-PAY.
           MULTIPLY EMP-HOURS BY EMP-RATE GIVING WS-PAY
           IF WS-PAY > 5000
              COMPUTE WS-TAX = WS-PAY * 0.25
           ELSE
              COMPUTE WS-TAX = WS-PAY * 0.15
           END-IF
           SUBTRACT WS-TAX FROM WS-PAY GIVING WS-NET
           ADD WS-NET TO TOTAL-PAY.

       WRITE-REPORT.
           STRING "ID: " EMP-ID DELIMITED BY SIZE
                  " NAME: " EMP-NAME DELIMITED BY SIZE
                  " DEPT: " EMP-DEPT DELIMITED BY SIZE
                  " NET: " WS-NET DELIMITED BY SIZE
              INTO WS-LINE
           END-STRING
           WRITE REPORT-REC FROM WS-LINE.

       SUMMARY-PARA.
           MOVE "==== PAYROLL SUMMARY ====" TO WS-LINE
           WRITE REPORT-REC FROM WS-LINE
           STRING "TOTAL NET PAY: " DELIMITED BY SIZE
                  TOTAL-PAY DELIMITED BY SIZE
              INTO WS-LINE
           END-STRING
           WRITE REPORT-REC FROM WS-LINE.

       DEPT-LOOKUP.
           PERFORM UNTIL WS-EOF-DEPT = "Y"
              READ DEPT-FILE
                 AT END MOVE "Y" TO WS-EOF-DEPT
                 NOT AT END
                    IF DEPT-ID = EMP-DEPT
                       MOVE DEPT-NAME TO WS-DEPT-NAME
                    END-IF
              END-READ
           END-PERFORM.

       BONUS-CALC.
           IF EMP-HOURS > 160
              ADD 500 TO WS-NET
           END-IF
