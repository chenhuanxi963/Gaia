     1|"""
     2|Gaia Dashboard — 完整Web可视化后台
     3|
     4|提供: 基因组浏览器, 进化树, 市场排名, 设计空间, API文档
     5|"""
     6|import json, os, math
     7|from fastapi import APIRouter, Request, Query
     8|from fastapi.responses import HTMLResponse, JSONResponse
     9|
    10|router = APIRouter(prefix="/dashboard", tags=["dashboard"])
    11|
    12|GENE_LIBRARY = "/data/gaia/knowledge/gene_library.json"
    13|
    14|def _lib(): return json.load(open(GENE_LIBRARY)) if os.path.exists(GENE_LIBRARY) else {}
    15|
    16|@router.get("/", response_class=HTMLResponse)
    17|async def home():
    18|    lib = _lib(); n = len(lib)
    19|    engine_count = len(set(g.get("engine","") for g in lib.values()))
    20|    tag_count = sum(len(g.get("design_tags",[])) for g in lib.values())
    21|    top = sorted(lib.values(), key=lambda x: -x.get("innovation_score",0))[:15]
    22|    return HTMLResponse(f"""<!DOCTYPE html><html lang="zh"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    23|<title>Gaia Dashboard</title>
    24|<style>
    25|*{{margin:0;padding:0;box-sizing:border-box}}body{{font-family:system-ui;background:#0a0e17;color:#e0e0e0;padding:1.5rem}}
    26|h1{{color:#00d4aa;font-size:1.8rem}}h2{{color:#00b894;margin:1.5rem 0 .5rem}}
    27|.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1rem;margin:1rem 0}}
    28|.card{{background:#1a1f2e;border:1px solid#2a3040;border-radius:10px;padding:1.2rem;transition:.2s}}
    29|.card:hover{{border-color:#00d4aa;transform:translateY(-2px)}}
    30|.card h3{{color:#00d4aa;font-size:.85rem;text-transform:uppercase;margin-bottom:.5rem}}
    31|.card .val{{font-size:2rem;font-weight:bold;color:#fff}}
    32|table{{width:100%;border-collapse:collapse;background:#1a1f2e;border-radius:10px;overflow:hidden;margin:1rem 0}}
    33|th{{background:#2a3040;padding:.75rem;text-align:left;color:#00d4aa;font-size:.85rem}}
    34|td{{padding:.75rem;border-top:1px solid#2a3040;font-size:.9rem}}
    35|tr:hover{{background:#252a3a}}
    36|.tag{{display:inline-block;background:#2a3040;color:#00d4aa;padding:2px 8px;border-radius:4px;margin:2px;font-size:.75rem}}
    37|.bar{{display:inline-block;height:8px;background:linear-gradient(90deg,#00d4aa,#00b894);border-radius:4px;vertical-align:middle;margin-left:8px}}
    38|.tier-s{{color:#ffd700;font-weight:bold}}.tier-a{{color:#00d4aa}}.tier-b{{color:#74b9ff}}.tier-c{{color:#636e72}}
    39|nav{{display:flex;gap:1rem;margin-bottom:1.5rem;flex-wrap:wrap}}
    40|nav a{{color:#00d4aa;text-decoration:none;padding:.5rem 1rem;background:#1a1f2e;border-radius:6px;font-size:.9rem;transition:.2s}}
    41|nav a:hover{{background:#2a3040}}
    42|footer{{margin-top:3rem;padding:1rem 0;border-top:1px solid#2a3040;color:#636e72;font-size:.85rem}}
    43|</style></head><body>
    44|<nav><a href="/dashboard/">🏠 Home</a><a href="/dashboard/market">📊 Market</a><a href="/dashboard/patterns">🔗 Patterns</a><a href="/dashboard/visualize">🎨 Visualize</a><a href="/docs">📡 API Docs</a></nav>
    45|<h1>🧬 Gaia Dashboard</h1>
    46|<div class="stats">
    47|<div class="card"><h3>📦 Genomes</h3><div class="val">{n}</div></div>
    48|<div class="card"><h3>🏷️ Design Tags</h3><div class="val">{tag_count}</div></div>
    49|<div class="card"><h3>🔧 Engines</h3><div class="val">{engine_count}</div></div>
    50|<div class="card"><h3>✅ Status</h3><div class="val" style="color:#00d4aa">● Live</div></div>
    51|</div>
    52|<h2>🏆 Top Innovation Scores</h2>
    53|<table><tr><th>#</th><th>Game</th><th>Engine</th><th>Innov</th><th>Coher</th><th>Tags</th></tr>
    54|{"".join(f'<tr><td>{i+1}</td><td>{g["game_name"]}</td><td>{g.get("engine","")}</td><td>{g.get("innovation_score",50):.0f}</td><td>{g.get("coherence_score",50):.0f}</td><td>{" ".join(f"<span class=tag>{t}</span>" for t in g.get("design_tags",[])[:4])}</td></tr>' for i,g in enumerate(top))}
    55|</table>
    56|<footer>Gaia v0.2.0 — AI Game Design Evolution Engine | <a href="/docs" style="color:#00d4aa">API Docs</a></footer>
    57|</body></html>""")
    58|
    59|@router.get("/market", response_class=HTMLResponse)
    60|async def market_page():
    61|    lib = _lib()
    62|    from core.genome import GameGenome
    63|    from core.market import MarketPredictor
    64|    gs = [GameGenome(**d) for d in lib.values()]
    65|    preds = MarketPredictor(gs).batch_predict(gs)
    66|    rows = "".join(f'<tr><td>{i+1}</td><td>{p.game_name}</td><td class="tier-{p.tier.lower()}">{p.tier}</td><td>{p.overall_score:.0f}</td><td>{p.estimated_audience_millions:.1f}M</td><td>{p.retention_30day:.0f}%</td></tr>' for i,p in enumerate(preds[:30]))
    67|    return HTMLResponse(f"""<!DOCTYPE html><html lang="zh"><head><meta charset="UTF-8"><title>Gaia Market</title>
    68|<style>body{{font-family:system-ui;background:#0a0e17;color:#e0e0e0;padding:1.5rem}}h1{{color:#00d4aa}}table{{width:100%;border-collapse:collapse;background:#1a1f2e;border-radius:10px;overflow:hidden}}th{{background:#2a3040;padding:.75rem;text-align:left;color:#00d4aa}}td{{padding:.75rem;border-top:1px solid#2a3040}}tr:hover{{background:#252a3a}}.tier-s{{color:#ffd700;font-weight:bold}}.tier-a{{color:#00d4aa}}.tier-b{{color:#74b9ff}}.tier-c{{color:#636e72}}nav a{{color:#00d4aa;text-decoration:none;padding:.5rem 1rem;background:#1a1f2e;border-radius:6px;margin-right:.5rem}}</style></head><body>
    69|<nav><a href="/dashboard/">🏠 Home</a><a href="/docs">📡 API</a></nav>
    70|<h1>📊 Market Rankings</h1><table><tr><th>#</th><th>Game</th><th>Tier</th><th>Score</th><th>Audience</th><th>Retention</th></tr>{rows}</table></body></html>""")
    71|
    72|@router.get("/visualize", response_class=HTMLResponse)
    73|async def visualize_page():
    74|    lib = _lib()
    75|    from core.genome import GameGenome
    76|    from core.visualization import Visualizer
    77|    gs = [GameGenome(**d) for d in lib.values()]
    78|    viz = Visualizer(gs)
    79|    return HTMLResponse(f"""<!DOCTYPE html><html lang="zh"><head><meta charset="UTF-8"><title>Gaia Visualize</title>
    80|<style>body{{font-family:system-ui;background:#0a0e17;color:#e0e0e0;padding:1.5rem}}h1{{color:#00d4aa}}pre{{background:#1a1f2e;padding:1rem;border-radius:8px;overflow-x:auto;line-height:1.4}}nav a{{color:#00d4aa;text-decoration:none;padding:.5rem 1rem;background:#1a1f2e;border-radius:6px;margin-right:.5rem}}</style></head><body>
    81|<nav><a href="/dashboard/">🏠 Home</a><a href="/docs">📡 API</a></nav>
    82|<h1>🎨 Visualization Dashboard</h1>
    83|<h2>Timeline</h2><pre>{viz.timeline(gs)}</pre>
    84|<h2>Innovation Distribution</h2><pre>{viz.innovation_histogram(gs)}</pre>
    85|<h2>Tag Cloud</h2><pre>{viz.tag_cloud(gs, 15)}</pre>
    86|</body></html>""")
    87|
    88|@router.get("/api/summary")
    89|async def summary():
    90|    lib = _lib()
    91|    engines, tags = {}, {}
    92|    for g in lib.values():
    93|        e = g.get("engine","unknown"); engines[e]=engines.get(e,0)+1
    94|        for t in g.get("design_tags",[]): tags[t]=tags.get(t,0)+1
    95|    return {"genomes":len(lib),"engines":engines,"top_tags":dict(sorted(tags.items(),key=lambda x:-x[1])[:20])}
    96|
    97|@router.get("/api/genomes")
    98|async def genomes(engine:str="",tag:str="",limit:int=50):
    99|    lib=_lib();r=list(lib.values())
   100|    if engine:r=[g for g in r if g.get("engine","").lower()==engine.lower()]
   101|    if tag:r=[g for g in r if tag.lower() in [t.lower() for t in g.get("design_tags",[])]]
   102|    return {"total":len(r),"genomes":r[:limit]}
   103|

