# SCCP-06 — Irrigação protegida até o supervisório

**Estado:** minuta local, aguardando revisão do grupo.  
**Objetivo:** entregar irrigação protegida até o supervisório de forma demonstrável.  
**Responsável proposto:** Vitor; elétrica por Pedro; SCADA por Marcos.  
**Requisitos:** R02,R06,R07,R08,R10,R11.  
**Arquivos/módulos afetados:** controlador, driver bomba, mapa e tags. Novos módulos serão localizados no fechamento da arquitetura.  
**Dependências:** SCCP-02,SCCP-03,SCCP-05.  
**Branch sugerida:** `feat/irrigation-safety`.  
**Prioridade:** P1.  
**Prazo:** a pactuar após confirmação do calendário de recuperação; executar na ordem das dependências.

## Critérios de aceite

- [ ] Manual e AUTO respeitam nível/validade/tempo.
- [ ] absorção entre doses.
- [ ] estado e alarmes visíveis.

## Testes

T07,T10,T12,T15. Referência detalhada em ../PLANO_TESTES.md.

## Evidências exigidas

Logs de falhas e recuperação, medição de vazão e circuito aprovado. Marcar explicitamente execução simulada ou física e identificar versão/configuração.

## Integração

Revisão por outro integrante e critérios de ../PLANO_IMPLEMENTACAO.md. Contratos propostos devem ser aprovados antes da atuação física. Nenhuma publicação remota autorizada nesta etapa.
