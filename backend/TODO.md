# Backend TODO (next slices)

- [ ] Expose sale creation via management command (`manage.py create_sale_demo`) using `create_sale` service.
- [ ] Expose rental open/return via management commands for manual QA.
- [ ] Add coupon eligibility rules (min subtotal, usage caps per user) and tests.
- [ ] Add audit metadata for inventory adjustments and rental returns (items, quantities).
- [ ] Add API/view endpoints (or HTMX) for basic flows: health, inventory list, sale create, rental open/return.
