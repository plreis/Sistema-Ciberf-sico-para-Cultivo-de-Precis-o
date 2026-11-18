# Controle local com supervisão industrial

Status: aceita como requisito pelo grupo por instrução de Pedro; implementação pendente.

O ESP32 será responsável por aquisição, decisões de atuação e limites operacionais. O notebook oferecerá supervisão e histórico por Modbus TCP. A autonomia local evita que indisponibilidade do notebook ou da rede interrompa as proteções e o controle, ao custo de manter parâmetros e estados essenciais no dispositivo. Comandos remotos serão validados pelo mesmo controlador que executa os comandos locais.
