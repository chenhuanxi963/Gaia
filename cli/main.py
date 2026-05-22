     1|     1|"""
     2|     2|Gaia CLI — 完整命令行工具
     3|     3|
     4|     4|所有操作都可通过命令行完成
     5|     5|"""
     6|     6|import sys, os, json, argparse, time
     7|     7|sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
     8|     8|os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
     9|     9|
    10|    10|
    11|    11|def _load_lib():
    12|    12|    p = "/data/gaia/knowledge/gene_library.json"
    13|    13|    return json.load(open(p)) if os.path.exists(p) else {}
    14|    14|
    15|    15|def _load_genomes():
    16|    16|    from core.genome import GameGenome
    17|    17|    lib = _load_lib()
    18|    18|    gs = []
    19|    19|    for d in lib.values():
    20|    20|        try: gs.append(GameGenome(**d))
    21|    21|        except: pass
    22|    22|    return gs
    23|    23|
    24|    24|def cmd_scan(args):
    25|    25|    from adapters.engine_adapter import scan_game_library
    26|    26|    games = scan_game_library([args.dir])
    27|    27|    print(f"\n📂 {args.dir}: {len(games)} games")
    28|    28|    for g in games:
    29|    29|        print(f"  🎮 {g['name']:<40s} [{g['engine']}]")
    30|    30|    return games
    31|    31|
    32|    32|def cmd_tree(args):
    33|    33|    from core.phylogeny import PhylogenyTree, compute_genome_similarity
    34|    34|    from core.genome import PhyloNode
    35|    35|    gs = _load_genomes()
    36|    36|    if not gs: print("❌ 基因库为空"); return
    37|    37|    tree = PhylogenyTree(name=args.family or "gaia")
    38|    38|    for i, g in enumerate(sorted(gs, key=lambda x: x.release_year)):
    39|    39|        node = PhyloNode(genome=g)
    40|    40|        if i == 0: tree.add_node(node)
    41|    41|        else:
    42|    42|            bp, bs = None, 0.0
    43|    43|            for e in tree.all_nodes:
    44|    44|                s = compute_genome_similarity(g, e.genome)
    45|    45|                if s > bs: bs, bp = s, e
    46|    46|            if bp and bs > 0.2: tree.add_node(node, parent=bp)
    47|    47|            else: tree.add_node(node, parent=tree.root)
    48|    48|    print(tree.visualize_ascii())
    49|    49|
    50|    50|def cmd_synthesize(args):
    51|    51|    from agents.design_synthesizer import DesignSynthesizerAgent
    52|    52|    from core.genome import GameGenome
    53|    53|    lib = _load_lib()
    54|    54|    parents = []
    55|    55|    for name in args.parents:
    56|    56|        for k, d in lib.items():
    57|    57|            if name.lower() in d.get("game_name", "").lower():
    58|    58|                parents.append(GameGenome(**d)); break
    59|    59|    if len(parents) < 2: print(f"❌ 需要≥2父基因组, 找到{len(parents)}"); return
    60|    60|    agent = DesignSynthesizerAgent({"mutation_rate": args.mutation})
    61|    61|    r = agent.run({"parent_genomes": parents, "mutation_rate": args.mutation})
    62|    62|    if r.status.value == "completed":
    63|    63|        bp = r.output["blueprint"]
    64|    64|        print(f"\n🔮 {bp.name}")
    65|    65|        print(f"   {bp.elevator_pitch}")
    66|    66|        print(f"   新基因: {', '.join(bp.novel_genes[:8])}")
    67|    67|        print(f"   创新:{bp.novelty_score:.2f} 兼容:{bp.compatibility_score:.2f}")
    68|    68|    else: print(f"❌ {r.error}")
    69|    69|
    70|    70|def cmd_stats(args):
    71|    71|    gs = _load_genomes()
    72|    72|    if not gs: print("基因库:空"); return
    73|    73|    from core.analytics import AnalyticsEngine
    74|    74|    engine = AnalyticsEngine(gs)
    75|    75|    print(engine.report())
    76|    76|
    77|    77|def cmd_analyze(args):
    78|    78|    gs = _load_genomes()
    79|    79|    if not gs: print("基因库:空"); return
    80|    80|    from core.analytics import AnalyticsEngine
    81|    81|    from core.market import MarketPredictor
    82|    82|    
    83|    83|    if args.mode == "correlations":
    84|    84|        corrs = AnalyticsEngine(gs).find_correlations(args.threshold)
    85|    85|        for c in corrs:
    86|    86|            print(f"  {c['gene_pair'][0]} + {c['gene_pair'][1]}: φ={c['phi_coefficient']:.3f}")
    87|    87|    elif args.mode == "outliers":
    88|    88|        outs = AnalyticsEngine(gs).detect_outliers(args.z)
    89|    89|        for o in outs:
    90|    90|            print(f"  {o['game']}: z={o['z_score']:.1f} ({o['reason']})")
    91|    91|    elif args.mode == "market":
    92|    92|        preds = MarketPredictor(gs).batch_predict(gs)
    93|    93|        for p in preds[:args.limit or 10]:
    94|    94|            print(f"  [{p.tier}] {p.game_name}: {p.overall_score:.0f} | {p.estimated_audience_millions:.1f}M audience")
    95|    95|    elif args.mode == "trends":
    96|    96|        trends = AnalyticsEngine(gs).generate_trend_report()
    97|    97|        print(json.dumps(trends, indent=2, ensure_ascii=False))
    98|    98|
    99|    99|def cmd_visualize(args):
   100|   100|    gs = _load_genomes()
   101|   101|    if not gs: print("基因库:空"); return
   102|   102|    from core.visualization import Visualizer
   103|   103|    viz = Visualizer(gs)
   104|   104|    if args.type == "radar":
   105|   105|        for g in gs:
   106|   106|            if args.game and args.game.lower() not in g.game_name.lower(): continue
   107|   107|            print(viz.radar_ascii(g))
   108|   108|    elif args.type == "cloud":
   109|   109|        print(viz.tag_cloud(gs, args.n))
   110|   110|    elif args.type == "histogram":
   111|   111|        print(viz.innovation_histogram(gs))
   112|   112|    elif args.type == "timeline":
   113|   113|        print(viz.timeline(gs))
   114|   114|    elif args.type == "scatter":
   115|   115|        print(viz.scatter_ascii(gs))
   116|   116|    elif args.type == "dashboard":
   117|   117|        print(viz.dashboard(gs))
   118|   118|
   119|   119|def cmd_report(args):
   120|   120|    gs = _load_genomes()
   121|   121|    if not gs: print("基因库:空"); return
   122|   122|    from core.reporting import generate_full_report, quick_report
   123|   123|    if args.full:
   124|   124|        path = generate_full_report(gs, args.output or "/data/gaia/knowledge")
   125|   125|        print(f"✅ Full report: {path}")
   126|   126|    else:
   127|   127|        print(quick_report(gs))
   128|   128|
   129|   129|def cmd_search(args):
   130|   130|    from core.utils import search_genomes
   131|   131|    gs = _load_genomes()
   132|   132|    results = search_genomes(gs, query=args.query, tag=args.tag,
   133|   133|                             engine=args.engine, min_innovation=args.min_innovation or 0)
   134|   134|    print(f"Found {len(results)} genomes:")
   135|   135|    for g in results[:args.limit or 20]:
   136|   136|        print(f"  🎮 {g.game_name} [{g.engine}] {g.release_year} | ★{g.innovation_score:.0f}")
   137|   137|
   138|   138|def cmd_patterns(args):
   139|   139|    from core.patterns_catalog import (
   140|   140|        get_all_pattern_names, find_patterns_by_gene,
   141|   141|        recommend_patterns, get_all_categories,
   142|   142|    )
   143|   143|    if args.list:
   144|   144|        for name in get_all_pattern_names():
   145|   145|            print(f"  📌 {name}")
   146|   146|    elif args.gene:
   147|   147|        results = find_patterns_by_gene(args.gene)
   148|   148|        for r in results:
   149|   149|            print(f"  📌 {r['name']}: {r['description'][:80]}...")
   150|   150|    elif args.recommend:
   151|   151|        recs = recommend_patterns(args.recommend.split(","))
   152|   152|        for r in recs:
   153|   153|            print(f"  🔗 {r['name']} (overlap: {r['overlap']})")
   154|   154|
   155|   155|
   156|
   157|def cmd_evolution(args):
   158|    """进化引擎命令"""
   159|    gs = _load_genomes()
   160|    if not gs: print("基因库:空"); return
   161|    from core.evolution import EvolutionEngine
   162|    engine = EvolutionEngine(pool_size=args.pool or 10, mutation_rate=args.mutation or 0.3)
   163|    engine.create_pool("cli_pool", gs[:args.pool or 10])
   164|    pool = engine.evolve_n_generations("cli_pool", args.generations or 5)
   165|    print(engine.evolutionary_report("cli_pool"))
   166|
   167|def cmd_classify(args):
   168|    """分类命令"""
   169|    gs = _load_genomes()
   170|    if not gs: print("基因库:空"); return
   171|    from core.classifier import GameClassifier
   172|    classifier = GameClassifier()
   173|    if args.game:
   174|        for g in gs:
   175|            if args.game.lower() in g.game_name.lower():
   176|                r = classifier.classify(g)
   177|                print(json.dumps(r, indent=2, ensure_ascii=False))
   178|                return
   179|        print(f"Game '{args.game}' not found")
   180|    else:
   181|        results = classifier.batch_classify(gs[:args.limit or 10])
   182|        for r in results:
   183|            print(f"  {r['game']}: {', '.join(r['inferred_genres'][:3])} [{r['confidence']:.0%}]")
   184|
   185|def cmd_drift(args):
   186|    """基因漂变模拟"""
   187|    gs = _load_genomes()
   188|    if not gs: print("基因库:空"); return
   189|    from core.evolution import GeneDriftSimulator
   190|    sim = GeneDriftSimulator(args.seed or 42)
   191|    history = sim.simulate_drift(gs[:args.pool or 10], args.generations or 10, args.bottleneck or 5)
   192|    print(sim.drift_report(history))
   193|
   194|def cmd_simulate(args):
   195|    """设计模拟"""
   196|    gs = _load_genomes()
   197|    if not gs: print("基因库:空"); return
   198|    from core.simulator import DesignSimulator
   199|    sim = DesignSimulator(args.seed or 42)
   200|    if args.game:
   201|        for g in gs:
   202|            if args.game.lower() in g.game_name.lower():
   203|                result = sim.simulate_player_base(g, args.players or 10000, args.days or 30)
   204|                print(f"Game: {g.game_name}")
   205|                print(f"  D1: {result.day1_retention:.1%}  D7: {result.day7_retention:.1%}  D30: {result.day30_retention:.1%}")
   206|                print(f"  Sessions: {result.avg_sessions_per_day:.1f}/day, {result.avg_session_minutes:.0f}min")
   207|                print(f"  Viral: {result.viral_coefficient:.2f}")
   208|                return
   209|        print(f"Game '{args.game}' not found")
   210|    else:
   211|        for g in gs[:5]:
   212|            result = sim.simulate_player_base(g, 1000, 30)
   213|            print(f"  {g.game_name}: D30={result.day30_retention:.1%}")
   214|
   215|def cmd_recommend(args):
   216|    """推荐命令"""
   217|    gs = _load_genomes()
   218|    if not gs: print("基因库:空"); return
   219|    from core.recommender import RecommendationEngine
   220|    engine = RecommendationEngine(gs)
   221|    if args.game:
   222|        for g in gs:
   223|            if args.game.lower() in g.game_name.lower():
   224|                print(engine.personal_recommendation_report(g))
   225|                return
   226|        print(f"Game '{args.game}' not found")
   227|
   228|
   229|

