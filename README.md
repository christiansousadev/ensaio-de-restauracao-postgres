# Ensaio de restauração PostgreSQL

Este laboratório cria uma cópia lógica de uma base financeira fictícia e verifica se ela volta a responder corretamente em outra instância. O leitor de origem tem permissão para consultar os dados. Cada execução cria um banco independente no destino e mantém um relatório de conferência.

## Executar

Requer Docker com Compose v2. Nenhuma porta de banco é publicada no host.

~~~powershell
docker compose up -d --wait origem destino
docker compose run --rm --build executor python -m ensaio.cli executar
docker compose run --rm executor python -m pytest -q
Get-ChildItem -Path .\artefatos -Filter relatorio.json -Recurse
~~~

O primeiro comando carrega os dois clientes e três títulos. O executor roda `pg_dump -Fc`, guarda o SHA-256 e as versões, lê novamente o manifesto e executa `pg_restore --single-transaction` em um banco novo. A primeira consulta bem-sucedida de saldo encerra a medição do tempo de restauração. A duração depende da máquina.

| Conferência | Esperado |
|---|---:|
| Clientes e títulos | 2 e 3 |
| C-01 · Loja Horizonte | R$ 44,00 |
| C-02 · Mercado Estrela | R$ 6,00 |
| Total em aberto | R$ 50,00 |
| Títulos órfãos | 0 |

## Evidências e operação

Cada subpasta de `artefatos/` contém o dump, o manifesto e o relatório. Consulte o [relatório sintético de exemplo](exemplos/relatorio.json). Um erro de integridade encerra a operação com código 1. Os testes modificam uma cópia temporária do dump, confirmam que o banco não é criado e verificam a detecção de contagem incompatível.

Os scripts em `db/` e `dados/exemplo/` inicializam uma origem estática. As verificações estão em `ensaio/verificacoes.py`. A referência de saldo usa a mesma função da consulta funcional. O roteiro é um ensaio controlado de backup lógico do PostgreSQL 17. A medição não representa o tempo de recuperação de um ambiente empresarial.

`docker compose down` encerra as instâncias e preserva os volumes. Os bancos de ensaio permanecem disponíveis para inspeção no destino. A CI executa a mesma CLI e publica apenas o relatório como artefato. As credenciais locais do Compose são fictícias. Não substitua os dados deste exemplo por dumps de empresas.
