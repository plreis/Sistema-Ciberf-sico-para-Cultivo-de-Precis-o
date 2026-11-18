# Como trabalhamos no SCCP

## Fluxo

1. Pegue uma **issue** atribuída a você (ou peça uma ao arquiteto). Leia os requisitos e testes citados.
2. Crie uma branch a partir da `main`: `feat/<id>-descricao`, `fix/<id>-descricao` ou `docs/<id>-descricao`. Exemplo: `feat/rf06-irrigacao-pulsos`.
3. Commits pequenos, em português, no imperativo: `Adiciona histerese do exaustor (RF-07)`.
4. Abra um **Pull Request** cedo (rascunho vale), usando o template. Ligue o PR à issue com `Closes #N`.
5. **Revisão obrigatória** de outro integrante. Mudança em contrato (`docs/arquitetura/*`) ou pinagem exige revisão do arquiteto (Pedro).
6. Merge só com: build passando, testes citados na issue passando e documentação atualizada.

## Regras que não se negociam

- **Contratos primeiro.** Firmware, SCADA, gateway e simulador seguem `CONTRATO_MODBUS.md` + `mapa_modbus_v1.csv`. Precisou mudar? PR no contrato **antes**, revisado pelos três.
- **Segurança elétrica.** Nada de 127/220 V na bancada. Nenhuma carga nova energizada sem o checklist de `PINAGEM.md` §5.
- **O ESP32 é dono das saídas.** Nenhum cliente (SCADA, Node-RED, IA) escreve direto em atuador. Tudo passa pelo bloco de comando e pelos intertravamentos.
- **Sem segredos no git.** Wi-Fi, senhas do broker, usuários do SCADA e tokens ficam em `menuconfig`/NVS, `.env` ou nas credenciais do Node-RED. Commitou sem querer? Avise na hora: o segredo deve ser **trocado**, porque apagar o commit não basta.
- **Evidência ou não aconteceu.** Ensaio sem *commit hash*, `boot_id` e data não conta para o relatório.
- **Qualidade da medida.** Nunca mostrar dado inválido como valor normal, em nenhuma camada.

## Padrões de código

- C (ESP-IDF v6.1): `clang-format` com o `.clang-format` do `firmware/`, `-Wall` sem warnings novos, lógica de decisão em `components/sccp_core` (testável no computador).
- Python: Python 3.11+, `ruff` para lint e formatação, dependências fixadas em `requirements.txt`.
- Node-RED: exportar `flows.json` sem credenciais; versões dos nós fixadas em `package.json`.

## Onde colocar evidências

`docs/evidencias/<tema>/AAAA-MM-DD_<descricao>.<ext>`, com um `.md` curto ao lado explicando o ensaio (condições, versão, resultado).