def cmd_validate(args):
    """设计验证"""
    gs = _load_genomes()
    if not gs: print("基因库:空"); return
    from core.validator import DesignValidator
    validator = DesignValidator()
    if args.game:
        for g in gs:
            if args.game.lower() in g.game_name.lower():
                print(validator.validation_report(g))
                return
        print(f"Game '{args.game}' not found")
    else:
        results = validator.batch_validate(gs[:args.limit or 5])
        for r in results:
            print(f"  {r.design_name}: {r.overall_score:.0f}/100 ({r.passed_checks}/{r.passed_checks+r.failed_checks})")

def cmd_version(args):
    """版本信息"""
    from meta import get_version_info, print_banner, list_api_endpoints, list_cli_commands
    print(print_banner())
    info = get_version_info()
    print(f"  Version: {info['version']} ({info['codename']})")
    print(f"  Modules: {info['modules']} core modules")
    print(f"  API: {info['api_endpoints']} endpoints")
    print(f"  CLI: {info['cli_commands']} commands")
    if args.verbose:
        print()
        print(list_api_endpoints())
        print()
        print(list_cli_commands())

def cmd_loader(args):
    """数据加载"""
    from core.loader import DataLoader
    loader = DataLoader()
    if args.dir:
        games = loader.auto_discover_games(args.dir)
        print(f"Discovered {len(games)} games in {args.dir}:")
        for g in games:
            print(f"  {'🎮':<2s} {g['name']:<35s} [{g['engine']}] {g['size_mb']:.0f}MB")
    elif args.quality:
        gs = _load_genomes()
        loader.loaded_genomes = gs
        loader._validate()
        print(loader.export_quality_report())


