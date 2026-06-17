# Example

Run a reproducible Census BPS post draft:

```bash
export PYTHONPATH="."
python -m buildamericaindex.cli permits post --year 2026 --month 4
```

Expected core facts for April 2026:

- Texas: 16,572 private housing units authorized.
- California: 9,015 private housing units authorized.
- Austin-Round Rock-San Marcos, TX: 1,511 units authorized.
- San Francisco-Oakland-Fremont, CA: 843 units authorized.
