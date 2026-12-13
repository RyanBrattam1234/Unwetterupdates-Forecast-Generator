from pathlib import Path
from datetime import datetime
import requests, numpy as np, pandas as pd, geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.interpolate import griddata

FORECAST="https://api.open-meteo.com/v1/forecast"
ARCHIVE="https://archive-api.open-meteo.com/v1/archive"
BOUNDARY="https://raw.githubusercontent.com/isellsoap/deutschlandGeoJSON/main/2_bundeslaender/4_niedrig.geo.json"
VARS=["temperature_2m","precipitation","wind_gusts_10m","cape","convective_inhibition","lifted_index"]

def get_data(cfg,date,archive):
 b=cfg["bbox"]; nx,ny=cfg["grid"]["nx"],cfg["grid"]["ny"]
 xx,yy=np.meshgrid(np.linspace(b["west"],b["east"],nx),np.linspace(b["south"],b["north"],ny))
 lon,lat=xx.ravel(),yy.ravel(); allrows=[]
 for start in range(0,len(lon),30):
  ls,ats=lon[start:start+30],lat[start:start+30]
  params={"latitude":",".join(map(str,ats)),"longitude":",".join(map(str,ls)),"hourly":",".join(VARS),"timezone":cfg["timezone"],"wind_speed_unit":"kmh","precipitation_unit":"mm"}
  if archive: params.update(start_date=date,end_date=date)
  else: params.update(forecast_days=cfg["forecast_days"],models="icon_seamless")
  r=requests.get(ARCHIVE if archive else FORECAST,params=params,timeout=90); r.raise_for_status()
  payload=r.json(); payload=payload if isinstance(payload,list) else [payload]
  for item in payload:
   h=item.get("hourly",{}); times=h.get("time",[])
   if not times: continue
   target=date+"T12:00"
   ix=min(range(len(times)),key=lambda i:abs((datetime.fromisoformat(times[i])-datetime.fromisoformat(target)).total_seconds()))
   row={k:(h.get(k) or [None])[ix] for k in VARS}
   allrows.append(row)
 return pd.DataFrame(allrows),lon,lat

def boundaries():
 p=Path(".cache/germany.geo.json"); p.parent.mkdir(exist_ok=True)
 if not p.exists():
  r=requests.get(BOUNDARY,timeout=45); r.raise_for_status(); p.write_bytes(r.content)
 return gpd.read_file(p).to_crs("EPSG:4326")

def build_map(cfg,date,archive,path):
 df,lon,lat=get_data(cfg,date,archive)
 if len(df)!=len(lon): raise RuntimeError(f"Unvollständige API-Antwort: {len(df)}/{len(lon)} Rasterpunkte")
 b=cfg["bbox"]; gx,gy=np.meshgrid(np.linspace(b["west"],b["east"],260),np.linspace(b["south"],b["north"],230))
 states=boundaries()
 fig,axs=plt.subplots(1,2,figsize=(15,9),facecolor="#0b1019")
 for ax,key,title,cmap in [(axs[0],"precipitation","Niederschlag (mm/h)","YlGnBu"),(axs[1],"wind_gusts_10m","Windböen (km/h)","magma")]:
  values=pd.to_numeric(df[key],errors="coerce").to_numpy()
  valid=np.isfinite(values)
  z=griddata((lon[valid],lat[valid]),values[valid],(gx,gy),method="linear")
  im=ax.contourf(gx,gy,z,levels=14,cmap=cmap,alpha=.92)
  states.boundary.plot(ax=ax,color="#d8e0ec",linewidth=.65)
  ax.set(xlim=(b["west"],b["east"]),ylim=(b["south"],b["north"]),title=title)
  ax.set_facecolor("#111a27"); ax.set_aspect("equal"); ax.axis("off")
  ax.title.set_color("white"); fig.colorbar(im,ax=ax,fraction=.035,pad=.02)
 fig.suptitle(("UNWETTERUPDATES · RÜCKBLICK " if archive else "UNWETTERUPDATES · DEUTSCHLAND FORECAST ")+date+" · 12:00",color="white",fontsize=17,fontweight="bold")
 foot="Open-Meteo · Grenzen: deutschlandGeoJSON · "+("Historische Reanalyse, kein Stationsmesswert und keine echte Forecast-Verifikation" if archive else "Modellbasierte Orientierung, keine amtliche Warnung")
 fig.text(.5,.025,foot,ha="center",color="#ffcc66" if archive else "#aab6c6",fontsize=8)
 fig.savefig(path,dpi=180,bbox_inches="tight",facecolor=fig.get_facecolor()); plt.close(fig)
