# RI-03 — evidência de cenários de alarmes no SCADA

Data da sessão: 17/12/2026. Ambiente: SCADA-LTS v2.7.8, simulador Modbus
Docker no mesmo Compose, configuração SCCP importada.

## Resultados observados

| Cenário | Valor/ponto observado | Resultado no SCADA |
|---|---|---|
| `timeout-bomba` | `alarms = 16` | Detector geral ativo; evento urgente “Qualquer alarme ativo” |
| `relogio-invalido` | `alarms = 32`; `clock_valid = 0` | Detector geral ativo; valor inválido visível |
| `luz-nao-confirmada` | `alarms = 128`; `light_q = 2` | Detector geral ativo; qualidade da luz visível |
| `temperatura-alta` | `alarms = 256`; temperatura substrato = `41.0` | Detector geral ativo |
| `temperatura-baixa` | `alarms = 512`; temperatura substrato = `5.0` | Detector geral ativo |
| `normal` | `alarms = 0`; temperatura substrato = `22.9` | Alarmes gerais voltaram ao estado normal |
| Perda de comunicação | `java.net.ConnectException: Connection refused (Connection refused)` | Evento urgente da fonte registrado; retornou ao normal após reinício |

O simulador foi restaurado para `normal` ao final da sessão.

## Cobertura do requisito

Os cenários simulados confirmaram o acionamento do registrador geral `alarms`
pela máscara correspondente e o funcionamento dos detectores existentes. Isso
não substitui uma configuração composta para distinguir todos os nomes
individuais dos bits no SCADA.

Ainda requerem configuração/validação no SCADA:

- alarmes individuais separados por bits: timeout da bomba, relógio, luz,
  temperatura alta/baixa e demais condições;
- reconhecimento persistente de cada evento composto;
- alarmes de nível baixo e sensor falho já têm detecção geral/qualidade
  demonstrada em sessões anteriores, mas devem manter evidências desta sessão;
- perda de comunicação >5 s com tempo registrado e retorno ao normal.

## Evidências

Guardar capturas ou exportação com:

- valor `alarms` e nome do cenário;
- valor dos pontos específicos (`clock_valid`, `light_q`, temperatura);
- evento ativo e “returned to normal”;
- horário da interrupção do simulador e do retorno;
- commit hash e ID de boot da execução;
- resultado aprovado/reprovado/bloqueado.
