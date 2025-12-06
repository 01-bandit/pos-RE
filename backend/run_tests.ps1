# Usage: pwsh ./run_tests.ps1
$python = "C:\Users\hamma\Desktop\Sem-7\SRe\Project\.venv\Scripts\python.exe"
& $python manage.py test apps.sales.tests apps.rentals.tests apps.common.tests apps.payments.tests
