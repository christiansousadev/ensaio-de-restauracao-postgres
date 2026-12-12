import json
from uuid import uuid4

import psycopg
import pytest
from ensaio.cli import DESTINO, ORIGEM, executar, restaurar
from ensaio.verificacoes import REFERENCIA, medir_dados


def test_duas_execucoes(tmp_path):
    a, b = executar(tmp_path), executar(tmp_path)
    assert a["ok"] and b["ok"], (a,b)
    assert a["destino"] != b["destino"]
    assert a["verificacoes"]["total_aberto"]["observado"] == "50.00"
    with psycopg.connect(**ORIGEM) as db:
        assert medir_dados(db) == REFERENCIA


def test_corrupcao_e_divergencia(tmp_path):
    r = executar(tmp_path)
    assert r["ok"], r
    pasta = tmp_path / r["execucao"]
    manifesto = json.loads((pasta / "manifesto.json").read_text())
    backup = pasta / "copia.dump"
    corrompida = tmp_path / "danificada.dump"
    corrompida.write_bytes(backup.read_bytes() + b"teste-local")
    destino = "ensaio_" + uuid4().hex
    with pytest.raises(ValueError, match="SHA-256"):
        restaurar(corrompida, manifesto, destino)
    with psycopg.connect(**DESTINO) as db:
        assert not db.execute("SELECT 1 FROM pg_database WHERE datname=%s",(destino,)).fetchone()
    manifesto["dados"]["titulos"] = 8
    _, resultado = restaurar(backup, manifesto, destino)
    assert resultado["titulos"] == {"esperado":8, "observado":3, "ok":False}
