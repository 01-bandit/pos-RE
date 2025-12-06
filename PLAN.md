# Reengineered POS Plan (Python + Django)

## Objectives
- Reengineer legacy Java/text-file POS into a web-based, maintainable Django app while preserving functionality.
- Cover all rubric phases: inventory → doc restructuring → reverse engineering → code/data restructuring → forward engineering → testing/risk/work distribution.

## Tech Stack (justification draft)
- Language/Framework: Python 3.12 + Django 5 (mature MVC, ORM, auth, admin, migrations, test tooling).
- DB: PostgreSQL (robust transactions, referential integrity, JSON support, strong tooling). SQLite acceptable for dev.
- Frontend: Django templates + HTMX/Alpine.js for light interactivity; Bootstrap 5 for speed.
- Patterns: Layered (views/controllers → services → repositories/ORM models), Repository/Service for business logic, Factory for payment type if needed, Singleton only where config-cached.

## Phase Plan (rubric mapping)
1) Inventory Analysis (15%)
- Catalog code, docs, data files (.txt), tests; classify active/obsolete/reusable; dependency map. Output: inventory.xlsx/csv + dependency diagram.

2) Document Restructuring (15% shared with phase 1)
- Rebuild legacy docs: module list, architecture/class diagrams, data flow, current limitations. Output: `docs/legacy/*` diagrams and summary.

3) Reverse Engineering & Smell Detection (15%)
- Recover workflows (login, sale, rental, return, employee mgmt), class relationships, data formats. Identify code/data smells with evidence (long methods, duplication, global state, poor cohesion, text DB risks). Output: reverse report + diagrams.

4) Code Restructuring (10%)
- Refactor legacy Java minimally to clarify flows (naming, method extraction, remove duplication). Each member: 3 major refactorings with before/after + impact. Output: refactoring log.

5) Data Restructuring (10%)
- Design normalized schema; map each text file to tables; define migrations; plan data cleaning. Output: ERD, migration scripts/fixtures, mapping table (old → new).

6) Forward Engineering (15%)
- Build Django app with clear layers: auth/roles (admin, cashier), POS flows (sale, rental, return), inventory, coupons, employees. Ensure modular services, forms/validators, ORM models, repository/service separation. Output: working web app + docs + deployment steps.

7) Reengineering Plan & Migration (10%)
- Timeline, milestones, risks, cutover strategy (one-time import of text data), rollback plan. Output: schedule + risk register.

8) Refactoring Documentation (10%)
- Per-member refactor logs (3+ each) with rationale and quality impact.

9) Risk Analysis & Testing (10%)
- Risks: data loss, auth flaws, concurrency, migration accuracy. Tests: unit (services/models), integration (views), migration validation, sample fixtures. Output: test matrix + evidence.

10) Dual Documentation & Work Distribution (10% + 5%)
- Comparison table legacy ↔ new; architecture diagrams both states; component mapping. Work distribution table with signatures.

## Data Model (initial draft)
- Tables: users/employees (roles), items, coupons, sales, sale_items, rentals, rental_items, returns, payments, audit/logs.
- Keys: use UUIDs for external ids, serial PKs internal; timestamps with tz; status enums where needed.
- Migration approach: parse text files → staging tables → validated insert into final schema; keep hashes of source files for traceability.

## Architecture Target
- Django project with apps: `accounts`, `inventory`, `sales` (sales/rentals/returns), `payments`, `reports`.
- Services encapsulate business rules; views stay thin; forms handle validation; templates with partials; use signals sparingly.
- Settings split (base/dev/prod); `.env` managed secrets; Docker optional later.

## Testing & Quality
- Pytest or Django test runner; coverage targets (>=80%).
- Lint/format: ruff + black; pre-commit hooks.
- Seed data fixtures for dev; factory-boy for tests.

## Work Distribution (draft template)
- Member A: Inventory + reverse engineering + 3 refactors.
- Member B: Data model/migration + services + 3 refactors.
- Member C: UI/views + testing + 3 refactors.
- Include signed table in final report.

## Immediate Next Steps
- Finish inventory of legacy assets and data formats.
- Extract key workflows and data fields from Java/text files.
- Finalize schema v1 and migration scripts.
- Initialize Django project structure inside `ReEngineeredApplication` (manage.py, settings split, apps scaffold).
