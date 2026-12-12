# PostgreSQL restore rehearsal

[![Ler em português (PT-BR)](docs/readme-pt-br.svg)](README.pt-BR.md)

Can a restored database answer a business query correctly? This local lab backs up a fictional accounts receivable database on PostgreSQL 17, restores it on a second instance and checks the **R$50 outstanding balance** at both customer and aggregate levels.

![The restored sample matches the six checks for counts, balances and referential integrity](docs/report.svg)

*These expected and observed values come from the [sample JSON report](exemplos/relatorio.json). Execution IDs and timings vary.*

## Run the rehearsal

Use Docker with Compose v2. From the repository root, run the following commands in PowerShell. Neither database publishes a port to the host.

~~~powershell
docker compose up -d --wait origem destino
docker compose run --rm --build executor python -m ensaio.cli executar
docker compose run --rm executor python -m pytest -q
Get-ChildItem -Path .\artefatos -Filter relatorio.json -Recurse
~~~

The CLI prints the report and returns 0 on success. Look for `"ok": true` at the top level and inside each entry under `verificacoes`. A failed integrity check returns 1.

## Follow the restore

1. The [source scripts](db/schema.sql) and [synthetic seed](dados/exemplo/seed.sql) create two customers and three invoices. The executor reads their values through a read-only account and checks the reference data.
2. [The CLI](ensaio/cli.py) runs `pg_dump` in custom format. It records SHA-256, the source measurements and the tool versions in the manifest.
3. The executor rereads the manifest and verifies the dump hash before creating a new destination database. It runs `pg_restore --single-transaction`, then checks customer C-01 using the [balance query](ensaio/consulta.py).
4. [The verification code](ensaio/verificacoes.py) compares row counts, balances and foreign-key integrity. The expected balances are R$44 for C-01 and R$6 for C-02, with zero orphan invoices and a validated foreign key.

## Inspect the evidence

Each `artefatos/<run-id>/` directory contains `copia.dump`, `manifesto.json` and `relatorio.json` after a successful run. `segundos_backup` measures the dump. `segundos_ate_consulta` starts immediately before restore and stops after the first successful balance check. It excludes the dump, initial hash check and destination creation.

[The tests](tests/test_ensaio.py) exercise independent runs, tamper with a temporary copy and verify that a hash mismatch prevents database creation. They also check a mismatched count. [GitHub Actions](.github/workflows/ensaio.yml) runs the same commands and uploads only the JSON report.

Use `docker compose down` to stop both instances. Volumes and rehearsal databases remain available for inspection. Each run creates a new target database. Keep this exercise limited to fictional records. Its timing describes this small dataset and machine only.

---

[**Developer Christian Sousa**](https://christiansousa.dev)
