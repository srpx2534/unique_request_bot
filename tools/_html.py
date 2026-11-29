import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from worker import havuz, serp_html

for i in range(1, 4):
    proxy = havuz.sec_mod(None, mobil_acik=False)[1]
    s = serp_html.serp_getir_html("erzurum escort", proxy=proxy)
    print(f"{i}: {s['result']} http={s.get('http_status')} bayt={s.get('bytes')} "
          f"url={(s.get('url') or '')[:45]} mesaj={(s.get('mesaj') or '')[:60]}")
