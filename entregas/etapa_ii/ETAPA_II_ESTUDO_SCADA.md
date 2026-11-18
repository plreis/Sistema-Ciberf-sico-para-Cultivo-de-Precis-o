# Etapa II — Estudo de supervisão, controle e aquisição de dados

**SCCP — Sistema Ciberfísico para Cultivo de Precisão**  
Oficina de Integração 2 — UTFPR — Professor Wagner Endo  
Equipe: Pedro, Vitor e Marcos — 17/11/2026

## Objetivo e alcance

Apresenta-se o estudo de ferramenta supervisória para uma zona de cultivo com ESP32, sensor capacitivo de substrato, temperatura DS18B20, bomba, exaustão e iluminação. O estudo define instalação, conectividade e desenvolvimento da aplicação. A instalação operacional e a comunicação com o controlador ainda precisam ser demonstradas em bancada.

## Comparação das ferramentas

| Critério | SCADA-LTS | ScadaBR | Consequência para o SCCP |
|---|---|---|---|
| Acesso | Aplicação web, código aberto e multiplataforma | Software livre para supervisão e aquisição | Operação pelo navegador no notebook |
| Comunicação | Documentação apresenta Modbus TCP/IP | Documentação apresenta Modbus TCP, RTU e outros protocolos | Ambos permitem estudar integração industrial do controlador |
| Instalação | Repositório, wiki e opção Docker documentados | Instalação deve seguir distribuição e documentação oficial escolhida | Fixar versão e registrar dependências antes do ensaio |
| Desenvolvimento | Fontes de dados, pontos, listas, vistas e alarmes | Configuração de aquisição, supervisão e visualização | Implementar um pequeno conjunto de tags primeiro |
| Decisão | Mantido como escolha proposta, já presente no memorial | Alternativa de contingência e comparação acadêmica | Confirmar a escolha por um ensaio reproduzível |

As capacidades descritas decorrem das fontes oficiais consultadas. A instalação local específica ainda será avaliada. [SCADA-LTS](https://github.com/SCADA-LTS/Scada-LTS), [wiki](https://github.com/SCADA-LTS/Scada-LTS/wiki), [ScadaBR](https://scadabr.org/).

## Instalação e desenvolvimento previstos

O notebook hospedará o SCADA e sua persistência. A implantação deverá selecionar uma versão estável, registrar tag ou digest da imagem e seguir as dependências da distribuição escolhida. Em Docker, volumes persistentes guardarão banco e configuração. Credenciais de administração serão alteradas na primeira configuração e o acesso ficará restrito à rede de ensaio. O conjunto de configuração exportado e o procedimento de restauração integrarão a evidência da instalação.

O desenvolvimento começará por uma fonte de dados Modbus IP apontada a um simulador. Após a validação das escalas e dos estados, o endereço será substituído pelo ESP32. Isso permite desenvolver o sinótico enquanto a pinagem e a alimentação dos novos dispositivos são confirmadas. A documentação oficial organiza o trabalho em instalação, fonte de dados, pontos, monitoramento, visualização e alarmes. [Guia oficial](https://github.com/SCADA-LTS/Scada-LTS/wiki).

## Conectividade e controle

A arquitetura proposta utiliza o ESP32 como servidor Modbus TCP e o SCADA como cliente na rede local. A tabela de registradores será versionada e incluirá unidades, escala, permissões, qualidade e antiguidade. A escrita de comando será validada pelo controlador antes de produzir atuação física.

O conjunto inicial de pontos deverá incluir:

| Ponto | Representação proposta | Uso |
|---|---|---|
| Temperatura | °C com escala documentada e bit de qualidade | Exibição e alarme térmico |
| Substrato | ADC bruto, índice relativo e estado de calibração | Tendência e irrigação |
| Bomba, cooler, iluminação | Comando solicitado e estado lógico aplicado | Supervisão da atuação |
| Conexão e sensores | Última atualização, qualidade e falha | Sinalizar dado inválido ou antigo |
| Limites | Umidade, temperatura/histerese e duração máxima | Configuração validada |
| Fotoperíodo | Início/fim e validade do relógio | Controle de iluminação |

A perda do notebook não deverá interromper o controle local. A perda de comunicação deverá produzir indicação de qualidade no SCADA, preservando o último valor apenas como histórico. Uma medida antiga não será apresentada como atual. O comando manual terá prazo e continuará sujeito aos intertravamentos.

## Esboço da aplicação

A tela principal conterá uma zona, a temperatura, o índice do substrato, gráficos recentes, os três estados de atuadores e um resumo de falhas. A configuração terá permissões próprias. Uma vista de histórico permitirá relacionar irrigação, leitura posterior do substrato e mudanças de parâmetros. Alarmes previstos incluem sensor inválido, comunicação perdida, falta de água, limite de duração da bomba e relógio inválido.

```mermaid
flowchart LR
    S[Sensores] --> C[ESP32: aquisição e controle]
    C --> A[Bomba, exaustão e iluminação]
    C <-->|Modbus TCP| H[SCADA-LTS]
    H --> D[Histórico e alarmes]
    O[Operador] -->|Comandos autorizados| H
```

## OPC e demais integrações

O roteiro sugere OPC como protocolo industrial e fornece um simulador MatrikonOPC. A proposta atual utiliza Modbus TCP. Se o professor exigir uma demonstração OPC, será avaliado um gateway OPC UA no notebook e um cliente de teste. Essa ponte exigirá validação de leitura, qualidade e escrita protegida. O suporte de um produto a OPC clássico não será considerado automaticamente suporte a OPC UA.

IA e telemetria LoRa terão seu caráter obrigatório confirmado com o professor. A primeira demonstração do SCADA poderá usar valores simulados explicitamente identificados, seguida da substituição por sensores e atuadores reais.

## Plano de verificação

| Ensaio | Procedimento | Critério de aceite | Evidência |
|---|---|---|---|
| Instalação | Iniciar, autenticar e reiniciar o serviço | Configuração e histórico persistem | Versões, log e captura |
| Leitura | Publicar temperatura e ADC conhecidos | Escala, unidade e sinal corretos | Valores do servidor e do SCADA |
| Escrita | Enviar comando válido e outro fora do limite | Aceitação do válido e rejeição do inválido | Registro de comando e retorno |
| Desconexão | Interromper o enlace | Qualidade desatualizada e controle local mantido | Linha temporal e log |
| Alarmes | Provocar falha simulada e depois controlada | Alarme aparece e reconhecimento é registrado | Histórico de eventos |
| Recuperação | Restaurar conexão e reiniciar notebook | Dados recentes retornam sem acionamento indevido | Registro de recuperação |

Esses ensaios constituem trabalho planejado. Não foi apresentada nesta versão evidência de execução integrada ESP32–SCADA.

## Referências

- ENDO, Wagner. Curso Oficina de Integração 2, captura local do Moodle, roteiro da Etapa II.
- SCADA-LTS. *Getting Started*, PDF fornecido na pasta acadêmica.
- SCADA-LTS. [Repositório e documentação](https://github.com/SCADA-LTS/Scada-LTS). Consulta em 17/11/2026.
- SCADABR. [Página oficial](https://scadabr.org/). Consulta em 17/11/2026.
