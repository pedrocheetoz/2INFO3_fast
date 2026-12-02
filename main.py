import logging
from decimal import Decimal

from fastapi import FastAPI, HTTPException, Path, Query, Request, Response, status
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError
from pydantic import BaseModel, Field, field_validator

from database import executar_comando, executar_sql

app = FastAPI(
    title="API de produtos",
    description="API CRUD de produtos usando FastAPI e MySQL.",
    version="1.0.0",
)


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )


class ProdutoEntrada(BaseModel):
    nome: str = Field(min_length=1, max_length=100)
    categoria: str = Field(min_length=1, max_length=50)
    preco: Decimal = Field(gt=0, max_digits=10, decimal_places=2)

    @field_validator("nome", "categoria")
    @classmethod
    def remover_espacos(cls, valor: str) -> str:
        valor = valor.strip()
        if not valor:
            raise ValueError("O campo não pode ficar vazio.")
        return valor


def representar_produto(produto):
    return {
        "id": produto["id"],
        "nome": produto["nome"],
        "categoria": produto["categoria"],
        "preco": format(produto["preco"], ".2f"),
    }


def buscar_produto(produto_id: int):
    sql = "SELECT id, nome, categoria, preco FROM produtos WHERE id = %s"
    produtos = executar_sql(sql, (produto_id,))
    if not produtos:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    return produtos[0]


@app.get("/produtos")
def listar_produtos():
    sql = "SELECT id, nome, categoria, preco FROM produtos ORDER BY id"
    produtos = executar_sql(sql)
    return {"dados": [representar_produto(produto) for produto in produtos]}


@app.get("/produtos/{produto_id}")
def consultar_produto(produto_id: int = Path(gt=0)):
    return {"dados": representar_produto(buscar_produto(produto_id))}


@app.get("/produtos_categoria")
def listar_produtos_por_categoria(
    categoria: str | None = Query(default=None, min_length=1, max_length=50),
):
    sql = "SELECT id, nome, categoria, preco FROM produtos"
    parametros = ()
    if categoria is not None:
        sql += " WHERE categoria = %s"
        parametros = (categoria,)
    sql += " ORDER BY id"
    produtos = executar_sql(sql, parametros)
    return {"dados": [representar_produto(produto) for produto in produtos]}


@app.post("/produtos", status_code=status.HTTP_201_CREATED)
def criar_produto(produto: ProdutoEntrada, response: Response):
    sql = "INSERT INTO produtos (nome, categoria, preco) VALUES (%s, %s, %s)"
    parametros = (produto.nome, produto.categoria, produto.preco)
    resultado = executar_comando(sql, parametros)
    novo_produto = buscar_produto(resultado["lastrowid"])
    response.headers["Location"] = f"/produtos/{resultado['lastrowid']}"
    return {"dados": representar_produto(novo_produto)}


@app.put("/produtos/{produto_id}")
def atualizar_produto(produto: ProdutoEntrada, produto_id: int = Path(gt=0)):
    # Verifica a existência antes do UPDATE, inclusive quando os dados não mudam.
    buscar_produto(produto_id)
    sql = "UPDATE produtos SET nome = %s, categoria = %s, preco = %s WHERE id = %s"
    parametros = (produto.nome, produto.categoria, produto.preco, produto_id)
    executar_comando(sql, parametros)
    return {"dados": representar_produto(buscar_produto(produto_id))}


@app.delete("/produtos/{produto_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_produto(produto_id: int = Path(gt=0)):
    buscar_produto(produto_id)
    sql = "DELETE FROM produtos WHERE id = %s"
    executar_comando(sql, (produto_id,))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
