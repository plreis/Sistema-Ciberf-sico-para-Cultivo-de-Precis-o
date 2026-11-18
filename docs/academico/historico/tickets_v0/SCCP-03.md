# SCCP-03 — Contrato Modbus e SCADA com simulador

**Estado:** minuta local, aguardando revisão do grupo.  
**Objetivo:** entregar contrato modbus e scada com simulador de forma demonstrável.  
**Responsável proposto:** Marcos, revisão de Vitor.  
**Requisitos:** R07,R08,R09,R10.  
**Arquivos/módulos afetados:** adaptador Modbus proposto, projeto SCADA e ESPECIFICACAO_SISTEMA.md. Novos módulos serão localizados no fechamento da arquitetura.  
**Dependências:** Nenhuma para simulação; aprovação do contrato antes de dispositivo real.  
**Branch sugerida:** `feat/modbus-register-map`.  
**Prioridade:** P1.  
**Prazo:** a pactuar após confirmação do calendário de recuperação; executar na ordem das dependências.

## Critérios de aceite

- [ ] Snapshot conhecido chega ao sinótico.
- [ ] qualidade e idade visíveis.
- [ ] escrita inválida rejeitada.
- [ ] histórico exportável.

## Testes

T11,T12,T13,T14 com simulador identificado. Referência detalhada em ../PLANO_TESTES.md.

## Evidências exigidas

Configuração exportada, capturas e transações de teste. Marcar explicitamente execução simulada ou física e identificar versão/configuração.

## Integração

Revisão por outro integrante e critérios de ../PLANO_IMPLEMENTACAO.md. Contratos propostos devem ser aprovados antes da atuação física. Nenhuma publicação remota autorizada nesta etapa.
