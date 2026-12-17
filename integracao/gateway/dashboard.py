"""Read-only SCCP MQTT dashboard with Server-Sent Events."""

from __future__ import annotations

import json
import os
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import paho.mqtt.client as mqtt


MQTT_HOST = os.getenv("SCCP_MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.getenv("SCCP_MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("SCCP_MQTT_USERNAME", "dashboard")
MQTT_TOPIC = os.getenv(
    "SCCP_MQTT_TELEMETRY_TOPIC", "sccp/v1/utfpr/zona01/telemetria"
)
MQTT_PASSWORD = os.getenv("SCCP_MQTT_PASSWORD", "")

lock = threading.Lock()
latest: dict[str, object] = {}
history: deque[dict[str, object]] = deque(maxlen=17280)
subscribers: set[object] = set()


def publish_event(payload: dict[str, object]) -> None:
    with lock:
        subscribers_copy = tuple(subscribers)
        for subscriber in subscribers_copy:
            subscriber.append(json.dumps(payload, ensure_ascii=False))


def on_connect(client, userdata, flags, reason_code, properties) -> None:
    if reason_code != 0:
        raise RuntimeError(f"MQTT connection refused: {reason_code}")
    client.subscribe(MQTT_TOPIC, qos=0)


def on_message(client, userdata, message) -> None:
    global latest
    try:
        payload = json.loads(message.payload.decode("utf-8"))
        with lock:
            latest = payload
            history.append(payload)
        publish_event(payload)
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError) as error:
        print(f"Discarded dashboard telemetry: {error}")


def mqtt_loop() -> None:
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="sccp-dashboard",
        protocol=mqtt.MQTTv311,
    )
    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
    client.loop_forever()


PAGE = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>SCCP Dashboard</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{font-family:Arial,sans-serif;margin:0;background:#f4f6f8;color:#1d2733}
header{background:#17324d;color:white;padding:1rem}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:.75rem;padding:.75rem}
.card{background:white;border-radius:.5rem;padding:.75rem;box-shadow:0 1px 4px #0002}
.alarm{color:#b42318;font-weight:bold}.ok{color:#18794e}.bad{background:#fee2e2}
canvas{width:100%;height:220px;border:1px solid #ccd5df;background:white}
</style></head><body>
<header><h1>SCCP — Dashboard IIoT</h1><div id="status">Aguardando telemetria…</div></header>
<main><section class="grid" id="cards">
<div class="card"><b>Solo</b><div id="solo">—</div></div>
<div class="card"><b>Ar</b><div id="ar">—</div></div>
<div class="card"><b>Substrato</b><div id="substrato">—</div></div>
<div class="card"><b>Luz / nível</b><div id="luz">—</div></div>
<div class="card"><b>Saídas</b><div id="saidas">—</div></div>
<div class="card"><b>Alarmes</b><div id="alarmes">Nenhum</div></div>
</section><section class="card"><h2>Solo — últimas amostras</h2><canvas id="chart"></canvas></section></main>
<script>
const samples=[]; let latestPayload=null;
function draw(){const c=document.getElementById('chart'),ctx=c.getContext('2d');c.width=c.clientWidth;c.height=220;ctx.clearRect(0,0,c.width,c.height);ctx.strokeStyle='#17324d';ctx.beginPath();samples.forEach((v,i)=>{const x=i*(c.width/Math.max(1,samples.length-1));const y=c.height-(v/100)*c.height;i?ctx.lineTo(x,y):ctx.moveTo(x,y)});ctx.stroke();}
function update(p){latestPayload=p;document.getElementById('status').textContent='Última atualização: '+p.ts;document.getElementById('solo').textContent=(p.solo.indice_pct+'% · '+p.solo.q);document.getElementById('ar').textContent=(p.ar.t_c+' °C · '+p.ar.ur_pct+'% · '+p.ar.q);document.getElementById('substrato').textContent=(p.substrato.t_c+' °C · '+p.substrato.q);document.getElementById('luz').textContent=(p.luz.ldr+' · nível '+p.nivel);document.getElementById('saidas').textContent=JSON.stringify(p.saidas);const alarms=p.alarmes||[];document.getElementById('alarmes').innerHTML=alarms.length?alarms.map(a=>'<span class=\"alarm\">'+a+'</span>').join(', '):'<span class=\"ok\">Nenhum</span>';samples.push(p.solo.indice_pct);while(samples.length>288)samples.shift();draw();}
const events=new EventSource('/events');events.onmessage=e=>update(JSON.parse(e.data));fetch('/api/latest').then(r=>r.json()).then(p=>{if(p&&p.ts)update(p)});
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/":
            body = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/latest":
            with lock:
                body = json.dumps(latest).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/events":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            queue: list[str] = []
            with lock:
                subscribers.add(queue)
            try:
                while True:
                    if queue:
                        payload = queue.pop(0)
                        self.wfile.write(f"data: {payload}\n\n".encode("utf-8"))
                        self.wfile.flush()
                    time.sleep(0.2)
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                with lock:
                    subscribers.discard(queue)
            return
        self.send_error(404)

    def log_message(self, format: str, *args) -> None:
        return


def run() -> None:
    threading.Thread(target=mqtt_loop, daemon=True).start()
    port = int(os.getenv("SCCP_DASHBOARD_PORT", "1889"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    run()
