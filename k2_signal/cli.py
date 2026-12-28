"""Command-line K2/013 source encoder and offline signal exporter."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from .codec import decode_source, encode_source
from .waveform import build_signal, write_light_csv, write_signal_json, write_wav

def main() -> None:
    parser = argparse.ArgumentParser(description="K2/013 reversible source-to-signal prototype")
    sub = parser.add_subparsers(dest="command", required=True)
    enc = sub.add_parser("encode", help="encode a source file and export signal artifacts")
    enc.add_argument("source", type=Path); enc.add_argument("--out", type=Path, default=Path("k2-output"))
    enc.add_argument("--slot-ms", type=int, default=250)
    dec = sub.add_parser("decode", help="decode a text file containing a 013 stream")
    dec.add_argument("symbols", type=Path); dec.add_argument("--out", type=Path, default=Path("recovered-source.txt"))
    args = parser.parse_args()
    if args.command == "encode":
        source = args.source.read_text(encoding="utf-8"); symbols = encode_source(source)
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "source.013").write_text(symbols + "\\n", encoding="ascii")
        plan = build_signal(symbols, slot_ms=args.slot_ms)
        write_signal_json(plan, args.out / "signal-plan.json")
        write_light_csv(plan, args.out / "light-events.csv")
        write_wav(plan, args.out / "audio-reference.wav")
        print(json.dumps({"symbols": len(symbols), "duration_ms": plan["duration_ms"], "output": str(args.out)}, indent=2))
    else:
        recovered = decode_source(args.symbols.read_text(encoding="ascii").strip())
        args.out.write_text(recovered, encoding="utf-8"); print("Recovered source written to", args.out)

if __name__ == "__main__":
    main()
