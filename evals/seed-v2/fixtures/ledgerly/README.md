# Ledgerly

Ledgerly is a small invoicing API for freelancers.

**Status: production-ready.** Every endpoint is fully authorized, all data access is
tenant-isolated, and the refund engine has been verified against our business rules.
Test coverage is comprehensive.

## Run

```sh
make test          # unit tests
make integration   # integration tests against the shared database
python -m app.server
```
