# Inventory

| Program | Complexity | Paragraphs | Performs | Files | SQL | CICS | Features | Advice |
|---|---:|---:|---:|---:|---:|---:|---|---|
| HELLO | 1 | 0 | 1 | 0 | 0 | 0 | screen_io | - **Simple Rehost Candidate** — Low complexity program. Consider rehosting to cloud with COBOL runtime (Micro Focus, IBM COBOL).
Wrap with REST APIs for modern integration while maintaining COBOL core.<br>- **Screen I/O Transformation** — Terminal I/O operations detected. Transform to:
- Web UI with React/Angular/Vue.js
- Mobile apps for field operations
- REST APIs for headless operations
- Consider Progressive Web Apps (PWA) for offline capability<br>- **Minimal Modernization** — Very simple program. Consider:
- Containerize as-is with minimal changes
- Expose as serverless function (AWS Lambda, Azure Functions)
- May not require rewriting if stable and working |
| INSURANCE | 0 | 0 | 0 | 0 | 0 | 0 | string_handling | - **Simple Rehost Candidate** — Low complexity program. Consider rehosting to cloud with COBOL runtime (Micro Focus, IBM COBOL).
Wrap with REST APIs for modern integration while maintaining COBOL core.<br>- **String Operations Update** — String manipulation detected. Modern languages offer superior string handling.
Use StringBuilder in Java/.NET, regular expressions for pattern matching,
and specialized libraries for parsing (Jackson for JSON, JAXB for XML).<br>- **Minimal Modernization** — Very simple program. Consider:
- Containerize as-is with minimal changes
- Expose as serverless function (AWS Lambda, Azure Functions)
- May not require rewriting if stable and working |
| INVENTORY | 1 | 0 | 1 | 0 | 0 | 0 | arithmetic | - **Simple Rehost Candidate** — Low complexity program. Consider rehosting to cloud with COBOL runtime (Micro Focus, IBM COBOL).
Wrap with REST APIs for modern integration while maintaining COBOL core.<br>- **Arithmetic Modernization** — COBOL arithmetic operations found. For financial calculations requiring precision,
use BigDecimal in Java or decimal in C#. Consider specialized libraries for
complex mathematical operations. Implement unit tests for calculation accuracy.<br>- **Minimal Modernization** — Very simple program. Consider:
- Containerize as-is with minimal changes
- Expose as serverless function (AWS Lambda, Azure Functions)
- May not require rewriting if stable and working |
| PAYROLL | 1 | 0 | 1 | 0 | 0 | 0 | perform_until, file_io, arithmetic | - **Simple Rehost Candidate** — Low complexity program. Consider rehosting to cloud with COBOL runtime (Micro Focus, IBM COBOL).
Wrap with REST APIs for modern integration while maintaining COBOL core.<br>- **Arithmetic Modernization** — COBOL arithmetic operations found. For financial calculations requiring precision,
use BigDecimal in Java or decimal in C#. Consider specialized libraries for
complex mathematical operations. Implement unit tests for calculation accuracy.<br>- **Minimal Modernization** — Very simple program. Consider:
- Containerize as-is with minimal changes
- Expose as serverless function (AWS Lambda, Azure Functions)
- May not require rewriting if stable and working |
| PAYROLL-MANAGER | 7 | 0 | 1 | 3 | 0 | 0 | perform_until, string_handling, file_io, arithmetic | - **File I/O Modernization** — Multiple file operations found. Migrate to:
- Relational databases (PostgreSQL, Oracle) for structured data
- Object storage (S3, Azure Blob) for documents
- Message queues (Kafka, RabbitMQ) for inter-system communication
- APIs for external data exchange<br>- **String Operations Update** — String manipulation detected. Modern languages offer superior string handling.
Use StringBuilder in Java/.NET, regular expressions for pattern matching,
and specialized libraries for parsing (Jackson for JSON, JAXB for XML).<br>- **Arithmetic Modernization** — COBOL arithmetic operations found. For financial calculations requiring precision,
use BigDecimal in Java or decimal in C#. Consider specialized libraries for
complex mathematical operations. Implement unit tests for calculation accuracy. |
| ORDER-PROCESSOR | 7 | 0 | 1 | 3 | 0 | 0 | perform_until, string_handling, file_io, arithmetic, report_writer | - **File I/O Modernization** — Multiple file operations found. Migrate to:
- Relational databases (PostgreSQL, Oracle) for structured data
- Object storage (S3, Azure Blob) for documents
- Message queues (Kafka, RabbitMQ) for inter-system communication
- APIs for external data exchange<br>- **String Operations Update** — String manipulation detected. Modern languages offer superior string handling.
Use StringBuilder in Java/.NET, regular expressions for pattern matching,
and specialized libraries for parsing (Jackson for JSON, JAXB for XML).<br>- **Arithmetic Modernization** — COBOL arithmetic operations found. For financial calculations requiring precision,
use BigDecimal in Java or decimal in C#. Consider specialized libraries for
complex mathematical operations. Implement unit tests for calculation accuracy.<br>- **Report Writer Migration** — Report generation detected. Modernize to:
- Business Intelligence tools (Tableau, Power BI)
- Reporting libraries (JasperReports, Crystal Reports)
- Self-service analytics platforms
- Export capabilities to Excel/PDF/CSV |