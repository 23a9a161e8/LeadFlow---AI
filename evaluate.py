import json, time, statistics
from pathlib import Path
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support, accuracy_score
from leadflow.workflow import process_lead
from leadflow.db import init_db, get_lead

DATA=Path("data/synthetic_leads.json")
LABELS=["Hot","Warm","Cold"]

def main():
    init_db()
    cases=json.loads(DATA.read_text())
    reports={}
    for variant in ("v1","v2"):
        y_true=[]; y_pred=[]; rows=[]; latencies=[]
        for item in cases:
            start=time.perf_counter()
            result=process_lead(item["payload"],variant=variant,event_id=f"{variant}-{item['case_id']}")
            latencies.append((time.perf_counter()-start)*1000)
            score_obj=result.get("score")
            if not score_obj and result.get("lead_id"):
                saved=get_lead(result["lead_id"])
                if saved and saved.get("score"):
                    score_obj=json.loads(saved["score"])
            pred=(score_obj or {}).get("label","Cold")
            y_true.append(item["expected_label"]); y_pred.append(pred)
            rows.append({"case_id":item["case_id"],"expected":item["expected_label"],
                         "predicted":pred,"action":result.get("action"),
                         "duplicate_lead":bool(result.get("duplicate_lead")),
                         "duplicate_event":bool(result.get("duplicate_event")),
                         "correct":pred==item["expected_label"]})
        cm=confusion_matrix(y_true,y_pred,labels=LABELS).tolist()
        p,r,f,_=precision_recall_fscore_support(y_true,y_pred,labels=LABELS,zero_division=0)
        reports[variant]={"accuracy":accuracy_score(y_true,y_pred),"confusion_matrix_labels":LABELS,
          "confusion_matrix":cm,"per_class":{k:{"precision":float(p[i]),"recall":float(r[i]),"f1":float(f[i])}
          for i,k in enumerate(LABELS)},"hot_recall":float(r[0]),
          "latency_ms_avg":statistics.mean(latencies),"cases":rows}
    Path("evaluation_results.json").write_text(json.dumps(reports,indent=2))
    for v,x in reports.items():
        print(f"{v}: accuracy={x['accuracy']:.3f}, hot_recall={x['hot_recall']:.3f}, avg_latency={x['latency_ms_avg']:.1f}ms")
    print("Detailed metrics saved to evaluation_results.json")
if __name__=="__main__": main()
