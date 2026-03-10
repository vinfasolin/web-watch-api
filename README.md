# web-watch-api — Web Watch API (FastAPI • SQLAlchemy 2.0 • Alembic • Neon Postgres)

API para **monitoramento de páginas web**, com autenticação **Google** *(ID Token)* e **email/senha**, autorização via **JWT próprio (Bearer) + refresh token**, suporte a **perfil de usuário**, **CRUD completo** de fontes monitoradas, **runs de scraping**, **itens coletados**, **alertas**, **reset de senha por e-mail**, **OpenAPI/Swagger** e **deploy em Render**.

Back-end em **Python + FastAPI**, banco **Neon Postgres**, ORM **SQLAlchemy 2.0**, migrations com **Alembic**, validação com **Pydantic v2**, scraping com **httpx + BeautifulSoup4** e páginas dinâmicas com **Playwright**.

- **Produção:** `https://SEU-SERVICO.onrender.com`
- **Banco:** Neon Postgres
- **Deploy:** Render (runtime Python, sem Docker)
- **Local:** `http://localhost:8000`
- **Swagger UI:** `/docs` (ex.: `http://localhost:8000/docs`)
- **OpenAPI JSON:** `/openapi.json` (ex.: `http://localhost:8000/openapi.json`)

> ⚠️ Segurança: nunca commite segredos, JWT secret, credenciais do Neon, credenciais SMTP, chaves Google ou URLs privadas. Se algo vazar, gere novas credenciais.

---

## Sumário

