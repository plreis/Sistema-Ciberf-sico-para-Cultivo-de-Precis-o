# RI-09 — evidência de interoperabilidade OPC UA

Este roteiro registra uma sessão com um segundo cliente OPC UA. Não marque
RI-09 como concluído apenas por navegação ou leitura local; o aceite exige
evidência do cliente externo.

## Pré-condições

- Gateway/servidor OPC UA iniciado em `opc.tcp://<IP-do-notebook>:4840/sccp`.
- Usuário `operador` configurado e senha mantida fora do Git.
- Simulador ou ESP32 acessível ao servidor.
- Cliente OPC UA externo instalado (preferencialmente Elipse E3 Demo).
- Capturas realizadas sem senhas ou outros dados secretos.

## Sessão mínima

1. Conectar ao endpoint anônimo e registrar que o servidor recusa a sessão.
2. Conectar com `operador` e observar que a sessão autenticada é aceita.
3. Navegar em `Objects > SCCP > Sistema` e ler `Estado`, `Alarmes`,
   `BootId`, `RelogioValido` e `ComunicacaoOk`.
4. Navegar em `Objects > SCCP > Zona01` e observar ao menos uma variável de
   solo, ar, substrato e nível.
5. Configurar assinatura/subscription em uma variável que muda no simulador.
6. Chamar `SCCP > Metodos > SolicitarIrrigacao(duracao_s)` com usuário
   autorizado e registrar resultado/código.
7. Repetir o método sem usuário autorizado ou com usuário inválido e registrar
   a negativa.

## Evidências a anexar

- Captura do endpoint descoberto pelo cliente.
- Captura da árvore `SCCP/Sistema` e `SCCP/Zona01`.
- Captura da subscription com pelo menos uma atualização.
- Captura do método autenticado e do resultado.
- Captura da tentativa não autorizada.
- Nome/versão do cliente e sistema operacional.
- Data/hora, commit do repositório e endereço IP usado.
- Resultado: aprovado, reprovado ou bloqueado.

## Atual do repositório

- O servidor próprio foi testado com um cliente Python asyncua: leitura
  autenticada e `SolicitarIrrigacao` passaram.
- Acesso anônimo foi recusado.
- Ainda não há evidência de Elipse E3 ou outro cliente industrial externo.
