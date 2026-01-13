# Receipt Parsing Module

## Install
```bash
pip install -r requirements.txt
```

## Run (single)
```bash
python -m src.parse.cli --image data/samples/img_001.jpg --out sample_outputs/img_001.receipt.json
```

## Run (batch)
```bash
python -m src.parse.batch --in_dir data/samples --out_dir sample_outputs
```

## Output schema (MVP)
- merchant
- date (YYYY-MM-DD)
- total
- items: list[{name, qty, price, amount}]
- raw_text
- meta: {parser, version, time_ms}

(Optional)
- confidence
- evidence (text+bbox+line_id+score)
