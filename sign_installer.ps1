param(
 [Parameter(Mandatory=$true)][string]$Installer,
 [Parameter(Mandatory=$true)][string]$CertificateThumbprint
)
$ErrorActionPreference="Stop"
$signtool=(Get-Command signtool.exe -ErrorAction Stop).Source
$cert=Get-ChildItem "Cert:\CurrentUser\My\$CertificateThumbprint" -ErrorAction Stop
if (-not $cert.HasPrivateKey) { throw "Certificado sem chave privada." }
& $signtool sign /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 /sha1 $CertificateThumbprint $Installer
if ($LASTEXITCODE -ne 0) { throw "Falha na assinatura." }
& $signtool verify /pa /v $Installer
if ($LASTEXITCODE -ne 0) { throw "Verificação de assinatura falhou." }
Write-Host "Assinatura verificada."
