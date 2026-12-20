# MSM MOBILE REPAIR TOOL 2.1 — Plataforma comercial MSM

Inclui aplicação desktop da edição 2.0 e novos componentes de infraestrutura:

- `server/`: API central FastAPI, autenticação de técnicos, papéis admin/técnico, licenças, activação por fingerprint e auditoria.
- `client/core/central_api.py`: cliente HTTP para integrar a aplicação desktop com a API central.
- `ops/`: rotinas e notas de backup PostgreSQL e restauro.
- `installer/`: script Inno Setup e script PowerShell para assinatura Authenticode.

## Estado honesto desta entrega
É uma base técnica de desenvolvimento. A API inclui endpoints de login, gestão de técnicos/licenças e activação. O cliente desktop existente ainda não está totalmente ligado a todos os fluxos centrais; a integração deve ser concluída e testada. O backup SQLite é utilitário básico; para produção recomenda-se PostgreSQL e cópias externas. O instalador Inno Setup está preparado, mas não está assinado: a assinatura exige certificado de code signing emitido para a MSM, acesso à chave privada e Windows SDK/Inno Setup. Não se pode fabricar uma assinatura confiável sem esses recursos.

## Arranque local da API
Ver `server/README.md`. Configure `.env` a partir de `.env.example`, instale dependências, crie administrador e execute Uvicorn. A API recusa iniciar se não existir `MSM_SECRET_KEY` com comprimento mínimo.

## Próxima integração necessária
Configurar domínio/API real, PostgreSQL, certificado TLS, certificado de assinatura de código, portal de administração, sincronização da aplicação desktop e testes de segurança.
