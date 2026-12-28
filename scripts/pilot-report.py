"""Validate aggregate Anchor pilot counts and report documented proportions.

Local execution only. Do not pass names, individual records or other personal data.
"""
import argparse
import csv
from pathlib import Path
import sys

FIELDS = ["indicator_id", "eligible", "positive", "negative", "unknown"]
ROOT = Path(__file__).resolve().parents[1]

def load_indicators():
    with (ROOT / "registry/indicators.csv").open(encoding="utf-8", newline="") as file:
        return {row["id"]: row for row in csv.DictReader(file)}

def validate(file, indicators):
    reader = csv.DictReader(file)
    if reader.fieldnames != FIELDS:
        raise ValueError("Invalid column names; use pilot-counts-template.csv.")
    results = {}
    for row in reader:
        if None in row or any(value is None for value in row.values()):
            raise ValueError("Invalid row width.")
        ident = row["indicator_id"]
        if ident not in indicators or ident in results:
            raise ValueError("Unknown or duplicate indicator ID.")
        raw = [row[field].strip() for field in FIELDS[1:]]
        if not any(raw):
            results[ident] = None
            continue
        if not all(value and value.isascii() and value.isdecimal() for value in raw):
            raise ValueError(f"{ident}: enter four non-negative integer counts or leave all four blank.")
        eligible, positive, negative, unknown = map(int, raw)
        if eligible != positive + negative + unknown:
            raise ValueError(f"{ident}: eligible must equal positive + negative + unknown.")
        results[ident] = (eligible, positive, negative, unknown)
    if results.keys() != indicators.keys():
        raise ValueError("The file must contain all indicator IDs exactly once.")
    return results

def report(results, indicators, language, output):
    labels = {
        "pt": ["Indicador", "Elegíveis", "Positivos", "Negativos", "Desconhecidos", "Proporção documentada", "Cobertura", "Intervalo possível"],
        "en": ["Indicator", "Eligible", "Positive", "Negative", "Unknown", "Documented proportion", "Coverage", "Possible range"],
    }
    print(" | ".join(labels[language]), file=output)
    for ident, indicator in indicators.items():
        name = f"{ident} {indicator['label_' + language]}"
        counts = results[ident]
        if counts is None:
            print(f"{name} | " + ("Por preencher" if language == "pt" else "Not entered"), file=output)
            continue
        eligible, positive, negative, unknown = counts
        if eligible:
            rate = f"{positive / eligible:.1%}"
            coverage = f"{(positive + negative) / eligible:.1%}"
            bounds = f"{positive / eligible:.1%}–{(positive + unknown) / eligible:.1%}"
        else:
            rate = coverage = bounds = "N/A"
        print(f"{name} | {eligible} | {positive} | {negative} | {unknown} | {rate} | {coverage} | {bounds}", file=output)
    print("Medida documental, não eficácia clínica. Intervalo aritmético, não intervalo de confiança. Rever privacidade antes de divulgar." if language == "pt"
          else "Documentation measure, not clinical effectiveness. Arithmetic range, not a confidence interval. Review privacy before release.", file=output)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("counts", type=Path)
    parser.add_argument("--lang", choices=["pt", "en"], default="pt")
    args = parser.parse_args()
    try:
        indicators = load_indicators()
        with args.counts.open(encoding="utf-8-sig", newline="") as file:
            results = validate(file, indicators)
        report(results, indicators, args.lang, sys.stdout)
    except (OSError, ValueError, UnicodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
