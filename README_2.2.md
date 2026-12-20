# MSM MOBILE REPAIR TOOL 2.2 — Portal Administrativo Online

**Produto:** MSM MOBILE REPAIR TOOL  
**Entidade:** MSM, Lda — Moçambique  
**Edição:** 2.2.0

## O que há de novo

A edição 2.2 acrescenta o **MSM Central**, um portal administrativo web servido pela API FastAPI:

- Painel com totais de clientes, técnicos, licenças, dispositivos, subscrições e versões.
- Clientes empresariais: registo e activação/desactivação.
- Licenças: emissão, edição comercial (PRO/BUSINESS/ENTERPRISE), limite de dispositivos, validade e activação/desactivação.
- Técnicos: criação de contas com papéis `admin` e `technician`.
- Dispositivos activados: consulta de fingerprint, cliente associado e data.
- Subscrições: criação e consulta de plano, estado e datas.
- Versões: publicação de versão/canal, URL HTTPS, SHA-256, notas e indicação de actualização obrigatória.
- Endpoint público `/updates/latest` para consulta de metadados da versão estável.
- Auditoria de eventos administrativos.

## Executar localmente para avaliação

Requer Python 3.10+.

### 1. Preparar ambiente

```bash
cd server
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configurar variáveis de ambiente

Copie `.env.example` para `.env` e configure pelo menos:
- `MSM_SECRET_KEY`: segredo aleatório com pelo menos 32 caracteres.
- `MSM_DATABASE_URL`: URL da base de dados. Para avaliação pode usar SQLite; para produção use PostgreSQL.
- `MSM_ADMIN_EMAIL` e `MSM_ADMIN_PASSWORD`: credenciais iniciais fortes.

Carregue as variáveis para o ambiente antes de executar os comandos. O servidor não lê automaticamente o ficheiro `.env` nesta versão.

### 3. Criar administrador e iniciar API

```bash
python bootstrap_admin.py
uvicorn app:app --host 127.0.0.1 --port 8000
```

Abra `http://127.0.0.1:8000/portal`. A documentação da API fica em `/docs`.

## Publicação online

Para disponibilizar o portal à equipa MSM:
1. Hospedar a API numa VPS/serviço cloud com domínio próprio.
2. Configurar PostgreSQL gerido, utilizador de base de dados com privilégios mínimos e backups automáticos.
3. Colocar Nginx/Caddy ou proxy equivalente à frente da API, com certificado TLS válido e HTTPS obrigatório.
4. Configurar `MSM_SECRET_KEY` como segredo de produção, não no código nem no repositório.
5. Criar o administrador inicial, desactivar o bootstrap depois da criação e activar monitorização.
6. Restringir `/portal` e endpoints administrativos por política de acesso, firewall/VPN ou allowlist quando possível.
7. Fazer teste de restauração dos backups antes de colocar dados reais.

## Segurança e limitações importantes

- O portal exige login e papel `admin`; a API verifica o token JWT e o estado da conta.
- O token fica em `sessionStorage` no navegador e expira conforme `MSM_TOKEN_MINUTES`. Use apenas HTTPS e computadores confiáveis.
- O endpoint de activação de licença é público por desenho; os endpoints de administração exigem JWT de administrador.
- As licenças guardam o hash SHA-256 da chave, não a chave em texto simples. A chave é mostrada apenas na emissão.
- A versão publicada guarda metadados; não faz upload nem distribuição do instalador. O URL HTTPS e hash devem apontar para um artefacto controlado pela MSM.
- O registo de subscrição é administrativo e ainda não processa pagamentos, renovações automáticas ou facturação.
- A lista de dispositivos é de consulta; a edição não inclui revogação individual de fingerprint.
- A integração completa do programa desktop com todos os módulos deste portal ainda requer uma etapa própria de integração e testes.
- Não foi configurado um servidor cloud, domínio, PostgreSQL de produção, certificado TLS ou certificado de assinatura Windows nesta entrega.
- Não foi executado um teste de ponta a ponta num servidor Windows/Linux real; a verificação efectuada é estática.

## Estrutura adicionada

```text
server/
  app.py
  portal/
    index.html
  README.md
README_2.2.md
```

## Âmbito de utilização

Ferramenta comercial de gestão de assistência técnica e licenciamento. Não implementa bypass FRP, remoção clandestina de contas, contorno de autenticação, nem alteração de mecanismos antirroubo.
