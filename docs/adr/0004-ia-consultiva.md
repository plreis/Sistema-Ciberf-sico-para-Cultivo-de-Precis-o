# ADR 0004 — IA consultiva, fora do laço de proteção

Status: aceita (18/11/2026), Etapa III, parâmetro P21.

**Contexto.** A disciplina pede uma aplicação de IA com área definida. Modelos treinados com poucas semanas de dados de uma planta podem errar, e um erro não pode acionar a bomba nem impedir um desligamento.

**Decisão.** A IA (previsão de secagem e detecção de anomalias) roda no notebook e publica recomendações em MQTT e no bloco consultivo Modbus (HR 64–67). O firmware não usa esses valores em proteções ou acionamentos.

**Consequências.** + segurança preservada; + a IA é avaliada com métricas próprias (MAE, detecção de falhas provocadas); − o benefício da IA aparece para o operador, não como automação direta. Evolução: TinyML no ESP32 (RX-02) só depois da validação.
