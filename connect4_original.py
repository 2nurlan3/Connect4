import http.server
import json
import socketserver
import webbrowser

ROWS=6
COLS=7

def make_board():
 return [["." for _ in range(COLS)] for _ in range(ROWS)]

def drop_disc(b,col,p):
 for r in range(ROWS-1,-1,-1):
  if b[r][col]==".":
   b[r][col]=p
   return r
 return -1

def is_winner(b,p):
 for r in range(ROWS):
  for c in range(COLS-3):
   if b[r][c]==p and b[r][c+1]==p and b[r][c+2]==p and b[r][c+3]==p:return True
 for r in range(ROWS-3):
  for c in range(COLS):
   if b[r][c]==p and b[r+1][c]==p and b[r+2][c]==p and b[r+3][c]==p:return True
 for r in range(ROWS-3):
  for c in range(COLS-3):
   if b[r][c]==p and b[r+1][c+1]==p and b[r+2][c+2]==p and b[r+3][c+3]==p:return True
 for r in range(3,ROWS):
  for c in range(COLS-3):
   if b[r][c]==p and b[r-1][c+1]==p and b[r-2][c+2]==p and b[r-3][c+3]==p:return True
 return False

def is_full(b):
 return all(b[0][c]!="." for c in range(COLS))

STATE={"board":make_board(),"turn":"X","status":"Player X turn","over":False}

HTML_PAGE="""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Connect 4 (Original Server)</title>
<style>
body{font-family:Arial,sans-serif;background:#111;color:#eee;text-align:center;padding:30px;}
.board{display:inline-grid;grid-template-columns:repeat(7,60px);gap:6px;background:#1e40af;padding:12px;border-radius:10px;}
.cell{width:60px;height:60px;background:#0f172a;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:bold;}
.X{color:#ef4444;}.O{color:#facc15;}
.btns{margin-bottom:12px;display:inline-grid;grid-template-columns:repeat(7,60px);gap:6px;}
button{padding:8px;font-size:16px;cursor:pointer;}
.reset{margin-top:16px;padding:10px 20px;}
</style>
</head>
<body>
<h2>Connect 4 (Original - Server)</h2>
<div id="status"></div><br>
<div class="btns">
<button onclick="move(0)">0</button><button onclick="move(1)">1</button><button onclick="move(2)">2</button><button onclick="move(3)">3</button><button onclick="move(4)">4</button><button onclick="move(5)">5</button><button onclick="move(6)">6</button>
</div><br>
<div id="board" class="board"></div><br>
<button class="reset" onclick="resetGame()">Restart</button>
<script>
async function render(data){
 document.getElementById("status").innerText=data.status;
 const b=document.getElementById("board");b.innerHTML="";
 for(let r=0;r<6;r++){for(let c=0;c<7;c++){
  const v=data.board[r][c];
  const d=document.createElement("div");
  d.className="cell "+(v!=="."?v:"");
  d.innerText=v==="."?"":v;
  b.appendChild(d);
 }}
}
async function move(col){
 const res=await fetch("/move?col="+col);
 render(await res.json());
}
async function resetGame(){
 const res=await fetch("/reset");
 render(await res.json());
}
fetch("/state").then(r=>r.json()).then(render);
</script>
</body>
</html>"""

class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path=="/" or self.path.startswith("/?"):
   body=HTML_PAGE.encode("utf-8")
   self.send_response(200)
   self.send_header("Content-Type","text/html; charset=utf-8")
   self.send_header("Content-Length",str(len(body)))
   self.end_headers()
   self.wfile.write(body)
  elif self.path=="/state":
   self._json(STATE)
  elif self.path=="/reset":
   STATE["board"]=make_board()
   STATE["turn"]="X"
   STATE["over"]=False
   STATE["status"]="Player X turn"
   self._json(STATE)
  elif self.path.startswith("/move"):
   try:
    q=self.path.split("?",1)[1]
    col=int(dict(item.split("=") for item in q.split("&") if "=" in item).get("col","-1"))
   except Exception:
    col=-1
   if not STATE["over"]:
    if col<0 or col>=COLS:
     STATE["status"]="Invalid column! Choose 0-6."
    else:
     r=drop_disc(STATE["board"],col,STATE["turn"])
     if r==-1:
      STATE["status"]="Column full! Try another."
     elif is_winner(STATE["board"],STATE["turn"]):
      STATE["status"]="Player "+STATE["turn"]+" wins!"
      STATE["over"]=True
     elif is_full(STATE["board"]):
      STATE["status"]="Game is a draw!"
      STATE["over"]=True
     else:
      STATE["turn"]="O" if STATE["turn"]=="X" else "X"
      STATE["status"]="Player "+STATE["turn"]+" turn"
   self._json(STATE)
  else:
   self.send_response(404)
   self.end_headers()

 def _json(self,payload):
  raw=json.dumps(payload).encode("utf-8")
  self.send_response(200)
  self.send_header("Content-Type","application/json")
  self.send_header("Content-Length",str(len(raw)))
  self.end_headers()
  self.wfile.write(raw)

 def log_message(self,format,*args):
  pass

def run_server(port=8000):
 with socketserver.TCPServer(("0.0.0.0",port),Handler) as httpd:
  url=f"http://localhost:{port}"
  print("Server running at",url)
  try:
   webbrowser.open(url)
  except Exception:
   pass
  httpd.serve_forever()

if __name__=="__main__":
 run_server()
