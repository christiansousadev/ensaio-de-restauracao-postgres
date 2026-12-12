INSERT INTO clientes VALUES ('C-01','Loja Horizonte'),('C-02','Mercado Estrela');
INSERT INTO titulos VALUES ('T-01','C-01',19.90,true),('T-02','C-01',24.10,true),('T-03','C-02',6.00,true);
CREATE ROLE leitor LOGIN PASSWORD 'demo_leitura';
GRANT CONNECT ON DATABASE origem TO leitor;
GRANT USAGE ON SCHEMA public TO leitor;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO leitor;
