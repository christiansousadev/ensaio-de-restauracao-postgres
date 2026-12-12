CREATE TABLE clientes(id text PRIMARY KEY, nome text NOT NULL);
CREATE TABLE titulos(id text PRIMARY KEY, cliente_id text NOT NULL REFERENCES clientes(id),
                    valor numeric(12,2) NOT NULL CHECK (valor>0), aberto boolean NOT NULL);