@router.get("/patterns", response_class=HTMLResponse)
async def patterns_page():
    from core.patterns_catalog import get_all_pattern_names, get_all_categories
    names = get_all_pattern_names()
    cats = get_all_categories()
    rows = ""
    for name in names:
        rows += f"<tr><td>{name}</td></tr>"
    return HTMLResponse(f'''<!DOCTYPE html><html lang="zh"><head><meta charset="UTF-8"><title>Gaia Patterns</title>
<style>body{{font-family:system-ui;background:#0a0e17;color:#e0e0e0;padding:1.5rem}}h1{{color:#00d4aa}}table{{width:100%;border-collapse:collapse;background:#1a1f2e;border-radius:10px;overflow:hidden}}th{{background:#2a3040;padding:.75rem;text-align:left;color:#00d4aa}}td{{padding:.75rem;border-top:1px solid#2a3040}}tr:hover{{background:#252a3a}}nav a{{color:#00d4aa;text-decoration:none;padding:.5rem 1rem;background:#1a1f2e;border-radius:6px;margin-right:.5rem}}</style></head><body>
<nav><a href="/dashboard/">Home</a><a href="/dashboard/market">Market</a><a href="/docs">API</a></nav>
<h1>Design Patterns ({len(names)} total)</h1><p>Categories: {', '.join(cats)}</p><table><tr><th>Pattern</th></tr>{rows}</table></body></html>''')

