"""Scheduled BTC provider health checks. Operational health is not legal approval."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
import json, os, hashlib
from pathlib import Path
from typing import Any
import requests

ROOT=Path(__file__).resolve().parent
REGISTRY_PATH=ROOT/"config"/"source_registry.json"
STATE_PATH=ROOT/"data_source_health_state.json"
BINANCE="https://data-api.binance.vision"
COINMETRICS="https://community-api.coinmetrics.io/v4"
TIMEOUT=15
SOSOVALUE_BASE="https://openapi.sosovalue.com/openapi/v1"

def utc_now(): return datetime.now(timezone.utc)
def parse_utc(value):
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None: raise ValueError("Timestamp must include timezone.")
    return parsed.astimezone(timezone.utc)
def load_json(path, default):
    if not path.exists(): return default
    with path.open(encoding="utf-8") as f: return json.load(f)
def save_json(path,payload):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+".tmp")
    with tmp.open("w",encoding="utf-8") as f: json.dump(payload,f,indent=2,sort_keys=True); f.write("\n")
    tmp.replace(path)

def check_binance(session,now):
    r=session.get(f"{BINANCE}/api/v3/time",timeout=TIMEOUT); r.raise_for_status()
    server_ms=r.json().get("serverTime")
    if not isinstance(server_ms,int): raise ValueError("Binance serverTime missing/invalid.")
    server=datetime.fromtimestamp(server_ms/1000,tz=timezone.utc)
    if abs((now-server).total_seconds())>300: raise ValueError("Binance server clock differs by >5 minutes.")
    r=session.get(f"{BINANCE}/api/v3/klines",params={"symbol":"BTCUSDT","interval":"1d","limit":2,"timeZone":"0"},timeout=TIMEOUT); r.raise_for_status()
    rows=r.json()
    if not isinstance(rows,list) or not rows: raise ValueError("No Binance daily BTCUSDT klines.")
    closed_rows=[row for row in rows if isinstance(row,list) and len(row)>=12 and isinstance(row[6],int) and row[6]<server_ms]
    if not closed_rows: raise ValueError("Binance returned no completed daily candle.")
    row=closed_rows[-1]
    if not isinstance(row[0],int): raise ValueError("Binance candle timestamps invalid.")
    close=float(row[4]); volume=float(row[5])
    if close<=0 or volume<0: raise ValueError("Binance candle values outside valid bounds.")
    observed=datetime.fromtimestamp(row[6]/1000,tz=timezone.utc)
    if observed>server+timedelta(minutes=5): raise ValueError("Binance candle timestamp is in the future.")
    age=(server-observed).total_seconds()/3600
    if age>48: raise ValueError(f"Latest Binance daily candle stale ({age:.1f}h).")
    return {"status":"healthy","message":"Binance BTCUSDT daily kline endpoint/schema valid.","latest_observation_at":observed.isoformat(),"observation_age_hours":round(age,2)}

def check_coinmetrics(session,now):
    r=session.get(f"{COINMETRICS}/timeseries/asset-metrics",params={"assets":"btc","metrics":"AdrActCnt,HashRate","frequency":"1d","limit_per_asset":3,"paging_from":"end","sort":"time"},timeout=TIMEOUT); r.raise_for_status()
    payload=r.json(); rows=payload.get("data") if isinstance(payload,dict) else None
    if not isinstance(rows,list) or not rows: raise ValueError("Coin Metrics returned no BTC daily observations.")
    row=rows[-1]
    if not isinstance(row,dict) or str(row.get("asset","btc")).lower()!="btc": raise ValueError("Coin Metrics asset/schema invalid.")
    for metric in ("AdrActCnt","HashRate"):
        if metric not in row: raise ValueError(f"Coin Metrics omitted {metric}.")
        if row[metric] is None: raise ValueError(f"Coin Metrics latest observation has null {metric}.")
        value=float(row[metric])
        if value<0 or value==float("inf") or value!=value: raise ValueError(f"Invalid Coin Metrics {metric}.")
    observed=parse_utc(str(row.get("time","")))
    if observed>now+timedelta(minutes=5): raise ValueError("Coin Metrics observation is in the future.")
    age=(now-observed).total_seconds()/3600
    if age>72: raise ValueError(f"Latest Coin Metrics observation stale ({age:.1f}h).")
    return {"status":"healthy","message":"Coin Metrics BTC daily AdrActCnt/HashRate endpoint/schema valid.","latest_observation_at":observed.isoformat(),"observation_age_hours":round(age,2)}

def check_sosovalue_api(session, api_key):
    if not api_key:
        return {"status":"warning","message":"SOSOVALUE_API_KEY is not configured; authenticated API availability cannot be verified."}
    r=session.get(f"{SOSOVALUE_BASE}/etfs/summary-history",headers={"x-soso-api-key":api_key},params={"symbol":"BTC","country_code":"US","limit":1},timeout=TIMEOUT)
    r.raise_for_status(); payload=r.json()
    rows=payload.get("data") if isinstance(payload,dict) else None
    if not isinstance(payload,dict) or payload.get("code")!=0 or not isinstance(rows,list) or not rows:
        raise ValueError("SoSoValue API smoke check returned an invalid or empty response envelope.")
    required=("date","total_net_inflow","total_value_traded","total_net_assets","cum_net_inflow")
    if not isinstance(rows[0],dict) or any(key not in rows[0] or rows[0][key] is None for key in required):
        raise ValueError("SoSoValue ETF summary-history row is missing required fields.")
    return {"status":"healthy","message":"SoSoValue authenticated ETF summary-history endpoint and response schema are valid."}

def check_legal_documents(session, documents, previous_hashes):
    results=[]; changes=[]
    for doc in documents:
        doc_id=doc["id"]; url=doc["url"]
        try:
            r=session.get(url,headers={"User-Agent":"BTC-Intelligence-Platform-Compliance-Monitor/1.0"},timeout=TIMEOUT); r.raise_for_status()
            if not r.content: raise ValueError("Official document returned an empty body.")
            digest=hashlib.sha256(r.content).hexdigest(); old=previous_hashes.get(doc_id,{})
            changed=bool(old.get("sha256") and old["sha256"]!=digest)
            # A legal review is latched until a human explicitly clears it in persisted state.
            review_latched=old.get("status")=="review_required"
            status="review_required" if changed or review_latched else "healthy"
            item={"id":doc_id,"url":url,"status":status,"sha256":digest,"checked_at":utc_now().isoformat(),"http_status":r.status_code,"content_type":r.headers.get("Content-Type","")}
            if changed: changes.append({"document_id":doc_id,"url":url,"previous_sha256":old.get("sha256"),"current_sha256":digest})
        except Exception as exc:
            item={"id":doc_id,"url":url,"status":"warning","checked_at":utc_now().isoformat(),"message":f"{type(exc).__name__}: {exc}"}
        results.append(item)
    return results,changes

def send_telegram(session,token,chat_id,message):
    r=session.post(f"https://api.telegram.org/bot{token}/sendMessage",json={"chat_id":chat_id,"text":message,"disable_web_page_preview":True},timeout=TIMEOUT); r.raise_for_status()
    if not isinstance(r.json(),dict) or r.json().get("ok") is not True: raise RuntimeError("Telegram did not confirm message delivery.")

def sync_issue(session,token,repo,source_id,provider,status,previous,detail):
    number=previous.get("issue_number")
    headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}
    base=f"https://api.github.com/repos/{repo}/issues"
    if status!="healthy" and not number:
        r=session.post(base,headers=headers,json={"title":f"[Data Health] {provider} is {status.upper()}","body":f"Automated BTC data health alert.\n\nSource: {source_id}\nProvider: {provider}\nStatus: {status}\nDetail: {detail}\nDetected UTC: {utc_now().isoformat()}\n\nAutomatically closed after recovery."},timeout=TIMEOUT); r.raise_for_status()
        return int(r.json()["number"])
    if status=="healthy" and number:
        r=session.patch(f"{base}/{int(number)}",headers=headers,json={"state":"closed","state_reason":"completed","body":f"Source recovered.\n\nSource: {source_id}\nProvider: {provider}\nRecovered UTC: {utc_now().isoformat()}\nLatest check: {detail}"},timeout=TIMEOUT); r.raise_for_status()
        return None
    return number

def run_monitor(session=None,now=None,registry_path=REGISTRY_PATH,state_path=STATE_PATH,env=None):
    client=session or requests.Session(); current=now or utc_now(); environment=env if env is not None else os.environ
    registry=load_json(registry_path,{}); previous_state=load_json(state_path,{"sources":{}}); previous=previous_state.get("sources",{})
    checks={"binance_spot_btcusdt":lambda:check_binance(client,current),"coinmetrics_community_btc":lambda:check_coinmetrics(client,current),"sosovalue_btc_etf":lambda:check_sosovalue_api(client,environment.get("SOSOVALUE_API_KEY","").strip())}
    sources={}; transitions=[]; reports=[]
    for source in registry.get("sources",[]):
        sid=source.get("id")
        if source.get("operational_status")!="active" or sid not in checks: continue
        old=previous.get(sid,{})
        try: result=checks[sid]()
        except Exception as exc: result={"status":"critical","message":f"{type(exc).__name__}: {exc}"}
        status=result["status"]
        record={"status":status,"checked_at":current.isoformat(),"message":result["message"],"latest_observation_at":result.get("latest_observation_at"),"observation_age_hours":result.get("observation_age_hours"),"issue_number":old.get("issue_number")}
        if status!=old.get("status","unknown"):
            transitions.append({"source_id":sid,"provider":source.get("provider",sid),"from":old.get("status","unknown"),"to":status,"message":result["message"]})
        sources[sid]=record
        reports.append({"source_id":sid,"provider":source.get("provider",sid),"status":status,"message":result["message"],"rights_status":source.get("rights_status","unknown")})
    legal_source=next((x for x in registry.get("sources",[]) if x.get("id")=="sosovalue_btc_etf"),{})
    previous_legal=previous_state.get("legal_documents",{})
    legal_results,legal_changes=check_legal_documents(client,legal_source.get("legal_documents",[]),previous_legal)
    legal_state={x["id"]:x for x in legal_results}
    tg_token=environment.get("TELEGRAM_TOKEN","").strip(); tg_chat=environment.get("TELEGRAM_CHAT_ID","").strip()
    gh_token=environment.get("GITHUB_TOKEN","").strip(); repo=environment.get("GITHUB_REPOSITORY","").strip()
    for item in legal_results:
        old=previous_legal.get(item["id"],{}); status=item["status"]; number=old.get("issue_number")
        if status!=old.get("status","unknown"):
            detail=f"Official SoSoValue document status changed to {status}. URL: {item['url']}. {item.get('message','')}"
            if gh_token and repo:
                try: number=sync_issue(client,gh_token,repo,f"sosovalue_legal_doc_{item['id']}",f"SoSoValue legal document {item['id']}",status,old,detail)
                except Exception as exc: item["issue_sync_error"]=f"{type(exc).__name__}: {exc}"
            if tg_token and tg_chat and (old.get("status","unknown")!="unknown" or status!="healthy"):
                try:
                    send_telegram(client,tg_token,tg_chat,f"SOSOVALUE LEGAL DOCUMENT: {status.upper()}\nDocument: {item['id']}\nURL: {item['url']}\nDetail: {detail}\nA human compliance review is required where status is REVIEW_REQUIRED.")
                    item["telegram_notified"]=True
                except Exception as exc: item["telegram_error"]=f"{type(exc).__name__}: {exc}"
            else: item["telegram_notified"]=False
        item["issue_number"]=number
    for event in transitions:
        sid=event["source_id"]; old=previous.get(sid,{}); number=old.get("issue_number")
        if gh_token and repo:
            try: number=sync_issue(client,gh_token,repo,sid,event["provider"],event["to"],old,event["message"])
            except Exception as exc: event["issue_sync_error"]=f"{type(exc).__name__}: {exc}"
        sources[sid]["issue_number"]=number
        if tg_token and tg_chat and (event["from"]!="unknown" or event["to"]!="healthy"):
            try:
                send_telegram(client,tg_token,tg_chat,f"BTC DATA HEALTH: {event['to'].upper()}\nProvider: {event['provider']}\nSource: {sid}\nPrevious: {event['from']}\nDetail: {event['message']}\nChecked UTC: {current.isoformat()}")
                event["telegram_notified"]=True
            except Exception as exc: event["telegram_error"]=f"{type(exc).__name__}: {exc}"
        else:
            event["telegram_notified"]=False; event["telegram_error"]=None if event["to"]=="healthy" and event["from"]=="unknown" else "Telegram secrets not configured."
    for change in legal_changes:
        if tg_token and tg_chat:
            try:
                send_telegram(client,tg_token,tg_chat,f"PROVIDER TERMS CHANGE DETECTED\nProvider: SoSoValue\nDocument: {change['document_id']}\nURL: {change['url']}\nAction: HUMAN COMPLIANCE REVIEW REQUIRED. Public display/redistribution remains blocked.")
                change["telegram_notified"]=True
            except Exception as exc: change["telegram_error"]=f"{type(exc).__name__}: {exc}"
        else: change["telegram_notified"]=False
    save_json(state_path,{"version":1,"updated_at":current.isoformat(),"sources":sources,"legal_documents":legal_state})
    lines=["## BTC data-source health",f"Checked (UTC): {current.isoformat()}","","| Provider | Operational status | Rights status | Detail |","|---|---|---|---|"]
    for item in reports:
        detail=item["message"].replace("|","/")
        lines.append(f"| {item['provider']} | {item['status'].upper()} | {item['rights_status']} | {detail} |")
    for item in legal_results:
        lines.append(f"| SoSoValue legal doc: {item['id']} | {item['status'].upper()} | hash monitored | {item.get('url','')} |")
    lines.extend(["","Operational health is not legal approval. A changed legal document requires human review; automated hashing does not interpret legal meaning.",
    "SoSoValue is limited to provider-terms monitoring and low-frequency API availability smoke checks without response-data persistence or display. ETF data use remains blocked pending written clarification.",
    "Review config/source_registry.json and docs/source_usage_policy.md before granting consumer access."])
    summary="\n".join(lines)+"\n"; summary_path=environment.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path,"a",encoding="utf-8") as f: f.write(summary)
    return {"reports":reports,"transitions":transitions,"state":{"version":1,"updated_at":current.isoformat(),"sources":sources,"legal_documents":legal_state},"legal_documents":legal_results,"legal_changes":legal_changes,"summary":summary,"has_critical":any(x["status"]=="critical" for x in reports)}

def main():
    result=run_monitor()
    for item in result["reports"]: print(f"{item['provider']}: {item['status']} - {item['message']}")
    for event in result["transitions"]: print(f"TRANSITION: {event}")
    for event in result.get("legal_changes",[]): print(f"LEGAL REVIEW REQUIRED: {event}")
    return 1 if result["has_critical"] else 0
if __name__=="__main__": raise SystemExit(main())
