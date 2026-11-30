"""Command line: python -m brokerbrain <command>

  import <file> --me "Name"   load a WhatsApp export
  process [--limit N]         run pending messages through Claude, queue the rewrites
  outbox                      show what was queued for the broker
  report [--day YYYY-MM-DD]   daily counts and the duplicates he did not receive
  serve [--port 8080]         start the Telnyx webhook receiver
"""
import argparse
import json

from . import config, db, export_import, pipeline


def main():
    ap = argparse.ArgumentParser(prog="brokerbrain", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("import"); p.add_argument("file"); p.add_argument("--me", required=True)
    p = sub.add_parser("process"); p.add_argument("--limit", type=int)
    sub.add_parser("outbox")
    p = sub.add_parser("report"); p.add_argument("--day")
    p = sub.add_parser("serve"); p.add_argument("--port", type=int, default=8080)
    args = ap.parse_args()

    if args.cmd == "serve":
        from .receiver import serve
        return serve(args.port)
    con = db.connect(config.DB_PATH)
    if args.cmd == "import":
        print(export_import.import_file(con, args.file, args.me), "new messages stored")
    elif args.cmd == "process":
        from .llm import ClaudeLlm
        print(pipeline.run(con, ClaudeLlm(), limit=args.limit), "messages handled")
    elif args.cmd == "outbox":
        for r in con.execute("SELECT id, label, text, sent_at FROM outbox ORDER BY id"):
            print(f"--- #{r['id']} [{r['label']}] {'sent ' + r['sent_at'] if r['sent_at'] else 'not sent'}\n{r['text']}\n")
    elif args.cmd == "report":
        print(json.dumps(pipeline.report(con, args.day), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
