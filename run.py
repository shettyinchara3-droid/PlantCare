import importlib.util,subprocess,sys,threading,time,webbrowser
from pathlib import Path
p=Path(__file__).resolve().parent
if importlib.util.find_spec("flask") is None: subprocess.check_call([sys.executable,"-m","pip","install","-r",str(p/"requirements.txt")])
def openit(): time.sleep(1.3); webbrowser.open("http://127.0.0.1:5000")
threading.Thread(target=openit,daemon=True).start()
from app import app
app.run(host="127.0.0.1",port=5000,debug=False)
