# API CRUD de produtos

Projeto de API REST feito com FastAPI, Python e MySQL. O CRUD permite criar, consultar, atualizar e excluir produtos.

## 1. Requisitos

- Python 3.10 ou superior
- MySQL Server em execução

## 2. Preparar o banco de dados

No MySQL Workbench ou no terminal do MySQL, execute:

```sql
CREATE DATABASE IF NOT EXISTS aula_rest;
USE aula_rest;

CREATE TABLE IF NOT EXISTS produtos (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    categoria VARCHAR(50) NOT NULL,
    preco DECIMAL(10, 2) NOT NULL
);
```

## 3. Configurar a conexão

Na pasta do projeto, copie `.env.example` para `.env` e ajuste os dados para os do seu MySQL:

```env
DB_HOST=localhost
DB_PORT=3306
DB_NAME=aula_rest
DB_USER=root
DB_PASSWORD=sua_senha
```

No PowerShell, para criar a cópia:

```powershell
Copy-Item .env.example .env
```

## 4. Instalar e executar no Windows

Abra o PowerShell na pasta do projeto e execute:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

Se o PowerShell bloquear a ativação do ambiente virtual, execute nesta janela e tente ativar novamente:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Quando o servidor iniciar, abra `http://127.0.0.1:8000/docs` para testar a API pela documentação interativa do FastAPI. Para parar o servidor, pressione `Ctrl+C` no terminal.

## Rotas

| Método | Rota | O que faz |
| --- | --- | --- |
| `POST` | `/produtos` | Cria um produto |
| `GET` | `/produtos` | Lista todos os produtos |
| `GET` | `/produtos/{produto_id}` | Busca um produto pelo ID |
| `GET` | `/produtos_categoria?categoria=...` | Filtra produtos por categoria |
| `PUT` | `/produtos/{produto_id}` | Substitui os dados de um produto |
| `DELETE` | `/produtos/{produto_id}` | Exclui um produto |

### Exemplo de JSON para criar ou atualizar

O `PUT` recebe os três campos e substitui os valores atuais. O ID é informado na URL.

```json
{
  "nome": "Teclado",
  "categoria": "Periféricos",
  "preco": 149.90
}
```

Campos `nome` e `categoria` não podem ficar vazios. O preço deve ser maior que zero e ter no máximo duas casas decimais. Um ID que não existe retorna `404`.
