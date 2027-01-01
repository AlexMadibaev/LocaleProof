"""Command line entry point: 0 pass, 1 audit finding, 2 input/tool error."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from . import __version__
from .core import ALPHABETS, font_report, locale_report, parse_json, rank_fonts
from .website import audit

def main(argv=None) -> int:
    parser=argparse.ArgumentParser(prog="localeproof",description="Offline-first localization preflight.")
    parser.add_argument("--version",action="version",version=__version__)
    sub=parser.add_subparsers(dest="command",required=True)
    f=sub.add_parser("font",help="Check Unicode font coverage")
    f.add_argument("file",type=Path);f.add_argument("--locales",nargs="+",choices=ALPHABETS,default=["tg"])
    f.add_argument("--text",default="");f.add_argument("--json",action="store_true",dest="as_json")
    m=sub.add_parser("rank",help="Rank actual candidate fonts by coverage")
    m.add_argument("files",nargs="+",type=Path);m.add_argument("--locales",nargs="+",choices=ALPHABETS,default=["tg"]);m.add_argument("--text",default="");m.add_argument("--json",action="store_true",dest="as_json")
    l=sub.add_parser("locale",help="Compare two nested localization JSON files")
    l.add_argument("reference",type=Path);l.add_argument("translation",type=Path);l.add_argument("--json",action="store_true",dest="as_json");l.add_argument("--strict",action="store_true",help="Fail for warnings as well")
    w=sub.add_parser("website",help="Check page overflow via Playwright")
    w.add_argument("url");w.add_argument("--widths",nargs="+",type=int,default=[390,768,1440]);w.add_argument("--executable");w.add_argument("--json",action="store_true",dest="as_json")
    s=sub.add_parser("serve",help="Open a local browser dashboard")
    s.add_argument("--port",type=int,default=8765)
    args=parser.parse_args(argv)
    try:
        if args.command=="serve":
            from .server import serve
            serve(args.port);return 0
        if args.command=="font": report=font_report(args.file.read_bytes(),filename=args.file.name,locales=args.locales,sample=args.text)
        elif args.command=="rank": report=rank_fonts([(p.name,p.read_bytes()) for p in args.files],locales=args.locales,sample=args.text)
        elif args.command=="locale": report=locale_report(parse_json(args.reference.read_text(encoding="utf-8-sig")),parse_json(args.translation.read_text(encoding="utf-8-sig")))
        else: report=audit(args.url,args.widths,executable=args.executable)
        if args.as_json: print(json.dumps(report,ensure_ascii=False,indent=2))
        elif report["kind"]=="font":
            print(f'{report["family"]}: {report["present"]}/{report["required"]} ({report["coverage"]}%)')
            for c in report["missing"]: print(f'  missing {c["char"]} {c["codepoint"]} {c["name"]}')
        elif report["kind"]=="font-rank":
            for r in report["fonts"]:
                if "error" in r: print(f'{r["filename"]}: {r["error"]}')
                else: print(f'{r["filename"]}: {r["coverage"]}% ({r["present"]}/{r["required"]})')
            print(f'{report["full_matches"]} full matches')
        elif report["kind"]=="locale":
            print(f'{report["compared"]} matched leaves; {report["errors"]} errors, {report["warnings"]} warnings')
            for i in report["issues"]: print(f'  {i["type"]}: {i["path"] or "/"}')
        else:
            for v in report["viewports"]: print(f'{v["width"]}px: overflow={v["horizontal_overflow"]}, clipped={len(v["clipped"])}')
        return 0 if report["pass"] and not (getattr(args,"strict",False) and report.get("warnings")) else 1
    except (ValueError,OSError,ImportError,RuntimeError) as exc:
        print(f"localeproof: {exc}",file=sys.stderr); return 2
    except KeyboardInterrupt: return 130
if __name__=="__main__": raise SystemExit(main())
