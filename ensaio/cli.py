"""O executor conhece somente os dois serviços locais do Compose."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4

import psycopg
from psycopg import sql

from .consulta import saldos
from .verificacoes import REFERENCIA, comparar, medir_dados

ORIGEM = {"host":"origem", "dbname":"origem", "user":"leitor", "password":"demo_leitura"}
DESTINO = {"host":"destino", "dbname":"postgres", "user":"postgres", "password":"demo_destino"}


def ferramenta(nome, destino, *args):
    env = os.environ | {"PGHOST":destino["host"], "PGDATABASE":destino["dbname"],
                        "PGUSER":destino["user"], "PGPASSWORD":destino["password"]}
    subprocess.run([nome, *args], env=env, check=True)


def hash_arquivo(caminho):
    with caminho.open("rb") as arquivo:
        return hashlib.file_digest(arquivo, "sha256").hexdigest()


def salvar(caminho, valor):
    caminho.write_text(json.dumps(valor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def novo_banco(nome):
    with psycopg.connect(**DESTINO, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(nome)))


def restaurar(backup, manifesto, nome):
    if hash_arquivo(backup) != manifesto["sha256"]:
        raise ValueError("O SHA-256 diverge do manifesto. Restauração interrompida.")
    novo_banco(nome)
    alvo = DESTINO | {"dbname":nome}
    inicio = time.monotonic()
    ferramenta("pg_restore", alvo, "--no-owner", "--no-acl", "--exit-on-error", "--single-transaction",
               "--dbname", nome, str(backup))
    with psycopg.connect(**alvo) as db:
        saldo = saldos(db)
        if saldo.get("C-01") != REFERENCIA["saldos"]["C-01"]:
            raise ValueError("A consulta funcional do saldo de C-01 divergiu.")
        duracao = round(time.monotonic() - inicio, 4)
        observado = medir_dados(db)
    return duracao, comparar(manifesto["dados"], observado)


def executar(raiz):
    identificador = uuid4().hex
    pasta = raiz / identificador
    pasta.mkdir(parents=True)
    backup = pasta / "copia.dump"
    relatorio = {"execucao":identificador, "destino":"ensaio_" + identificador,
                 "inicio_utc":datetime.now(timezone.utc).isoformat(), "ok":False}
    try:
        with psycopg.connect(**ORIGEM) as db:
            dados = medir_dados(db)
        if dados != REFERENCIA:
            raise ValueError("Massa de origem difere dos dados fictícios de referência.")
        inicio = time.monotonic()
        ferramenta("pg_dump", ORIGEM, "--format=custom", "--no-acl", "--no-owner", "--file", str(backup))
        relatorio["segundos_backup"] = round(time.monotonic() - inicio, 4)
        versoes = {cmd: subprocess.check_output([cmd,"--version"], text=True).strip() for cmd in ("pg_dump","pg_restore")}
        manifesto = {"sha256":hash_arquivo(backup), "dados":dados, "versoes":versoes}
        salvar(pasta / "manifesto.json", manifesto)
        manifesto_lido = json.loads((pasta / "manifesto.json").read_text(encoding="utf-8"))
        duracao, checks = restaurar(backup, manifesto_lido, relatorio["destino"])
        relatorio.update(segundos_ate_consulta=duracao, verificacoes=checks, versoes=versoes)
        relatorio["ok"] = all(check["ok"] for check in checks.values())
    except (ValueError, OSError, psycopg.Error, subprocess.CalledProcessError) as exc:
        relatorio["erro"] = str(exc)
    salvar(pasta / "relatorio.json", relatorio)
    return relatorio


def main():
    parser = argparse.ArgumentParser(description="Ensaio local de restauração em destino isolado")
    parser.add_argument("acao", choices=["executar"])
    args = parser.parse_args()
    if args.acao == "executar":
        relatorio = executar(Path(os.environ.get("ARTEFATOS","artefatos")))
        print(json.dumps(relatorio, indent=2, ensure_ascii=False))
        return 0 if relatorio["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
