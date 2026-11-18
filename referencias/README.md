# Artigos Científicos de Referência para o Projeto

Esta pasta contém artigos científicos em texto completo (*open-access*) que fundamentam tecnicamente a arquitetura de **Cultivo de Precisão com ESP32, Sensores Capacitivos de Umidade, Automação em Malha Fechada e Conectividade IIoT / Nuvem**.

---

### 1. `TinyML_IoT_Irrigacao_Precisao_ESP32.pdf`
* **Título:** *TinyML-Enabled IoT for Sustainable Precision Irrigation*
* **Repositório:** arXiv (2601.13054)
* **Relevância para o Projeto:**
  - Demonstra a viabilidade de controle em malha fechada rodando diretamente na **borda (*edge*) com microcontrolador ESP32**.
  - Utiliza sensores capacitivos de umidade do solo, temperatura e umidade relativa do ar.
  - Comprova a resiliência do sistema operando de forma autônoma sem dependência contínua de conexão com a nuvem para decisões críticas de irrigação.

---

### 2. `IoT_Smart_Irrigation_ESP32_Cloud.pdf`
* **Título:** *An IoT-Based Smart Plant Monitoring and Irrigation System with Real-Time Environmental Sensing, Automated Alerts, and Cloud Analytics*
* **Repositório:** arXiv (2601.15830)
* **Relevância para o Projeto:**
  - Descreve a arquitetura fim-a-fim de coleta em tempo real no ESP32 e sincronização com dashboards em nuvem e alertas automáticos.
  - Alinha-se diretamente com o bloco de **IIoT, Dashboard e Notificações (WhatsApp/Baileys/Supabase)** desenhado no diagrama do projeto.

---

### 3. `Smart_Autonomous_Irrigation_ESP32.pdf`
* **Título:** *Development of a Smart Autonomous Irrigation System Using IoT and AI*
* **Repositório:** arXiv (2506.11835)
* **Relevância para o Projeto:**
  - Aborda o acionamento de atuadores (bombas e válvulas de irrigação) a partir de parâmetros ambientais e de solo coletados via ESP32.
  - Discute a economia hídrica e a caracterização da vazão de água aplicada ao solo em sistemas de irrigação localizada (gotejamento/microaspersão).

---

### 4. Artigos Adicionais Recomendados para Citação no Memorial (MDPI Sensors)
* **Sensores Capacitivos:** *Calibration of Low-Cost Capacitive Soil Moisture Sensors for Irrigation Management Applications* (MDPI *Sensors*, 2025, 25(2), 343). DOI: `10.3390/s25020343`.
* **Redes de Sensores e LoRa:** *Soil Water Status Monitoring System with Proximal Low-Cost Sensors and LoRa Technology for Smart Water Irrigation in Woody Crops* (MDPI *Sensors*, 2024, 24(24), 7846). DOI: `10.3390/s24247846`.
