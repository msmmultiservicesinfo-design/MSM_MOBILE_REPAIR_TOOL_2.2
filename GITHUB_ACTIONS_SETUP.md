# MSM MOBILE REPAIR TOOL 2.2 — GitHub Actions

Este pacote contém o projeto e um workflow que compila o instalador Windows em
máquinas virtuais Windows do GitHub Actions. Não é necessário ter Windows local.

## Publicar no GitHub

1. Entre em https://github.com e crie um repositório vazio chamado
   `MSM-MOBILE-REPAIR-TOOL`.
2. Extraia o conteúdo deste ZIP.
3. Envie todos os ficheiros e pastas extraídos para a raiz do repositório
   (incluindo `.github/workflows/build-windows.yml`).
4. Confirme o envio para a branch `main`.

## Gerar o instalador na nuvem

- Abra o separador **Actions** do repositório.
- Selecione **Build Windows 11 Installer**.
- Clique em **Run workflow** (ou faça push para `main`).
- Aguarde o job terminar com sucesso.
- Abra a execução concluída e, em **Artifacts**, descarregue
  `MSM_MOBILE_REPAIR_TOOL_2.2_Setup`.
- O ZIP do artefacto contém `MSM_MOBILE_REPAIR_TOOL_2.2_Setup.exe`.

O workflow também é executado quando é enviada uma tag `v*`.

## Importante: assinatura digital

O instalador gerado por este workflow **não fica assinado**. A assinatura
Authenticode exige um certificado Code Signing válido e a configuração segura
dos segredos/certificado no GitHub Actions. Não coloque ficheiros PFX nem
chaves privadas no repositório. O nome do Publisher no Inno Setup é `MSM, LDA`,
mas isso, por si só, não constitui assinatura digital.

## Limites desta entrega

O workflow automatiza a compilação e disponibiliza o instalador como artefacto
da execução. Não cria/publica o repositório na conta GitHub do utilizador,
porque isso exige autenticação e autorização nessa conta.
