# Architecture — web-watch-api

Este documento descreve a arquitetura interna da **web-watch-api**, uma API em **FastAPI** para monitoramento de páginas web com autenticação **Google + local**, gerenciamento de usuários, **CRUD completo**, **paginação/lazy loading**, **filtros**, **busca**, **scraping**, **histórico de execuções**, **itens coletados**, **alertas**, **testes automatizados** e **deploy no Render**.

> Atualizado para refletir o **estado real validado localmente por curl.exe** e os ajustes feitos no código.

---

## 1) Visão geral da arquitetura

A API segue uma arquitetura em camadas, com responsabilidades bem separadas para facilitar manutenção, testes, evolução e apresentação técnica.

```text
HTTP / FastAPI Routers
        ↓
Dependencies / Auth / Request Validation
        ↓
Services (regras de negócio)
        ↓
Repositories (queries e persistência)
        ↓
Models SQLAlchemy 2.0
        ↓
Neon Postgres
```

Camadas auxiliares complementam esse fluxo:

- **Schemas (Pydantic v2)**: contratos de entrada e saída
- **Integrations**: Google, e-mail, HTTP client, Playwright
- **Core**: config, segurança, tokens e banco
- **Tests**: cobertura unitária, integração e ponta a ponta

---

## 2) Stack atual

- **Python 3.10+**
- **FastAPI**
- **SQLAlchemy 2.0**
- **Alembic**
- **Neon Postgres**
- **Pydantic v2**
- **httpx**
- **BeautifulSoup4**
- **Playwright**
- **python-jose**
- **passlib + bcrypt**
- **APScheduler**
- **Render**

---

## 3) Estrutura de pastas

```text
web-watch-api/
├─ README.md
├─ requirements.txt
├─ alembic.ini
├─ alembic/
│  ├─ env.py
│  └─ versions/
├─ app/
│  ├─ main.py
│  ├─ core/
│  │  ├─ config.py
│  │  ├─ db.py
│  │  ├─ security.py
│  │  └─ tokens.py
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
│  ├─ models/
│  │  ├─ base.py
│  │  ├─ user.py
│  │  ├─ refresh_token.py
│  │  ├─ password_reset.py
│  │  ├─ source.py
│  │  ├─ source_run.py
│  │  ├─ source_item.py
│  │  └─ alert.py
│  ├─ schemas/
│  │  ├─ auth.py
│  │  ├─ user.py
│  │  ├─ source.py
│  │  ├─ source_run.py
│  │  ├─ source_item.py
│  │  └─ alert.py
│  ├─ repositories/
│  ├─ services/
│  └─ integrations/
│     ├─ email_client.py
│     ├─ http_client.py
│     └─ playwright_client.py
└─ tests/
```

---

## 4) Camada `core/`

### `config.py`
Centraliza a leitura de variáveis de ambiente com **Pydantic Settings**.

Pontos importantes do estado atual:
- leitura de `.env` com `utf-8-sig`
- suporte robusto a `CORS_ORIGINS`
- parser compatível com lista JSON e string separada por vírgula

Variáveis principais atualmente usadas:
- `APP_NAME`
- `APP_ENV`
- `DEBUG`
- `API_V1_PREFIX`
- `SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `REFRESH_TOKEN_EXPIRE_DAYS`
- `PASSWORD_RESET_EXPIRE_MINUTES`
- `DATABASE_URL`
- `GOOGLE_CLIENT_ID`
- `CORS_ORIGINS`
- `RENDER_EXTERNAL_URL`
- `EMAIL_API_BASE_URL`
- `EMAIL_API_KEY`
- `EMAIL_FROM_NAME`
- `EMAIL_ENABLED`
- `PLAYWRIGHT_ENABLED`
- `SCRAPING_TIMEOUT_SECONDS`
- `SCHEDULER_ENABLED`
- `SCHEDULER_TIMEZONE`

### `db.py`
Responsável por:
- criar `engine`
- criar `SessionLocal`
- expor `Base`
- fornecer `get_db()` como dependency do FastAPI
- fornecer `ping_db()` para health check

O estado atual está limpo e funcional, sem duplicação de conteúdo.

### `security.py`
Responsável por:
- hash de senha
- verificação de senha
- regras auxiliares de autenticação local

### `tokens.py`
Responsável por:
- geração de access token
- geração de refresh token
- leitura e validação de claims
- controle de expiração

---

## 5) Camada HTTP: `api/`

### `deps.py`
Dependências reutilizáveis do FastAPI, especialmente:
- obter sessão do banco
- obter usuário autenticado via Bearer token

### `api/v1/auth.py`
Centraliza autenticação e sessão.

Rotas validadas:
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/google`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `POST /api/v1/auth/forgot-password`
- `POST /api/v1/auth/reset-password`
- `GET /api/v1/auth/me`

### `api/v1/users.py`
Cuida do perfil autenticado.

Rotas validadas:
- `GET /api/v1/users/me`
- `PATCH /api/v1/users/me`
- `PATCH /api/v1/users/me/email`
- `PATCH /api/v1/users/me/password`
- `DELETE /api/v1/users/me`

