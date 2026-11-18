# ADR 0005 — Limite de tensão da bomba em hardware

Status: aceita (18/11/2026).

**Contexto.** A bancada alimentava a bomba de 9 V com a fonte de 19 V do notebook, limitando só o duty cycle (≈ 47 %). Os pulsos continuavam em 19 V, e uma falha de firmware ou um gate flutuando no boot aplicaria 19 V contínuos.

**Decisão.** Buck dedicado de 9 V para a bomba, MOSFET *logic-level* com pull-down de 10 kΩ e diodo de roda livre. O PWM só modula abaixo do limite físico. Ver PINAGEM.md §3.

**Consequências.** + falha de software não sobretensiona a bomba; + estado seguro no reset por hardware; − um conversor a mais na lista de materiais (≈ R$ 12).
