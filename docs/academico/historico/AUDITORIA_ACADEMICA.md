# Auditoria acadêmica do SCCP

Data de referência: 17/11/2026. Equipe atual confirmada: Pedro, Vitor e Marcos. As instruções atuais do grupo prevalecem sobre as propostas anteriores.

## Fontes examinadas

A pasta `/home/plreis/Faculdade/Disciplinas/2026.2/oficina2` contém fontes do Moodle, material de Informática Industrial, documentos sobre OPC, guia SCADA-LTS, `02_models.pdf`, análise, projeto LaTeX, PDF e ZIP da Etapa I. O PDF do Moodle foi extraído integralmente. As páginas 2–5 de `02_models.pdf` foram renderizadas e inspecionadas, pois os quadros Canvas são imagens.

O repositório acadêmico está em `main...origin/main`, com alterações locais em fontes, metadados, PDF, ZIP e registros de validação, além de `02_models.pdf` não rastreado. Esses arquivos foram preservados. A presença de um remoto Git nessa pasta acadêmica preexistente não autoriza criar ou publicar um repositório do SCCP.

## Entregas e risco

| Etapa | Evidência local | Prazo e origem | Situação de envio | Ação |
|---|---|---|---|---|
| I | `entrega/Proposta_Cultivo_de_Precisao.pdf`, ZIP Overleaf e fontes | Usuário informa 16/10. Captura antiga do Moodle mostra 08/10 e extensão até 13/10 | Nenhum comprovante localizado | Conferir Moodle e recuperar recibo antes de reenviar |
| II | Roteiro de estudo no PDF Moodle e guia SCADA; não foi localizado relatório final específico anterior | Usuário informa 29/10, sujeito a “a definir”; captura local mostra `__/10/2026 (a definir)` | Não comprovado | Revisar `ETAPA_II_ESTUDO_SCADA.md` e confirmar situação da tarefa |
| III | Não foi localizado documento final anterior nem recibo | 12/11/2026 23h59, informado pelo usuário; a captura antiga não contém essa etapa | Não comprovado | Primeira prioridade documental, confirmar recebimento tardio e submeter somente após aprovação |
| IV | `02_models.pdf` fornece apoio Canvas; não foi localizado plano anterior | Disponível desde 05/11, conforme usuário; vencimento desconhecido | Não comprovado | Revisar o plano textual e consultar vencimento |

Ausência de recibo nos arquivos examinados significa submissão desconhecida. O Moodle autenticado não foi consultado nesta auditoria.

## Etapa I e alinhamento

O PDF final possui registro de validação em 15/10/2026. Os hashes atuais coincidem com esse registro:

- PDF: `c3114e0fb819f0efe5c7689efc4cd2afec69dd515019f47940cb8ede2b1b292f`.
- ZIP: `c5ab0e44feb884d5a8b6cce3ea8dba2f6291dc9c7e94d9ac6bdcc089811c8ff6`.

A conferência de hashes confirma a identidade dos artefatos com o registro local, sem demonstrar envio. O texto contempla título, sistema, instrumentação, ESP32/FreeRTOS, viabilidade de evolução industrial, Modbus TCP, SCADA-LTS e interfaces. A autoria completa existente é Pedro Lucas dos Reis Silva, Vitor Hugo Leite Arruda de Oliveira e Marcos Tadao Shoji.

A proposta anterior amplia o projeto para umidificador, VPD, iluminação, LoRa e Isolation Forest. O recorte atual precisa priorizar irrigação, DS18B20, exaustão por relé, iluminação por relé e supervisão. DS18B20 mede temperatura; o cálculo de VPD permanece dependente de sensor de umidade do ar. A inclusão das demais tecnologias na proposta não demonstra implementação.

## Exigências confirmadas no material local

O Moodle apresenta SCADA, redes industriais, aplicação de IA e IIoT/LoRa/LoRaWAN entre as tecnologias dos projetos. A Etapa I exige protocolo industrial e sugere OPC. A interface IIoT com dashboard aparece com a expressão “caso deseje”. Essa diferença de redação exige confirmação do professor sobre quais demonstrações são obrigatórias. Modbus TCP atende à categoria de protocolo industrial, mas a aceitação específica e eventual demonstração OPC devem ser confirmadas.

O roteiro da Etapa II pede acesso, instalação, desenvolvimento, conectividade, aquisição/monitoramento/controle e esboço da aplicação. O documento preparado cobre o estudo e o plano de implementação. A execução física e a instalação operacional do SCADA ainda exigem evidências.

## Avaliação e prioridade

Os pesos de até 30% para plano de negócios, 20% para apresentações/arguições, 20% para relatórios parciais e 30% para relatório final/banca, assim como a nota mínima 60, estão presentes na captura local. A nota é individual. Não há evidência de notas obtidas.

A ordem recomendada é recuperar III, conferir I/II, concluir o plano IV em paralelo à definição da arquitetura e preparar evidências para apresentação e relatório final. O plano IV merece prioridade alta pelo peso de 30%, sem postergar a entrega III já vencida.

## Verificações pendentes com Pedro

1. Quais etapas constam como enviadas e quais recibos podem ser recuperados?
2. Qual é o prazo atual da IV e a política de recebimento tardio da III?
3. O professor exige demonstração de OPC, IA e LoRa, ou aceita especificação e justificativa de escopo?

Nenhum documento foi enviado ao Moodle nesta execução.