### `api/v1/health.py`
Health checks simples para uso local e deploy.

Rotas validadas:
- `GET /api/v1/health`
- `GET /api/v1/health/db`
- além de endpoints raiz de saúde no app principal

### `api/v1/sources.py`
CRUD das fontes monitoradas por usuário.

Rotas validadas:
- `GET /api/v1/sources`
- `GET /api/v1/sources/{source_id}`
- `POST /api/v1/sources`
- `PATCH /api/v1/sources/{source_id}`
- `DELETE /api/v1/sources/{source_id}`

Query params validados na listagem:
- `take`
- `cursor`
- `q`
- `active`

### `api/v1/source_runs.py`
Histórico de execuções de scraping.

Rotas validadas:
- `GET /api/v1/source-runs`
- `GET /api/v1/source-runs/{run_id}`

Filtro validado:
- `source_id`

### `api/v1/source_items.py`
Listagem e detalhe dos itens coletados.

Rotas validadas:
- `GET /api/v1/source-items`
- `GET /api/v1/source-items/{item_id}`

Filtro validado:
- `source_id`

### `api/v1/alerts.py`
CRUD de alertas do usuário.

Rotas validadas:
- `GET /api/v1/alerts`
- `POST /api/v1/alerts`
- `PATCH /api/v1/alerts/{alert_id}`
- `DELETE /api/v1/alerts/{alert_id}`

### `api/v1/scraping.py`
Executa scraping manual de uma source.

Rota real validada:
- `POST /api/v1/scraping/sources/{source_id}/run`

Ajuste importante no estado atual:
- o endpoint foi atualizado para não retornar `Internal Server Error` cru
- quando o scraping falha, ele grava o run com `status=error`, atualiza `last_status` e retorna erro controlado

---

## 6) Modelos de domínio: `models/`

### `user.py`
Representa usuários do sistema.

Campos principais:
- `id`
- `email`
- `name`
- `picture`
- `google_sub`
- `password_hash`
- `is_active`

Relacionamentos:
- `refresh_tokens`
- `password_resets`
- `sources`
- `alerts`

Esse modelo suporta:
- conta local
- conta Google
- vínculo por e-mail entre conta local e Google

### `refresh_token.py`
Persistência dos refresh tokens.

### `password_reset.py`
Persistência dos códigos de redefinição de senha.

### `source.py`
Fonte monitorada por um usuário.

Campos principais observados no contrato real:
- `id`
- `user_id`
- `name`
- `url`
- `type`
- `scrape_mode`
- `selector`
- `schedule_minutes`
- `is_active`
- `last_status`
- `notes`

### `source_run.py`
Histórico de execução do scraping.

Campos principais observados:
- `id`
- `source_id`
- `status`
- `items_found`
- `message`

### `source_item.py`
Itens encontrados pelo scraping.

Campos observados:
- `id`
- `source_id`
- `title`
- `url`
- `content_hash`
- `snippet`
- `is_new`

### `alert.py`
Alertas configurados pelo usuário.

Campos observados:
- `id`
- `user_id`
- `name`
- `rule_type`
- `rule_value`
- `is_active`

---

## 7) Schemas: `schemas/`

### `auth.py`
Contratos de autenticação.

Pontos importantes do estado atual:
- `GoogleLoginRequest` aceita `idToken`, `credential` e `token`
- `RefreshRequest` aceita `refreshToken`
- `ResetPasswordRequest` aceita `newPassword`
- `AuthResponse` retorna `accessToken`, `refreshToken` e `user`

### `user.py`
Contratos de usuário.

Pontos importantes:
- `UserOut` alinhado ao retorno real da API
- `UserEmailUpdateRequest` compatível com `newEmail`
- `UserPasswordUpdateRequest` compatível com `currentPassword` e `newPassword`

### `source.py`
Contratos das fontes.

Pontos validados:
- create/update aceitam `scheduleMinutes` e `isActive`
- saída usa `schedule_minutes` e `is_active`

### `source_run.py`, `source_item.py`, `alert.py`
Contratos de listagem e detalhe para as demais entidades.

---

## 8) Services: `services/`

### `auth_service.py`
Regras de:
- cadastro local
- login local
- refresh/logout
- integração com tokens
- recuperação de sessão

### `google_auth_service.py`
Validação do token do Google e resolução de vínculo por e-mail.

### `password_reset_service.py`
Fluxo de recuperação de senha:
- criar código
- validar expiração
- resetar senha
- marcar código como usado

### `user_service.py`
Regras de perfil:
- atualizar nome/foto
- trocar e-mail
- trocar senha
- excluir conta

### `source_service.py`
CRUD das fontes monitoradas.

### `source_run_service.py`
Controla o ciclo dos runs:
- criar run como `running`
- atualizar para `success` ou `error`
- registrar `items_found`
- salvar mensagem de erro

### `source_item_service.py`
Persistência e deduplicação básica dos itens encontrados.

### `alert_service.py`
CRUD dos alertas.

### `scraping_service.py`
Orquestra a coleta:
- escolhe scraping estático ou Playwright
- obtém HTML
- envia o conteúdo para o parser
- retorna itens estruturados

