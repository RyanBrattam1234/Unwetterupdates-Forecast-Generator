from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import json
from engine import build_map

ROOT=Path(__file__).parent
cfg=json.loads((ROOT/"config.json").read_text())
out=ROOT/"docs"/"maps"
out.mkdir(parents=True,exist_ok=True)
today=datetime.now(ZoneInfo(cfg["timezone"])).date()
build_map(cfg,today.isoformat(),False,out/"forecast.png")
build_map(cfg,(today-timedelta(days=2)).isoformat(),True,out/"verification-proxy.png")
meta={"generated":datetime.now(ZoneInfo(cfg["timezone"])).isoformat(),"forecast":"maps/forecast.png","verification":"maps/verification-proxy.png","note":"Die Rückblickkarte nutzt historische Open-Meteo-Daten als Reanalyse-Proxy, keine Stationsmessungen und keine echte Modellverifikation."}
(ROOT/"docs"/"status.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print("Karten erfolgreich erstellt.")
