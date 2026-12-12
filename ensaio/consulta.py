def saldos(db):
    sql = """
        SELECT c.id, COALESCE(sum(t.valor) FILTER (WHERE t.aberto),0.00)
          FROM clientes c LEFT JOIN titulos t ON t.cliente_id=c.id
         GROUP BY c.id ORDER BY c.id
    """
    return {cliente: format(saldo, ".2f") for cliente, saldo in db.execute(sql)}