- [O que a API entrega](#o-que-a-api-entrega)
- [Auth (Google + Local)](#auth-google--local)
- [Refresh token](#refresh-token)
- [Reset de senha](#reset-de-senha)
- [Users / perfil](#users--perfil)
- [Sources / Scraping / Runs / Items](#sources--scraping--runs--items)
- [Alerts](#alerts)
- [Endpoints](#endpoints)
- [Paginação / filtros / busca](#paginacao--filtros--busca)
- [Swagger / OpenAPI](#swagger--openapi)
- [Estrutura](#estrutura)
- [Variáveis de ambiente](#variaveis-de-ambiente)
- [Instalação e execução (local)](#instalacao-e-execucao-local)
- [Banco de dados](#banco-de-dados)
- [Deploy no Render](#deploy-no-render)
- [Testes](#testes)
- [Troubleshooting](#troubleshooting)
- [Licença](#licenca)

---

## O que a API entrega

- **Auth**
  - login Google por **ID Token**
  - registro/login local com senha hash
  - **refresh token** persistido no banco
  - logout com invalidação de refresh token
- **Reset de senha**
  - geração de código por e-mail
  - redefinição com código temporário
- **Perfil de usuário**
  - leitura do usuário autenticado
  - edição de nome, foto, e-mail e senha
  - exclusão de conta
- **Sources**
  - CRUD completo de fontes monitoradas
  - cada usuário gerencia apenas suas próprias fontes
- **Scraping**
  - estático com `httpx`
  - dinâmico com `Playwright`
  - histórico de execuções (`source_runs`)
  - itens coletados (`source_items`)
- **Alerts**
  - CRUD básico de alertas do usuário
- **Infra / DX**
  - validação com **Pydantic v2**
  - migrations com **Alembic**
  - documentação automática via **Swagger/OpenAPI**
  - deploy em **Render**
  - banco em **Neon Postgres**

---

## Auth (Google + Local)

### 1) Google Login — `POST /api/v1/auth/google`
Body aceito:

```json
{
  "idToken": "..."
}
```

Também há compatibilidade com payloads contendo `credential` ou `token`.

Retorno:

```json
{
  "ok": true,
  "accessToken": "...",
  "refreshToken": "...",
  "user": {
    "id": "...",
    "email": "user@email.com"
  }
}
```

### 2) Registro local — `POST /api/v1/auth/register`

```json
{
  "email": "user@email.com",
  "password": "12345678",
  "name": "Nome Opcional"
}
```

### 3) Login local — `POST /api/v1/auth/login`

```json
{
  "email": "user@email.com",
  "password": "12345678"
}
```

---

## Refresh token

A API usa **access token + refresh token**.

### `POST /api/v1/auth/refresh`

```json
{
  "refreshToken": "..."
}
```

Retorna novo `accessToken` e novo `refreshToken`.

### `POST /api/v1/auth/logout`

```json
{
  "refreshToken": "..."
}
```

Invalida o refresh token informado.

---

## Reset de senha

Fluxo público em 2 etapas.

### 1) Solicitar código — `POST /api/v1/auth/forgot-password`

```json
{
  "email": "user@email.com"
}
```

Resposta pública:

```json
{
  "ok": true,
  "message": "If the account exists, a reset code has been issued"
}
```

### 2) Confirmar nova senha — `POST /api/v1/auth/reset-password`

```json
{
  "email": "user@email.com",
  "code": "083030",
  "newPassword": "1234567890"
}
```

Resposta de sucesso:

```json
{
  "ok": true,
  "message": "Password updated"
}
```

### Integração de e-mail
O envio de e-mail usa a API externa:

- `EMAIL_API_BASE_URL=https://armazenamentoarquivos.com.br/api-email`

No estado validado localmente, o client Python envia para:

- `POST {EMAIL_API_BASE_URL}/send`

com `params`/querystring compatíveis com a API PHP externa.

---

## Users / perfil

### `GET /api/v1/users/me`
Retorna o usuário autenticado.

### `PATCH /api/v1/users/me`
Atualiza campos simples do perfil:

```json
{
  "name": "Novo Nome",
  "picture": "https://example.com/avatar.png"
}
```

### `PATCH /api/v1/users/me/email`

```json
{
  "newEmail": "novo@email.com"
}
```

### `PATCH /api/v1/users/me/password`

```json
{
  "currentPassword": "12345678",
  "newPassword": "123456789"
}
```

### `DELETE /api/v1/users/me`
Exclui a conta autenticada.

---

## Sources / Scraping / Runs / Items

### Sources
Cada fonte pode conter:
- `name`
- `url`
- `type`
- `scrape_mode`
- `selector`
- `schedule_minutes`
- `is_active`
- `notes`

### Criação de source — `POST /api/v1/sources`
Exemplo validado:

```json
{
  "name": "Example",
  "url": "https://example.com",
  "type": "website",
  "scheduleMinutes": 30,
  "isActive": true
}
```

Os aliases camelCase validados foram:
- `scheduleMinutes`
- `isActive`

### Rodar scraping — `POST /api/v1/scraping/sources/{source_id}/run`
Essa é a rota real validada no OpenAPI e nos testes.

Exemplo de retorno de sucesso:

```json
{
  "ok": true,
  "runId": "10117c20-5840-4eff-8179-9df328fb3c54",
  "itemsFound": 1,
  "items": [
    {
      "id": "a56d5b38-4434-48b4-9fe6-6180aea57b4f",
      "source_id": "...",
      "title": "Learn more",
      "url": "https://iana.org/domains/example",
      "snippet": "Learn more",
      "is_new": true
    }
  ]
}
```

### Runs — `source-runs`
- `GET /api/v1/source-runs`
- `GET /api/v1/source-runs?source_id=...`
- `GET /api/v1/source-runs/{run_id}`

### Items — `source-items`
- `GET /api/v1/source-items`
- `GET /api/v1/source-items?source_id=...`
- `GET /api/v1/source-items/{item_id}`

---

## Alerts

CRUD básico de alertas por usuário.

### Criar alerta — `POST /api/v1/alerts`

```json
{
  "name": "Alerta Example",
  "rule_type": "keyword",
  "rule_value": "example",
  "is_active": true
}
```

### Atualizar alerta — `PATCH /api/v1/alerts/{alert_id}`

```json
{
  "name": "Alerta Example Atualizado",
  "rule_value": "iana",
  "is_active": false
}
```

### Remover alerta — `DELETE /api/v1/alerts/{alert_id}`

---

## Endpoints

### Header de autenticação

```http
Authorization: Bearer <ACCESS_TOKEN>
```

### Root / health
- `GET /`
- `GET /health`
- `GET /db`
- `GET /api/v1/health`
- `GET /api/v1/health/db`

### Auth
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/google`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `POST /api/v1/auth/forgot-password`
- `POST /api/v1/auth/reset-password`
- `GET /api/v1/auth/me`

### Users
- `GET /api/v1/users/me`
- `PATCH /api/v1/users/me`
- `PATCH /api/v1/users/me/email`
- `PATCH /api/v1/users/me/password`
- `DELETE /api/v1/users/me`

### Sources
- `GET /api/v1/sources`
- `GET /api/v1/sources/{source_id}`
- `POST /api/v1/sources`
- `PATCH /api/v1/sources/{source_id}`
- `DELETE /api/v1/sources/{source_id}`

### Scraping / runs / items
- `POST /api/v1/scraping/sources/{source_id}/run`
- `GET /api/v1/source-runs`
- `GET /api/v1/source-runs/{run_id}`
- `GET /api/v1/source-items`
- `GET /api/v1/source-items/{item_id}`

### Alerts
- `GET /api/v1/alerts`
- `POST /api/v1/alerts`
- `PATCH /api/v1/alerts/{alert_id}`
- `DELETE /api/v1/alerts/{alert_id}`

---

## Paginação / filtros / busca

Os parâmetros **realmente validados** nos testes locais foram:

### Sources
- `take`
- `cursor`
- `q`
- `active`

Exemplo:

```http
GET /api/v1/sources?take=10&q=OpenAI&active=false
```

Resposta típica:

```json
{
  "ok": true,
  "items": [],
  "nextCursor": null,
  "hasMore": false,
  "totalAll": 0,
  "totalFiltered": 0
}
```

### Source items
Também retornam paginação no mesmo formato:
- `items`
- `nextCursor`
- `hasMore`
- `totalAll`
- `totalFiltered`

### Source runs
No estado validado, a listagem aceita:
- `source_id`

### Alerts
No estado validado, a listagem retorna:

```json
{
  "ok": true,
  "items": []
}
```

---

## Swagger / OpenAPI

- Swagger UI: **`/docs`**
- OpenAPI JSON: **`/openapi.json`**

Exemplos:
- Local: `http://localhost:8000/docs`
- Local: `http://localhost:8000/openapi.json`
- Produção: `https://SEU-SERVICO.onrender.com/docs`
- Produção: `https://SEU-SERVICO.onrender.com/openapi.json`

---

## Estrutura

```txt
web-watch-api/
├─ app/
│  ├─ api/
│  │  ├─ deps.py
│  │  └─ v1/
│  │     ├─ auth.py
│  │     ├─ users.py
│  │     ├─ health.py
│  │     ├─ sources.py
│  │     ├─ source_runs.py
│  │     ├─ source_items.py
│  │     ├─ alerts.py
│  │     └─ scraping.py
│  ├─ core/
│  │  ├─ config.py
│  │  ├─ db.py
│  │  ├─ security.py
│  │  └─ tokens.py
│  ├─ integrations/
│  │  ├─ email_client.py
│  │  ├─ http_client.py
│  │  └─ playwright_client.py
│  ├─ models/
│  ├─ repositories/
│  ├─ schemas/
│  ├─ services/
│  └─ main.py
├─ alembic/
├─ requirements.txt
└─ .env
```

---

## Variáveis de ambiente

Exemplo de `.env` alinhado ao estado atual:

```env
APP_NAME=web-watch-api
APP_ENV=development
DEBUG=true
API_V1_PREFIX=/api/v1

SECRET_KEY=change-this-secret
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
PASSWORD_RESET_EXPIRE_MINUTES=15

DATABASE_URL=postgresql+psycopg://USER:SENHA@HOST/neondb?sslmode=require

GOOGLE_CLIENT_ID=SEU_GOOGLE_CLIENT_ID

CORS_ORIGINS=["http://localhost:4200","http://localhost:8000"]
RENDER_EXTERNAL_URL=

EMAIL_API_BASE_URL=https://armazenamentoarquivos.com.br/api-email
EMAIL_API_KEY=
EMAIL_FROM_NAME=Web Watch API
EMAIL_ENABLED=true

PLAYWRIGHT_ENABLED=false
SCRAPING_TIMEOUT_SECONDS=20
SCHEDULER_ENABLED=false
SCHEDULER_TIMEZONE=UTC
```

### Observação sobre `CORS_ORIGINS`
O parser atual suporta:
- lista JSON no `.env`
- ou lista separada por vírgula

Exemplos válidos:

```env
CORS_ORIGINS=["http://localhost:4200","http://localhost:8000"]
```

ou

```env
CORS_ORIGINS=http://localhost:4200,http://localhost:8000
```

---

## Instalação e execução (local)

### 1) Criar ambiente virtual
```bash
python -m venv .venv
```

### 2) Ativar

#### Windows (PowerShell)
```powershell
.venv\Scripts\Activate.ps1
```

#### Linux/macOS
```bash
source .venv/bin/activate
```

### 3) Instalar dependências
```bash
pip install -r requirements.txt
```

### 4) Rodar migrations
```bash
alembic upgrade head
```

### 5) Subir a API
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## Banco de dados

A API usa:
- **SQLAlchemy 2.0**
- **Alembic**
- **Neon Postgres**

### Tabelas principais
- `users`
- `refresh_tokens`
- `password_resets`
- `sources`
- `source_runs`
- `source_items`
- `alerts`

### Modelo de usuário
Suporta:
- conta local
- conta Google
- vínculo por e-mail quando necessário

Campos relevantes:
- `google_sub` opcional
- `password_hash` opcional
- `picture` opcional

---

## Deploy no Render

Esta versão foi preparada para subir sem Docker.

### Build Command
```bash
pip install -r requirements.txt && alembic upgrade head
```

### Start Command
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Variáveis mínimas no Render
- `DATABASE_URL`
- `SECRET_KEY`
- `GOOGLE_CLIENT_ID`
- `CORS_ORIGINS`
- `EMAIL_API_BASE_URL`
- `EMAIL_API_KEY` (opcional)
- `EMAIL_FROM_NAME`
- `EMAIL_ENABLED`
- `RENDER_EXTERNAL_URL`

### Observação sobre scraping HTTPS
No ambiente local validado, `app/integrations/http_client.py` foi ajustado com `verify=False` para contornar erro de certificado no Windows local.

Isso é útil para desenvolvimento, mas vale revisar antes de produção.

---

## Testes

### Testes manuais por curl já validados
Foram validados localmente por `curl.exe` no PowerShell:

- health
- health/db
- register/login/me
- refresh/logout
- forgot/reset password
- users/me + patch email/senha
- delete account
- CRUD de sources
- filtros/paginação de sources
- trigger de scraping
- list/get de source-runs
- list/get de source-items
- CRUD de alerts

### Testes automatizados
Dependências de teste já presentes em `requirements.txt`:
- `pytest`
- `pytest-asyncio`
- `pytest-cov`
- `faker`

Rodar todos:

```bash
pytest
```

---

## Troubleshooting

- **401 Unauthorized**: faltou `Authorization: Bearer <token>` ou token expirado
- **401 INVALID_CREDENTIALS**: e-mail/senha inválidos
- **422 Validation Error**: payload inválido ou campo faltando
- **CORS**: confira `CORS_ORIGINS`
- **Neon / conexão falhando**: confira `DATABASE_URL` e `sslmode=require`
- **Google login falhando**: confira `GOOGLE_CLIENT_ID`
- **Forgot-password falhando**: confirme se o e-mail informado existe e é real
- **Scraping HTTPS falhando localmente**: no ambiente validado local, foi necessário `verify=False` no `http_client.py`
- **Migrations não aplicadas**: rode `alembic upgrade head`
- **Swagger não abre corretamente em produção**: confira `RENDER_EXTERNAL_URL`

---

## Licença

UNLICENSED
