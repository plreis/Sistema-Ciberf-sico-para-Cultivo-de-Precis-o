# RI-02 — roteiros de telas SCADA

Este roteiro separa o que pode ser configurado no SCADA de uma exportação
reprodutível e o que deve ser registrado como evidência.

## Tendências

Criar uma tendência ou gráfico com, no mínimo:

- índice do solo;
- temperatura do ar;
- umidade relativa do ar;
- VPD;
- temperatura do substrato;
- saídas/atuadores relevantes.

Validar o período visível, a escala, a unidade e a atualização. Anotar o cenário
do simulador usado e exportar uma captura com data/hora visível.

## Alarmes e eventos

Usar a página de alarmes/eventos para verificar:

- evento ativo;
- reconhecimento;
- retorno ao normal;
- persistência no histórico;
- correspondência entre o ponto e o texto do evento.

## Diagnóstico

Criar uma tela ou relatório com:

- idade das amostras: `age_soil`, `age_air`, `age_substrate`;
- identificador de boot: `boot_id_hi` e `boot_id_lo`;
- relógio válido: `clock_valid`;
- comunicação da fonte Modbus;
- sequência/resultado/origem do último comando;
- uptime e sequência do snapshot.

O diagnóstico não deve apresentar “—”/falha como valor normal.

## Parâmetros

O SCADA não deve gravar registradores write-only individualmente. Para os blocos
de configuração, comando, calibração e IA, usar somente uma integração que:

1. leia todos os campos necessários do bloco;
2. valide os limites antes da escrita;
3. solicite confirmação do operador;
4. envie o bloco completo via FC16;
5. confirme o resultado pelo registrador de resposta/estado;
6. registre commit, boot ID e revisão da configuração.

Como orientação inicial, os blocos do contrato são:

- HR 0–15: configuração;
- HR 32–38: comando;
- HR 48–51: calibração;
- HR 64–67: IA consultiva.

Os pontos correspondentes são write-only no JSON e não devem ser usados como
fontes de leitura.

## Evidências mínimas

- captura da tendência com período e unidades;
- captura do diagnóstico;
- captura de um alarme ativo e reconhecido;
- registro do cenário/condição provocada;
- confirmação de que qualidade ruim não aparece como valor normal;
- commit hash e boot ID da execução;
- resultado aprovado/reprovado/bloqueado.
