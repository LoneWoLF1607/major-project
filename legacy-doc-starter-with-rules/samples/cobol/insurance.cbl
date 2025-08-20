       IDENTIFICATION DIVISION.
       PROGRAM-ID. INSURANCE.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-NAME PIC A(20).
       01 WS-ADDR PIC A(50).
       PROCEDURE DIVISION.
       MAIN.
           STRING "John " DELIMITED BY SPACE
                  "Doe" DELIMITED BY SIZE
                  INTO WS-NAME
           STOP RUN.
    