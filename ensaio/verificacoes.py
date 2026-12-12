from .consulta import saldos

REFERENCIA = {"clientes": 2, "titulos": 3, "total_aberto": "50.00", "saldos": {"C-01":"44.00", "C-02":"6.00"},
              "titulos_orfaos": 0, "vinculo_validado": True}

def medir_dados(db):
    def escalar(sql):
        return db.execute(sql).fetchone()[0]
    return {
        "clientes": escalar("SELECT count(*) FROM clientes"),
        "titulos": escalar("SELECT count(*) FROM titulos"),
        "total_aberto": format(escalar("SELECT coalesce(sum(valor),0.00) FROM titulos WHERE aberto"), ".2f"),
        "saldos": saldos(db),
        "titulos_orfaos": escalar("SELECT count(*) FROM titulos t LEFT JOIN clientes c ON c.id=t.cliente_id WHERE c.id IS NULL"),
        "vinculo_validado": escalar("""SELECT EXISTS(SELECT 1 FROM pg_constraint WHERE contype='f'
                           AND conrelid='titulos'::regclass AND confrelid='clientes'::regclass AND convalidated)"""),
    }


def comparar(esperado, observado):
    return {k: {"esperado": v, "observado": observado.get(k), "ok": k in observado and observado[k] == v}
            for k, v in esperado.items()}
