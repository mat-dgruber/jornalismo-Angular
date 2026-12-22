# Materiais & E-books — Design Técnico

## 1. Camada Frontend
- Rotas Angular 20 lazy-loaded: `/materiais`, `/materiais/novo`, `/materiais/editar/:slug`, `/admin/materiais`.

## 2. Camada Backend
- Vertical slice `materiais`: `urls` → `views` → `use_cases | serializers` → `models` (enforçado por `import-linter`).

## 3. Acesso a Dados, Persistência e Transacionalidade
- ORM Django com PK `BigAutoField`, slug único e índices: `materiais_category_idx`.
- Mutações envolvidas em `@transaction.atomic`.

## 4. Assinatura de Endpoints
- Base: `/api/materiais/` (`GET`, `POST`, `GET /{slug}/`, `PUT/PATCH /{slug}/`, `DELETE /{slug}/`).

## 5. Resiliência, Filas e Eventos Assíncronos
- Frontend aplica `timeout(10000)` e retry com jitter em `GET` 5xx via `resilienceInterceptor`.
