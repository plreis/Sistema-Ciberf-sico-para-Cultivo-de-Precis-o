# SCCP-08 — Fotoperíodo até o supervisório

**Estado:** minuta local, aguardando revisão do grupo.  
**Objetivo:** entregar fotoperíodo até o supervisório de forma demonstrável.  
**Responsável proposto:** Vitor; SCADA por Marcos.  
**Requisitos:** R05,R07,R08,R11,R14.  
**Arquivos/módulos afetados:** driver relé 2, relógio, agenda e tags. Novos módulos serão localizados no fechamento da arquitetura.  
**Dependências:** SCCP-02,SCCP-03.  
**Branch sugerida:** `feat/lighting-schedule`.  
**Prioridade:** P1.  
**Prazo:** a pactuar após confirmação do calendário de recuperação; executar na ordem das dependências.

## Critérios de aceite

- [ ] Janela UTC e cruzamento de meia-noite corretos.
- [ ] relógio inválido bloqueia AUTO.
- [ ] manual expira.
- [ ] baixa tensão validada.

## Testes

T06,T08,T12,T15. Referência detalhada em ../PLANO_TESTES.md.

## Evidências exigidas

Logs de horário/falha, configuração e evidência física. Marcar explicitamente execução simulada ou física e identificar versão/configuração.

## Integração

Revisão por outro integrante e critérios de ../PLANO_IMPLEMENTACAO.md. Contratos propostos devem ser aprovados antes da atuação física. Nenhuma publicação remota autorizada nesta etapa.
