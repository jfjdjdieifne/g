"""Small CLI for validating a director-authored production job."""
import argparse, json
from .models import ProductionJob
from .continuity import validate_job
from .adapters.ffmpeg import FFmpegAdapter

def main():
    p=argparse.ArgumentParser(prog="video-engine")
    sub=p.add_subparsers(dest="command",required=True)
    v=sub.add_parser("validate"); v.add_argument("job")
    probe=sub.add_parser("probe")
    q=sub.add_parser("qc"); q.add_argument("video")
    args=p.parse_args()
    if args.command=="validate":
        job=ProductionJob.load(args.job); errors=validate_job(job)
        print(json.dumps({"job_id":job.job_id,"shots":len(job.shots),"errors":errors,"status":"fail" if errors else "pass"},indent=2)); raise SystemExit(bool(errors))
    if args.command=="probe": print(json.dumps(FFmpegAdapter().probe(),indent=2)); return
    if args.command=="qc":
        from .qc import inspect_delivery
        result=inspect_delivery(args.video); print(json.dumps(result,indent=2)); raise SystemExit(result["status"]!="pass")
if __name__=="__main__": main()
