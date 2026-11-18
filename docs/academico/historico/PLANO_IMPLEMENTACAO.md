# SCCP — plano colaborativo

Proposta de responsáveis, sujeita à confirmação de Pedro, Vitor e Marcos. Data de elaboração: 17/11/2026. Tickets locais são minutas para futura publicação autorizada. Nenhuma branch ou issue remota foi criada.

## Prioridade

1. Recuperar Etapa III e conferir submissões I/II; organizar Etapa IV pelo peso de até 30% e confirmar prazo.
2. Fechar inventário elétrico, contratos e baseline.
3. Validar sensores e atuadores em baixa tensão.
4. Entregar caminhos completos de aquisição, controle, comunicação, visualização e histórico.
5. Integrar extensões somente após definir obrigatoriedade com o professor.

## Equipe

Pedro coordena hardware, arquitetura, calibração, integração e recuperação documental. Vitor assume firmware e testes de controle. Marcos assume comunicação, mapa Modbus e SCADA. Cada documento acadêmico recebe revisão dos três antes do envio. Responsável por ticket é o ponto de coordenação; revisão cruzada é obrigatória na proposta de trabalho.

## Dependências e fronteira inicial

- SCCP-01 (documentos) pode avançar imediatamente.
- SCCP-02 (inventário/baseline) pode avançar imediatamente.
- SCCP-03 (contratos e simulador) pode avançar com valores simulados enquanto a elétrica é fechada.
- SCCP-04 (temperatura até SCADA) depende de 02 e 03.
- SCCP-05 (calibração e histórico) depende de 02.
- SCCP-06 (bomba protegida até SCADA) depende de 02,03,05.
- SCCP-07 (exaustão até SCADA) depende de 02,03,04.
- SCCP-08 (iluminação até SCADA) depende de 02,03.
- SCCP-09 (integração e apresentação) depende de 04,06,07,08.

Marcos pode iniciar simulador/SCADA com contrato proposto, sem energizar cargas. Vitor pode desenvolver testes de lógica pura. Pedro pode recuperar documentos e levantar hardware. Implementação física requer contrato aprovado e montagem liberada.

## Regras de integração propostas

- Pedro criará o repositório depois do fechamento dos pré-requisitos. A baseline deve conter fontes, configuração sem segredos, inventário, mapa v1, comandos de build e evidências reais disponíveis.
- Excluir builds, ambientes Python, credenciais e dados pessoais. Logs científicos selecionados entram somente com identificação e autorização do grupo.
- Branch por funcionalidade, PR pequeno e revisão por outro integrante. Tickets listam arquivos propostos para reduzir colisões.
- Vitor é responsável por integração em `main/main.c`; módulos novos devem expor interfaces pequenas e testáveis. Marcos altera adaptador Modbus e configuração SCADA, sem comandar GPIO diretamente.
- Alterações no mapa exigem revisão conjunta, versão e atualização de cliente, testes e documentação no mesmo incremento. Endereços aprovados não são reaproveitados silenciosamente.
- Antes de merge, compilar e executar testes afetados. Se houver mudança de acionamento, anexar a evidência física correspondente ou manter atuação bloqueada até o ensaio.
- Preservar funções já validadas e seus testes. Não reverter trabalho de outro integrante para resolver conflito sem análise do comportamento.
- O prazo de cada ticket depende do calendário de recuperação a confirmar com o professor. As prioridades definem ordem, sem inventar novas datas de entrega.

## Próxima ação individual

**Pedro:** apresentar comprovantes de envio, identificar marcação/pinagem do DS18B20 e módulo de relés, fotografar circuito da bomba, confirmar fonte/carga e escolher estratégia de nível.

**Vitor:** revisar estados e contratos, levantar baseline do firmware e criar testes de aquisição/falha sem ligação de cargas novas.

**Marcos:** comparar instalação disponível de SCADA-LTS/ScadaBR, revisar mapa Modbus, preparar cliente/simulador e sinótico de uma zona com qualidade e histórico.
