# Created and owned by Shoukhin.
"""Render an offline speed-test dashboard from normalized observations."""
import argparse
from datetime import datetime,timezone,timedelta
from html import escape
import json
import math
from statistics import median

def integer(value,low,high):
    if type(value) is not int or not low<=value<=high:raise ValueError("invalid integer")
    return value

def optional(value,maximum):
    if value is None:return None
    if type(value) not in (int,float) or not 0<=value<=maximum or not math.isfinite(value):
        raise ValueError("invalid optional measurement")
    return float(value)

def normalize(data):
    if not isinstance(data,dict):raise ValueError("object required")
    samples=data.get("samples")
    if not isinstance(samples,list) or not 1<=len(samples)<=10000:
        raise ValueError("invalid sample list")
    rows=[];last=-1
    for x in samples:
        if not isinstance(x,dict):raise ValueError("invalid observation")
        at=integer(x.get("at"),0,253402300799)
        if at<=last:raise ValueError("timestamps must strictly increase")
        last=at
        rows.append({"at":at,"download_bps":integer(x.get("download_bps"),0,10**15),
                     "upload_bps":integer(x.get("upload_bps"),0,10**15),
                     "latency_ms":optional(x.get("latency_ms"),10**9),
                     "loss_percent":optional(x.get("loss_percent"),100)})
    return rows

def fmt(value,unit=""):
    return "Not measured" if value is None else f"{value:,.2f}"+unit

def render(data):
    rows=normalize(data)
    max_rate=max(1,max(max(r["download_bps"],r["upload_bps"]) for r in rows))
    med_down=median(r["download_bps"] for r in rows)/10**6
    med_up=median(r["upload_bps"] for r in rows)/10**6
    lats=[r["latency_ms"] for r in rows if r["latency_ms"] is not None]
    losses=[r["loss_percent"] for r in rows if r["loss_percent"] is not None]
    out=["<!doctype html>",'<html lang="en"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>Speed-test report</title>',
         "<style>body{font:16px system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;background:#f8fafc;color:#17212e}h1{margin-bottom:.5rem}table{border-collapse:collapse;width:100%;background:white}td,th{padding:.65rem;text-align:left;border-bottom:1px solid #d6dee9}th{background:#edf2f8}.bar{height:.45rem;background:#d8e5f1;margin-top:.3rem}.fill{height:100%;background:#275f95}.up{background:#26764d}.wrap{overflow:auto}.summary{display:flex;gap:1rem;flex-wrap:wrap}.summary p{padding:1rem;background:white;border:1px solid #d6dee9}</style></head><body>",
         "<h1>Speed-test report</h1><p>Offline summary of supplied measurements. Mbps uses decimal units.</p>",
         '<div class="summary">',
         f"<p>Samples: <strong>{len(rows)}</strong></p>",
         f"<p>Median download: <strong>{fmt(med_down,' Mbps')}</strong></p>",
         f"<p>Median upload: <strong>{fmt(med_up,' Mbps')}</strong></p>",
         f"<p>Median latency: <strong>{fmt(median(lats) if lats else None,' ms')}</strong></p>",
         f"<p>Median loss: <strong>{fmt(median(losses) if losses else None,'%')}</strong></p>",
         '</div><p>Throughput bars share one scale across download and upload. Optional measurements may be absent.</p>',
         '<div class="wrap"><table><caption>Recorded observations</caption><thead><tr><th scope="col">UTC time</th><th scope="col">Download</th><th scope="col">Upload</th><th scope="col">Latency</th><th scope="col">Loss</th></tr></thead><tbody>']
    for row in rows:
        ts=(datetime(1970,1,1,tzinfo=timezone.utc)+timedelta(seconds=row["at"])).isoformat()
        cells=[]
        for key,cl in (("download_bps",""),("upload_bps"," up")):
            value=row[key]
            percent=value*100/max_rate
            cells.append(f'<td>{fmt(value/10**6," Mbps")}<div class="bar" aria-hidden="true"><div class="fill{cl}" style="width:{percent:.3f}%"></div></div></td>')
        out.append("<tr><td>"+escape(ts)+"</td>"+"".join(cells)+"<td>"+fmt(row["latency_ms"]," ms")+"</td><td>"+fmt(row["loss_percent"],"%")+"</td></tr>")
    out.append("</tbody></table></div><p>Created and owned by Shoukhin.</p></body></html>")
    return "\n".join(out)+"\n"

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as f:data=json.load(f)
        print(render(data),end="")
    except (OSError,ValueError,OverflowError):p.error("invalid dashboard measurements")
if __name__=="__main__":main()
