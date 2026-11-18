# SCCP-02 — Inventário e baseline elétrico

**Estado:** minuta local, aguardando revisão do grupo.  
**Objetivo:** entregar inventário e baseline elétrico de forma demonstrável.  
**Responsável proposto:** Pedro.  
**Requisitos:** R01,R02,R03,R04,R05,R11,R12.  
**Arquivos/módulos afetados:** main/main.c, inventário e evidências. Novos módulos serão localizados no fechamento da arquitetura.  
**Dependências:** Nenhuma.  
**Branch sugerida:** `docs/baseline-hardware`.  
**Prioridade:** P0.  
**Prazo:** a pactuar após confirmação do calendário de recuperação; executar na ordem das dependências.

## Critérios de aceite

- [ ] Pinagem real e tensão/polaridade documentadas.
- [ ] fonte e cargas avaliadas.
- [ ] versão congelada.
- [ ] nenhuma nova carga energizada sem liberação.

## Testes

Inspeção elétrica, medições e compilação. Referência detalhada em ../PLANO_TESTES.md.

## Evidências exigidas

Fotos, esquema, hashes, log de build e decisão de segurança. Marcar explicitamente execução simulada ou física e identificar versão/configuração.

## Integração

Revisão por outro integrante e critérios de ../PLANO_IMPLEMENTACAO.md. Contratos propostos devem ser aprovados antes da atuação física. Nenhuma publicação remota autorizada nesta etapa.
