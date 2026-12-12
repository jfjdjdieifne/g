"""CLI for validating production jobs and probing the actual renderer toolchain."""
import argparse
import json
from .models import ProductionJob
from .continuity import validate_job
from .registry import default_registry


def main():
    parser = argparse.ArgumentParser(prog="video-engine")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate")
    validate.add_argument("job")
    sub.add_parser("probe")
    qc = sub.add_parser("qc")
    qc.add_argument("video")
    args = parser.parse_args()

    if args.command == "validate":
        job = ProductionJob.load(args.job)
        errors = validate_job(job)
        print(json.dumps({
            "job_id": job.job_id, "shots": len(job.shots), "errors": errors,
            "status": "fail" if errors else "pass",
        }, indent=2))
        raise SystemExit(bool(errors))

    if args.command == "probe":
        print(json.dumps(default_registry().probe_all(), indent=2))
        return

    if args.command == "qc":
        from .qc import inspect_delivery
        result = inspect_delivery(args.video)
        print(json.dumps(result, indent=2))
        raise SystemExit(result["status"] != "pass")


if __name__ == "__main__":
    main()