### `parsing_service.py`
Extrai itens a partir do HTML coletado.

---

## 9) Integrações externas: `integrations/`

### `email_client.py`
Integração com a API PHP de e-mail.

Estado atual validado:
- usa `EMAIL_API_BASE_URL`
- envia para `.../send`
- inclui `fromName`
- usa `params=payload`
- funciona com e-mails reais

Fluxos validados:
- `forgot-password`
- `reset-password`

### `http_client.py`
Cliente HTTP compartilhado do scraping estático.

Estado atual:
- `httpx.AsyncClient`
- `follow_redirects=True`
- `verify=False`

Observação importante:
- esse ajuste foi necessário para o ambiente local Windows, por conta de erro de certificado SSL
- antes de produção, vale revisar a estratégia de verificação SSL

### `playwright_client.py`
Usado para páginas dinâmicas quando `scrape_mode == 'playwright'`.

---

## 10) Fluxos principais

### 10.1 Auth local

```text
POST /api/v1/auth/register ou /login
        ↓
Auth router
        ↓
Auth service
        ↓
User repository + security + tokens
        ↓
retorna accessToken + refreshToken + user
```

### 10.2 Auth Google

```text
POST /api/v1/auth/google
        ↓
Google auth service
        ↓
validação do ID Token Google
        ↓
resolução de vínculo por email/google_sub
        ↓
emissão de accessToken + refreshToken
```

### 10.3 Forgot / Reset password

```text
POST /api/v1/auth/forgot-password
        ↓
Password reset service
        ↓
Email client chama API PHP externa
        ↓
usuário recebe código por e-mail
        ↓
POST /api/v1/auth/reset-password
        ↓
senha atualizada
```

### 10.4 Scraping

```text
Source ativa
   ↓
POST /api/v1/scraping/sources/{source_id}/run
   ↓
ScrapingService
   ↓
http_client ou playwright_client
   ↓
ParsingService extrai itens
   ↓
SourceItemService persiste itens novos
   ↓
SourceRunService grava success/error
   ↓
Source.last_status é atualizado
```

---

## 11) Paginação, filtros e busca

As respostas de listagem hoje seguem o padrão validado por curl:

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

### Sources
Query params validados:
- `take`
- `cursor`
- `q`
- `active`

### Source items
Resposta validada com:
- `items`
- `nextCursor`
- `hasMore`
- `totalAll`
- `totalFiltered`

### Source runs
Listagem simples com:
- `ok`
- `items`

### Alerts
Listagem simples com:
- `ok`
- `items`

---

## 12) Persistência e migrations

A persistência usa:
- **Neon Postgres**
- **SQLAlchemy 2.0**
- **Alembic**

Entidades principais já refletidas no sistema:
- `users`
- `refresh_tokens`
- `password_resets`
- `sources`
- `source_runs`
- `source_items`
- `alerts`

---

## 13) Deploy no Render

O projeto foi preparado para deploy simples em serviço Python no Render.

### Build
```bash
pip install -r requirements.txt && alembic upgrade head
```

### Start
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Variáveis mínimas
- `DATABASE_URL`
- `SECRET_KEY`
- `GOOGLE_CLIENT_ID`
- `CORS_ORIGINS`
- `EMAIL_API_BASE_URL`
- `EMAIL_API_KEY` (opcional)
- `EMAIL_ENABLED`
- `RENDER_EXTERNAL_URL`

---

## 14) Estratégia de testes

A validação prática mais importante até aqui foi feita por **curl.exe no PowerShell**, cobrindo:
- health
- auth
- users
- forgot/reset password
- sources
- scraping
- runs
- items
- alerts

Além disso, o projeto já está preparado para testes com `pytest`.

---

## 15) Estado atual consolidado

O backend local ficou validado ponta a ponta para:
- autenticação local
- login Google por contrato de schema
- refresh/logout
- recuperação e redefinição de senha
- perfil do usuário
- CRUD de sources
- execução manual de scraping
- histórico de runs
- itens coletados
- alerts

Ajustes relevantes consolidados no estado atual:
- `config.py` com parse robusto de `CORS_ORIGINS`
- `email_client.py` alinhado à API PHP externa
- `scraping.py` sem erro cru no endpoint de execução
- `http_client.py` ajustado para evitar falha SSL no ambiente local

---

## 16) Próximo passo natural

Com o backend local validado, o próximo passo natural é construir o **front-end** consumindo:
- `/api/v1/auth/*`
- `/api/v1/users/*`
- `/api/v1/sources/*`
- `/api/v1/source-runs/*`
- `/api/v1/source-items/*`
- `/api/v1/alerts/*`
- `/api/v1/scraping/*`

---

## 17) Resumo executivo

A **web-watch-api** está organizada em camadas claras, com boa separação entre rotas, serviços, persistência, integrações e contratos de dados. O sistema já cobre autenticação, perfil, recuperação de senha, scraping, histórico, itens e alertas, com validação prática feita por curl no ambiente local e caminho claro para evolução para produção e para integração com um front-end desacoplado.
