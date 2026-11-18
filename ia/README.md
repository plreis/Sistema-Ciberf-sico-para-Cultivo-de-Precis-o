# IA consultiva — área do Pedro (apoio: Marcos)

Requisitos: [REQUISITOS §4](../docs/requisitos/REQUISITOS.md#4-ia-aplicada-ao-manejo-de-irrigação--responsável-pedro-apoio-marcos) (RIA-01..03) · Decisão: [ADR 0004](../docs/adr/0004-ia-consultiva.md) · Testes A01–A02.

- Entrada: histórico SQLite/CSV gravado pelo gateway (RI-07).
- Saída: `sccp/v1/utfpr/zona01/ia/previsao`, `…/ia/anomalia` e o bloco consultivo Modbus HR 64–67.
- **Nunca** escreve em atuadores.
