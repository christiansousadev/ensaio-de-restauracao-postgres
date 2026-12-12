# Ensaio de restauração do PostgreSQL

[![Read in English](docs/readme-en.svg)](README.md)

O banco restaurado consegue responder corretamente a uma consulta de negócio? Este laboratório local faz uma cópia de um banco fictício de contas a receber no PostgreSQL 17, restaura em outra instância e confere os **R$ 50 em aberto** por cliente e no total.

![A restauração do exemplo confere nos seis critérios de contagem, saldos e integridade referencial](docs/relatorio.svg)

*Os valores esperados e observados vêm do [relatório JSON de exemplo](exemplos/relatorio.json). Os identificadores e tempos variam por execução.*

## Executar o ensaio

Use Docker com Compose v2. Rode os comandos no PowerShell na raiz do repositório. Nenhum dos bancos publica uma porta no computador.

~~~powershell
docker compose up -d --wait origem destino
docker compose run --rm --build executor python -m ensaio.cli executar
docker compose run --rm executor python -m pytest -q
Get-ChildItem -Path .\artefatos -Filter relatorio.json -Recurse
~~~

A ferramenta exibe o relatório e retorna 0 em caso de sucesso. Procure `"ok": true` no nível principal e em cada entrada de `verificacoes`. Uma falha de integridade retorna 1.

## Acompanhar a restauração

1. Os [scripts de origem](db/schema.sql) e a [carga fictícia](dados/exemplo/seed.sql) criam dois clientes e três títulos. O executor lê os valores com uma conta de consulta e confere os dados de referência.
2. [A ferramenta de linha de comando](ensaio/cli.py) executa `pg_dump` em formato personalizado. Registra SHA-256, medições de origem e versões das ferramentas no manifesto.
3. O executor relê o manifesto e valida o hash da cópia antes de criar um novo banco de destino. Executa `pg_restore --single-transaction` e confere o cliente C-01 usando a [consulta de saldo](ensaio/consulta.py).
4. [As verificações](ensaio/verificacoes.py) comparam contagens, saldos e integridade da chave estrangeira. Os saldos esperados são R$ 44 para C-01 e R$ 6 para C-02, com zero títulos órfãos e chave estrangeira validada.

## Consultar as evidências

Cada pasta `artefatos/<id-da-execução>/` contém `copia.dump`, `manifesto.json` e `relatorio.json` após uma execução bem-sucedida. `segundos_backup` mede a geração da cópia. `segundos_ate_consulta` começa imediatamente antes da restauração e termina após a primeira conferência bem-sucedida de saldo. Exclui a cópia, a verificação inicial do hash e a criação do destino.

[Os testes](tests/test_ensaio.py) exercitam execuções independentes, adulteram uma cópia temporária e conferem se a divergência do hash impede a criação do banco. Também verificam uma contagem incompatível. O [GitHub Actions](.github/workflows/ensaio.yml) executa os mesmos comandos e publica apenas o relatório JSON.

Use `docker compose down` para encerrar as duas instâncias. Os volumes e bancos de ensaio permanecem disponíveis para inspeção. Cada execução cria um novo banco de destino. Mantenha o exercício limitado a dados fictícios. Os tempos descrevem apenas essa pequena base e o equipamento usado.

---

[**Desenvolvedor Christian Sousa**](https://christiansousa.dev)
