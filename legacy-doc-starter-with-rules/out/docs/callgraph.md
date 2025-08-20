# Call Graph

```mermaid
graph TD
    HELLO([HELLO<br><small>screen_io</small>])
    HELLO --> HELLO_CLEANUP[/CLEANUP/]
    INSURANCE([INSURANCE<br><small>string_handling</small>])
    INVENTORY([INVENTORY<br><small>arithmetic</small>])
    INVENTORY --> INVENTORY_INLINE-PERFORM[/INLINE-PERFORM/]
    PAYROLL([PAYROLL<br><small>perform_until, file_io, arithmetic</small>])
    PAYROLL --> PAYROLL_CALC-PARA[/CALC-PARA/]
    PAYROLL-MANAGER([PAYROLL-MANAGER<br><small>perform_until, string_handling, file_io...</small>])
    PAYROLL-MANAGER --> PAYROLL-MANAGER_INLINE-PERFORM[/INLINE-PERFORM/]
    ORDER-PROCESSOR([ORDER-PROCESSOR<br><small>perform_until, string_handling, file_io...</small>])
    ORDER-PROCESSOR --> ORDER-PROCESSOR_INLINE-PERFORM[/INLINE-PERFORM/]
```