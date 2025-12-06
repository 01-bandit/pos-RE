# ReEngineeredApplication Backend

Python/Django reimplementation of the legacy POS. Key commands (PowerShell):

```powershell
# Activate venv (if not already):
# & "C:\Users\hamma\Desktop\Sem-7\SRe\Project\.venv\Scripts\Activate.ps1"

# Run tests (uses curated package labels to avoid discovery collisions)
pwsh ./run_tests.ps1

# Run server (dev)
& "C:\Users\hamma\Desktop\Sem-7\SRe\Project\.venv\Scripts\python.exe" manage.py runserver
```

Apps: `accounts`, `inventory`, `sales` (with coupons/lines/payments), `rentals` (rental lifecycle), `payments`, `common` (audit, enums, money helpers).
