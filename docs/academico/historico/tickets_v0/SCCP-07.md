# SCCP-07 — Exaustão por histerese até o supervisório

**Estado:** minuta local, aguardando revisão do grupo.  
**Objetivo:** entregar exaustão por histerese até o supervisório de forma demonstrável.  
**Responsável proposto:** Vitor; SCADA por Marcos.  
**Requisitos:** R03,R04,R07,R08,R11.  
**Arquivos/módulos afetados:** driver relé 1, controle térmico e tags. Novos módulos serão localizados no fechamento da arquitetura.  
**Dependências:** SCCP-02,SCCP-03,SCCP-04.  
**Branch sugerida:** `feat/esp32-relay-control`.  
**Prioridade:** P1.  
**Prazo:** a pactuar após confirmação do calendário de recuperação; executar na ordem das dependências.

## Critérios de aceite

- [ ] Histerese e modo manual limitado.
- [ ] estado seguro em boot/reset.
- [ ] falha térmica segue política aprovada.

## Testes

T05,T08,T12,T15. Referência detalhada em ../PLANO_TESTES.md.

## Evidências exigidas

Registros de transição, contatos e sinótico. Marcar explicitamente execução simulada ou física e identificar versão/configuração.

## Integração

Revisão por outro integrante e critérios de ../PLANO_IMPLEMENTACAO.md. Contratos propostos devem ser aprovados antes da atuação física. Nenhuma publicação remota autorizada nesta etapa.
