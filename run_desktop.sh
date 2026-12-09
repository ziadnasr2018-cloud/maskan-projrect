#!/usr/bin/env bash
set -e

cd /app/applet

ensure_novnc_index() {
  mkdir -p /usr/share/novnc
  cat > /usr/share/novnc/index.html << 'EOF'
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>MASKAN — Python Desktop GUI</title>
  <style>
    html, body {
      margin: 0;
      padding: 0;
      width: 100%;
      height: 100%;
      background: #F5EBDD;
      overflow: hidden;
      font-family: system-ui, -apple-system, sans-serif;
    }
    #status_bar {
      position: fixed;
      top: 10px;
      left: 50%;
      transform: translateX(-50%);
      background: #FFFFFF;
      color: #49372C;
      border: 1px solid #DFCDBA;
      padding: 6px 14px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 600;
      z-index: 20;
      box-shadow: 0 2px 8px rgba(73,55,44,0.08);
    }
    #screen {
      width: 100%;
      height: 100%;
    }
    #screen, #screen canvas {
      cursor: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='26' height='26' viewBox='0 0 26 26'%3E%3Cpath d='M13 2L2 11h3v11h6v-6h4v6h6V11h3L13 2z' fill='%23C8753D' stroke='%23FFFFFF' stroke-width='2' stroke-linejoin='round'/%3E%3C/svg%3E") 13 2, pointer !important;
    }
  </style>
  <script type="module" crossorigin="anonymous">
    import RFB from './core/rfb.js';

    const statusEl = document.getElementById('status_bar');
    const host = window.location.hostname;
    const port = window.location.port;
    const proto = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const url = `${proto}://${host}${port ? ':' + port : ''}/websockify`;

    function connect() {
      statusEl.textContent = 'Connecting to MASKAN Python Tkinter Desktop...';
      statusEl.style.display = 'block';
      const rfb = new RFB(document.getElementById('screen'), url, {});
      rfb.scaleViewport = true;
      rfb.resizeSession = false;
      rfb.addEventListener('connect', () => {
        statusEl.style.display = 'none';
      });
      rfb.addEventListener('disconnect', () => {
        statusEl.textContent = 'Reconnecting to MASKAN Desktop...';
        statusEl.style.display = 'block';
        setTimeout(connect, 1200);
      });
    }
    connect();
  </script>
</head>
<body>
  <div id="status_bar">Starting MASKAN Desktop GUI...</div>
  <div id="screen"></div>
</body>
</html>
EOF
}

# Self-healing dependency check for fresh container boots
if ! command -v Xvfb >/dev/null 2>&1 \
  || ! command -v x11vnc >/dev/null 2>&1 \
  || ! command -v websockify >/dev/null 2>&1 \
  || ! command -v openbox >/dev/null 2>&1 \
  || ! python3 -c "import tkinter; from PIL import Image, ImageTk" 2>/dev/null; then

  # Bind port 3000 immediately with a warmup page so dev server healthcheck succeeds
  python3 -c '
import http.server, socketserver
HTML = b"""<!doctype html><html><head><meta http-equiv="refresh" content="3"><title>MASKAN Desktop Starting</title>
<style>body{margin:0;height:100vh;display:flex;align-items:center;justify-content:center;background:#F5EBDD;color:#49372C;font-family:system-ui,sans-serif;}
.box{background:#fff;border:1px solid #DFCDBA;padding:24px 32px;border-radius:10px;text-align:center;}h2{margin:0 0 8px;color:#C8753D;}</style></head>
<body><div class="box"><h2>MASKAN — Feel At Home</h2><p>Preparing Python Tkinter desktop runtime... Refreshing automatically.</p></div></body></html>"""
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(HTML)
    def log_message(self, *args): pass
socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("0.0.0.0", 3000), H) as s:
    s.serve_forever()
' &
  WARMUP_PID=$!

  DEBIAN_FRONTEND=noninteractive apt-get update -qq
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
    python3-tk python3-pil python3-pil.imagetk xvfb x11vnc novnc websockify openbox

  kill $WARMUP_PID 2>/dev/null || true
  wait $WARMUP_PID 2>/dev/null || true
fi

ensure_novnc_index

# Clean up any leftover Xvfb / VNC / GUI processes on :99
pkill -f "Xvfb :99" 2>/dev/null || true
pkill -f "x11vnc.*5900" 2>/dev/null || true
pkill -f "python3.*gui\.py" 2>/dev/null || true
pkill -f "openbox" 2>/dev/null || true
rm -f /tmp/.X99-lock /tmp/.X11-unix/X99

# Start virtual X11 display
Xvfb :99 -screen 0 1360x840x24 -ac &
XVFB_PID=$!

export DISPLAY=:99
sleep 1

# Lightweight window manager for Tkinter dialogs and focus
openbox &
sleep 0.5

# Run MASKAN Python Tkinter GUI (auto-restarts if closed)
(
  while kill -0 $XVFB_PID 2>/dev/null; do
    python3 /app/applet/gui.py || true
    sleep 1
  done
) &

# Wait briefly for Tkinter window to appear, then start VNC server (XDamage incremental updates for snappy navigation)
sleep 1.2
x11vnc -display :99 -nopw -listen 127.0.0.1 -rfbport 5900 -forever -shared -wait 8 -defer 8 -bg

# Serve noVNC + WebSocket bridge on port 3000 for preview iframe
exec websockify --web=/usr/share/novnc 0.0.0.0:3000 127.0.0.1:5900
