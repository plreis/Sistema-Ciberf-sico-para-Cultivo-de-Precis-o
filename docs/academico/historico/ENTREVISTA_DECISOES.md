# Entrevista com documentos — rodada 1

A referência de requisitos é a instrução de Pedro de 17/11/2026. O material anterior será usado como evidência histórica. Skills grill-with-docs, grilling e domain-modeling encontradas localmente; nenhuma instalação necessária.

## Respostas já fornecidas

- Equipe: Pedro, Vitor e Marcos. Distribuição inicial proposta, sujeita ao aceite dos integrantes.
- ESP32 DevKit V1, ESP-IDF e FreeRTOS.
- DS18B20 fornecido pelo professor, exclusivo para temperatura.
- Relé 1: exaustão. Relé 2: iluminação.
- Controle local obrigatório; supervisório não contorna proteções.
- Sem publicação remota, submissão ao Moodle ou alteração de conexões físicas nesta execução.
- Prioridade documental: Etapa III, auditoria I/II e estrutura IV.

## Fronteira de decisões e fatos externos

1. Há comprovante de submissão das etapas I, II ou III? Recomendação: preservar o comprovante e registrar data real; até encontrá-lo, situação de envio desconhecida.
2. O professor exige demonstração funcional de OPC, IA e LoRa/LoRaWAN? Recomendação: solicitar esclarecimento por tópico e registrar a resposta antes de alocar implementação.
3. Há alimentação, pinagem e avaliação elétrica confirmadas para DS18B20 e relés? Recomendação: concluir inventário e ensaio de baixa tensão antes de habilitar saídas.
4. Os integrantes aceitam a divisão proposta? Recomendação: Pedro integra e valida hardware, Vitor implementa firmware e Marcos integra comunicação/supervisório; revisão acadêmica compartilhada.

Respostas desta rodada: aguardando usuário. A documentação prossegue com pendências explícitas conforme sua autorização.

## Próximas rodadas, após as respostas

- Contrato temporal: período de aquisição, validade da leitura, limites operacionais e retenção de histórico.
- Estado seguro da exaustão diante de perda da temperatura; comportamento da iluminação sem hora válida.
- Calibração e ensaios físicos: condições de 3188/1282, bomba, reservatório e sensor de nível.
- Avaliação acadêmica: critérios de demonstração, prazo IV e autoria completa para publicação.
- Integração: disponibilidade do notebook, ferramenta SCADA e versão testável, acesso e permissões de operação.
