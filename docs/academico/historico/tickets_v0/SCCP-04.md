# SCCP-04 — Temperatura até o supervisório

**Estado:** minuta local, aguardando revisão do grupo.  
**Objetivo:** entregar temperatura até o supervisório de forma demonstrável.  
**Responsável proposto:** Vitor; integração SCADA por Marcos.  
**Requisitos:** R03,R07,R08.  
**Arquivos/módulos afetados:** módulo 1-Wire proposto, main/main.c e tags SCADA. Novos módulos serão localizados no fechamento da arquitetura.  
**Dependências:** SCCP-02,SCCP-03.  
**Branch sugerida:** `feat/esp32-ds18b20`.  
**Prioridade:** P1.  
**Prazo:** a pactuar após confirmação do calendário de recuperação; executar na ordem das dependências.

## Critérios de aceite

- [ ] Temperatura com CRC, timestamp e qualidade.
- [ ] desconexão gera alarme e recuperação observável.

## Testes

T03,T04,T11,T14. Referência detalhada em ../PLANO_TESTES.md.

## Evidências exigidas

Log serial e SCADA correlacionados, circuito aprovado. Marcar explicitamente execução simulada ou física e identificar versão/configuração.

## Integração

Revisão por outro integrante e critérios de ../PLANO_IMPLEMENTACAO.md. Contratos propostos devem ser aprovados antes da atuação física. Nenhuma publicação remota autorizada nesta etapa.