def cmd_serve(args):
   230|   156|    os.system(f"cd /data/gaia && python3 -m uvicorn api.server:app --host {args.host} --port {args.port}")
   231|   157|
   232|   158|def cmd_test(args):
   233|   159|    os.system("cd /data/gaia && python3 tests/test_core.py")
   234|   160|
   235|   161|def main():
   236|   162|    p = argparse.ArgumentParser(description="🧬 Gaia CLI — AI Game Design Evolution Engine")
   237|   163|    sub = p.add_subparsers(dest="cmd")
   238|   164|    
   239|   165|    sp = sub.add_parser("scan", help="扫描游戏目录"); sp.add_argument("dir", default="/mnt/hgfs/common")
   240|   166|    sp = sub.add_parser("tree", help="进化树"); sp.add_argument("family", nargs="?", default="gaia")
   241|   167|    sp = sub.add_parser("synthesize", help="合成新设计"); sp.add_argument("parents", nargs="+"); sp.add_argument("--mutation", type=float, default=0.4)
   242|   168|    sub.add_parser("stats", help="统计")
   243|   169|    
   244|   170|    sp = sub.add_parser("analyze", help="深度分析"); sp.add_argument("--mode", default="correlations", choices=["correlations","outliers","market","trends"])
   245|   171|    sp.add_argument("--threshold", type=float, default=0.3); sp.add_argument("--z", type=float, default=2.0); sp.add_argument("--limit", type=int)
   246|   172|    
   247|   173|    sp = sub.add_parser("visualize", help="可视化"); sp.add_argument("--type", default="dashboard", choices=["radar","cloud","histogram","timeline","scatter","dashboard"])
   248|   174|    sp.add_argument("--game", default=""); sp.add_argument("--n", type=int, default=20)
   249|   175|    
   250|   176|    sp = sub.add_parser("report", help="生成报告"); sp.add_argument("--full", action="store_true"); sp.add_argument("--output", default="")
   251|   177|    
   252|   178|    sp = sub.add_parser("search", help="搜索基因"); sp.add_argument("--query", default=""); sp.add_argument("--tag", default="")
   253|   179|    sp.add_argument("--engine", default=""); sp.add_argument("--min-innovation", type=float); sp.add_argument("--limit", type=int)
   254|   180|    
   255|   181|    sp = sub.add_parser("patterns", help="设计模式"); sp.add_argument("--list", action="store_true"); sp.add_argument("--gene", default=""); sp.add_argument("--recommend", default="")
   256|   182|    
   257|   183|    sp = sub.add_parser("serve", help="启动API"); sp.add_argument("--host", default="0.0.0.0"); sp.add_argument("--port", type=int, default=8002)
   258|   184|    sub.add_parser("test", help="运行测试")
   259|   185|    
   260|   186|    args = p.parse_args()
   261|   187|    if not args.cmd: p.print_help(); return
   262|   188|    globals()[f"cmd_{args.cmd}"](args)
   263|   189|
   264|   190|if __name__ == "__main__":
   265|   191|    main()
   266|   192|