@router.get("/analytics", response_class=HTMLResponse)
async def analytics_page():
    lib = _lib()
    from core.genome import GameGenome
    from core.analytics import AnalyticsEngine
    gs = [GameGenome(**d) for d in lib.values()]
    engine = AnalyticsEngine(gs)
    report = engine.report()
    corrs = engine.find_correlations(0.2)
    corr_rows = "".join(f"<tr><td>{c['gene_pair'][0]}</td><td>{c['gene_pair'][1]}</td><td>{c['phi_coefficient']:.3f}</td><td>{c['strength']}</td></tr>" for c in corrs[:20])
    return HTMLResponse(f'''<!DOCTYPE html><html lang="zh"><head><meta charset="UTF-8"><title>Gaia Analytics</title>
<style>body{{font-family:system-ui;background:#0a0e17;color:#e0e0e0;padding:1.5rem}}h1,h2{{color:#00d4aa}}pre{{background:#1a1f2e;padding:1rem;border-radius:8px;overflow-x:auto}}table{{width:100%;border-collapse:collapse;background:#1a1f2e;border-radius:10px;overflow:hidden;margin:1rem 0}}th{{background:#2a3040;padding:.75rem;text-align:left;color:#00d4aa}}td{{padding:.75rem;border-top:1px solid#2a3040}}nav a{{color:#00d4aa;text-decoration:none;padding:.5rem 1rem;background:#1a1f2e;border-radius:6px;margin-right:.5rem}}</style></head><body>
<nav><a href="/dashboard/">Home</a><a href="/docs">API</a></nav>
<h1>Analytics Report</h1><pre>{report}</pre>
<h2>Gene Correlations</h2><table><tr><th>Gene A</th><th>Gene B</th><th>Phi</th><th>Strength</th></tr>{corr_rows}</table></body></html>''')

@router.get("/api/analytics/trends")
async def api_trends():
    lib = _lib()
    from core.genome import GameGenome
    from core.analytics import AnalyticsEngine
    gs = [GameGenome(**d) for d in lib.values()]
    return AnalyticsEngine(gs).generate_trend_report()

@router.get("/api/analytics/clusters")
async def api_clusters(n: int = 5):
    lib = _lib()
    from core.genome import GameGenome
    from core.analytics import AnalyticsEngine
    gs = [GameGenome(**d) for d in lib.values()]
    return AnalyticsEngine(gs).cluster_genomes(n)

@router.get("/api/evolution/pools")
async def list_pools():
    return {"pools": [], "message": "No active evolution pools. Create one via API."}
