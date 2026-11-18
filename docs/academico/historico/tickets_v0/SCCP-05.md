# SCCP-05 — Calibração do solo com histórico

**Estado:** minuta local, aguardando revisão do grupo.  
**Objetivo:** entregar calibração do solo com histórico de forma demonstrável.  
**Responsável proposto:** Pedro; firmware por Vitor.  
**Requisitos:** R01,R09,R12,R13.  
**Arquivos/módulos afetados:** bancada.py, salvar_serial.py, aquisição e dados de ensaio. Novos módulos serão localizados no fechamento da arquitetura.  
**Dependências:** SCCP-02.  
**Branch sugerida:** `feat/soil-calibration`.  
**Prioridade:** P1.  
**Prazo:** a pactuar após confirmação do calendário de recuperação; executar na ordem das dependências.

## Critérios de aceite

- [ ] Resolver 3188/1282 com logs.
- [ ] ambiente início/fim registrado.
- [ ] lotes sem duplicação.
- [ ] calibração identificada.

## Testes

T02,T09,T16. Referência detalhada em ../PLANO_TESTES.md.

## Evidências exigidas

CSV bruto, condições, estatísticas e hash da configuração. Marcar explicitamente execução simulada ou física e identificar versão/configuração.

## Integração

Revisão por outro integrante e critérios de ../PLANO_IMPLEMENTACAO.md. Contratos propostos devem ser aprovados antes da atuação física. Nenhuma publicação remota autorizada nesta etapa.
