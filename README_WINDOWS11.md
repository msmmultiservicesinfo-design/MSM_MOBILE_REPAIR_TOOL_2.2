# MSM MOBILE REPAIR TOOL 2.2 — Build para Windows 11

## Conteúdo funcional
Aplicação desktop para gestão de clientes, ordens de serviço, catálogo CSV,
referências de firmware, relatórios PDF e módulos informativos por fabricante.
Não executa desbloqueio de contas, bypass de bloqueios, nem flash de firmware.
As referências de firmware devem ser oficiais/autorizadas e verificadas para a variante exacta.

## Requisitos para gerar o instalador
- Windows 10/11 de 64 bits
- Python 3.10+ (64-bit)
- Inno Setup 6
- Ligação à Internet durante a instalação das dependências

## Gerar o Setup EXE
1. Extraia todo o ZIP para uma pasta local.
2. Instale Python 64-bit e Inno Setup 6.
3. Clique duas vezes em `build_windows.bat`.
4. O executável de aplicação será criado em `dist`.
5. O instalador será criado em `installer\output\MSM_MOBILE_REPAIR_TOOL_2.2_Setup.exe`.

## Dados e segurança
A base de dados e a licença demonstrativa ficam no perfil do utilizador:
`%LOCALAPPDATA%\MSM\MobileRepairTool`
Assim, a aplicação não tenta gravar dados dentro de `Program Files`.
Faça cópias de segurança dessa pasta regularmente.

A licença incluída é apenas demonstrativa/local. Para comercialização é necessário
integrar o desktop com um servidor de licenças MSM seguro. O catálogo inicial pode
estar vazio; importe um CSV validado no separador Catálogo de Modelos.

## Assinatura Authenticode
O Setup é preparado para ser assinado posteriormente. Não está assinado nesta
entrega. Depois de adquirir um certificado OV/EV Code Signing emitido por uma CA
reconhecida e instalado no Windows, execute PowerShell como utilizador autorizado:

`powershell -ExecutionPolicy Bypass -File installer\sign_installer.ps1 -Installer installer\output\MSM_MOBILE_REPAIR_TOOL_2.2_Setup.exe -CertificateThumbprint THUMBPRINT`

O timestamp deve ser ajustado ao fornecedor do certificado. Nunca partilhe a chave privada.
