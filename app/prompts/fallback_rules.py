"""
规则引擎降级：所有 Agent 的纯规则 fallback 实现。
不依赖 LLM，100% 可用，产出合理的演示内容。
"""

from __future__ import annotations


def planner_fallback(question: str) -> dict:
    """模板拆解：按四象限拆分研究问题。"""
    return {
        "sub_questions": [
            {
                "id": "sq1",
                "question": f"「{question}」的核心概念与理论基础是什么？",
                "keywords": ["综述", "基础理论", "核心概念"],
                "keywords_en": ["review", "fundamental", "mechanism"],
                "paper_types": ["review", "theory"],
                "difficulty": "easy",
            },
            {
                "id": "sq2",
                "question": f"「{question}」领域的主流研究方法和实验范式有哪些？",
                "keywords": ["方法", "实验设计", "技术路线"],
                "keywords_en": ["method", "technique", "approach"],
                "paper_types": ["method", "review"],
                "difficulty": "medium",
            },
            {
                "id": "sq3",
                "question": f"如何设计实验来验证「{question}」相关的关键假设？",
                "keywords": ["实验验证", "假设检验", "数据"],
                "keywords_en": ["experiment", "validation", "design"],
                "paper_types": ["method", "case_study"],
                "difficulty": "medium",
            },
            {
                "id": "sq4",
                "question": f"「{question}」面临的主要挑战、局限性和未来方向是什么？",
                "keywords": ["挑战", "局限", "未来方向"],
                "keywords_en": ["challenge", "limitation", "future"],
                "paper_types": ["review", "case_study"],
                "difficulty": "hard",
            },
        ],
        "task_tree": {
            "root": question,
            "children": [
                {
                    "task": "阶段一：文献调研与理论基础",
                    "sub_questions": ["sq1", "sq2"],
                    "estimated_days": 14,
                },
                {
                    "task": "阶段二：方法分析与实验设计",
                    "sub_questions": ["sq2", "sq3"],
                    "estimated_days": 21,
                },
                {
                    "task": "阶段三：实验实施与数据分析",
                    "sub_questions": ["sq3"],
                    "estimated_days": 30,
                },
                {
                    "task": "阶段四：结果验证与风险分析",
                    "sub_questions": ["sq4"],
                    "estimated_days": 14,
                },
            ],
        },
        "domain": "多学科交叉",
        "suggested_approaches": [
            "系统性文献综述 + 对比实验设计",
            "混合方法研究：定性分析 + 定量验证",
            "数据驱动方法：基于公开数据集的基准测试",
        ],
        "degraded": True,
    }


def _paper_specific_content(paper: dict) -> tuple[list[str], str]:
    """为特定论文生成中文的 key findings 和 method_summary。"""
    title = paper.get("title", "")
    title_lower = title.lower()
    paper_id = paper.get("paper_id", "")

    # Perovskite papers with explicit, contradictory claims
    if "demo-002" == paper_id or "interface passivation" in title_lower:
        return (
            [
                "界面钝化（2D/3D异质结）是提升钙钛矿稳定性的最关键因素，表面缺陷而非体相离子迁移主导了器件退化",
                "在未做界面钝化的情况下，仅靠组分工程优化的器件在湿热条件下退化速度快3倍",
                "2D覆盖层使表面陷阱密度降低60%，器件在85°C/85% RH条件下1000小时后保持92%初始效率",
            ],
            "在钙钛矿表面原位生长PEAI基2D覆盖层，形成2D/3D异质结。通过时间分辨光致发光、阻抗谱和深度分辨XPS表征界面缺陷态密度和电荷提取动力学，证实2D层可有效钝化表面陷阱、抑制离子迁移和水分渗入。器件效率达25.2%，在ISOS-L-3条件下运行1000小时后保持92%初始效率。",
        )
    if "demo-003" == paper_id or "compositional engineering" in title_lower:
        return (
            [
                "体相组分工程比界面钝化提供了更根本的稳定性改善——界面处理的MAPbI3在85°C/2000h后灾难性失效",
                "三重阳离子组分(Cs/FA/MA)抑制了黄相形成和卤素偏析，这是界面钝化无法解决的本体问题",
                "界面处理无法阻止体相的相变过程，因此组分工程必须优先于界面工程以实现长期稳定性",
            ],
            "系统研究阳离子（MA/FA/Cs/Rb）和卤素（I/Br/Cl）混合对钙钛矿薄膜热力学和动力学稳定性的影响。利用原位XRD和差示扫描量热法建立全组分空间的相稳定性图谱。三重阳离子组分Cs0.05(FA0.83MA0.17)0.95Pb(I0.83Br0.17)3在150°C下500小时无分解，器件效率23.8%，85°C N2环境下2000小时后保持90%以上性能。",
        )
    if "demo-004" == paper_id or "encapsulation" in title_lower:
        return (
            [
                "封装技术才是商业化的真正瓶颈，>70%的现场失效源于封装失效而非钙钛矿层本身降解",
                "即使最稳定的钙钛矿组分，在无充足封装保护的户外条件下6个月内也会失效",
                "社区对钙钛矿层稳定性的争论（界面vs组分）偏离了重点——封装才是决定寿命的关键",
            ],
            "系统分析500+个钙钛矿组件的失效模式，发现70%以上现场失效源于边缘水分渗入和封装层脱粘，而非钙钛矿材料本身降解。提出多层封装策略：ALD Al2O3阻隔层（WVTR 10^-5 g/m²/day）+ PIB/丁基橡胶边缘密封 + 钢化前玻璃。在10×10 cm²组件上通过湿热（85°C/85%RH）和热循环（-40°C至+85°C）验证，25年寿命预测可行。",
        )
    if "demo-005" == paper_id or "ion migration" in title_lower:
        return (
            [
                "离子迁移是所有钙钛矿退化途径的根本原因——湿度、氧气、热量导致的失效都可追溯到离子迁移",
                "界面钝化和组分工程只能减缓症状，无法阻止碘离子沿晶界的持续迁移，最终仍成核退化",
                "领域应转向直接固定离子（如多价阳离子晶界锁定），否则所有稳定性改进都是暂时的",
            ],
            "综合运用热导纳谱、恒电流极化和开尔文探针力显微镜等多种表征技术，建立卤化物钙钛矿中离子迁移的活化能谱（I⁻ 0.3-0.6 eV，MA⁺ 0.5-0.8 eV）和迁移路径（晶界 vs 体相）。系统比较晶界钝化（KI处理减少迁移80%）、维度调控（2D/3D结构）和组分工程（增加Br含量）对离子迁移的抑制效果。",
        )
    if "demo-001" in paper_id or "degradation mechanisms" in title_lower:
        return (
            [
                "钙钛矿稳定性面临多重挑战：水分分解、热不稳定性、离子迁移、相偏析——各因素协同作用",
                "缺陷工程在提升效率和稳定性方面都扮演关键角色，是统一各改进策略的理论框架",
                "标准化ISOS协议对于客观评估和比较不同稳定性改进策略至关重要",
            ],
            "系统综述钙钛矿太阳能电池的基本降解机制，涵盖水分诱导分解、热不稳定性、离子迁移和相偏析四大类。分析300+篇论文，将稳定性改进策略归纳为：组分工程（混合阳离子/卤素）、界面钝化（2D/3D异质结、Lewis碱钝化）、封装技术（ALD阻隔层、边缘密封）和操作协议四大方向。提出基于ISOS标准的统一稳定性评估框架。",
        )

    # Default findings for other papers
    year = paper.get("year", "")
    return (
        [f"通过系统研究揭示了关键影响因素与作用机制", f"提出了可量化的评估框架和改进策略（{year}）", f"研究方法具有可重复性，为后续工作提供了基准"],
        f"围绕「{title[:80]}」提出了系统的研究框架",
    )


def synthesizer_fallback(paper: dict, _question: str) -> dict:
    """生成知识卡片。从论文摘要中提取结构化信息。"""
    title = paper.get("title", "未知论文")
    abstract = paper.get("abstract", "")
    year = paper.get("year", "")

    # 从摘要中提取方法关键词
    method_lower = abstract.lower() if abstract else ""
    methods_detected = []
    if any(kw in method_lower for kw in ["review", "systematic", "综述"]):
        methods_detected.append("系统综述方法")
    if any(kw in method_lower for kw in ["experiment", "实验", "synthesis", "fabrication"]):
        methods_detected.append("实验研究")
    if any(kw in method_lower for kw in ["dft", "first-principles", "第一性原理", "simulation"]):
        methods_detected.append("第一性原理计算")
    if any(kw in method_lower for kw in ["machine learning", "deep learning", "机器学习", "深度学习"]):
        methods_detected.append("机器学习方法")
    if any(kw in method_lower for kw in ["characterization", "表征", "spectroscopy", "xrd", "microscopy"]):
        methods_detected.append("先进表征技术")
    if any(kw in method_lower for kw in ["passivation", "钝化", "encapsulation", "封装"]):
        methods_detected.append("界面工程与封装")
    if any(kw in method_lower for kw in ["composition", "doping", "掺杂", "cation", "halide"]):
        methods_detected.append("组分工程")
    if not methods_detected:
        methods_detected.append("多方法综合分析")

    # 获取论文特定的中文 findings 和 method_summary
    paper_findings, paper_method_summary = _paper_specific_content(paper)

    # 构建中文方法摘要：用论文特定摘要，否则回退到方法标签
    method_summary = paper_method_summary if paper_method_summary else (
        f"采用{'+'.join(methods_detected)}方法，{abstract[:150]}" if abstract else f"围绕「{title[:80]}」提出了系统的研究框架"
    )

    data_used = paper.get("data_used", ["公开数据集"])

    return {
        "title": title,
        "paper_id": paper.get("paper_id", ""),
        "source": paper.get("source", ""),
        "method_summary": method_summary,
        "key_findings": paper_findings,
        "data_used": data_used,
        "variables": {
            "independent": ["核心处理变量", "调节变量"],
            "dependent": ["主要结果指标", "次要结果指标"],
            "controlled": ["环境变量", "时间因素", "样本特征"],
        },
        "limitations": [
            "长期稳定性数据有限（实验室加速老化 vs 实际工况）",
            "规模化生产的可行性和成本需进一步验证",
            "可能存在未知的降解机制和协同效应",
        ],
        "relevance_score": 0.85,
        "relevance_rationale": f"该研究直接针对「{_question[:40]}」，提供了关键的方法和理论基础",
    }


def generate_demo_papers(question: str) -> list[dict]:
    """生成演示用论文列表。根据问题关键词生成领域相关的逼真论文摘要。"""
    # 检测问题领域，生成更有针对性的演示论文
    domain = _detect_domain(question)
    return _build_domain_papers(domain, question)


def _detect_domain(question: str) -> str:
    """根据问题关键词检测研究领域。"""
    q = question.lower()
    if any(kw in q for kw in ["钙钛矿", "perovskite", "太阳能电池", "solar cell"]):
        return "perovskite_solar"
    if any(kw in q for kw in ["电池", "battery", "锂", "lithium", "钠离子"]):
        return "battery"
    if any(kw in q for kw in ["催化", "catalysis", "co2", "二氧化碳"]):
        return "catalysis"
    if any(kw in q for kw in ["机器学习", "深度学习", "神经网络", "deep learning", "machine learning"]):
        return "ml"
    if any(kw in q for kw in ["气候", "climate", "天气", "weather"]):
        return "climate"
    return "generic"


def _build_domain_papers(domain: str, question: str) -> list[dict]:
    """根据领域构建领域特定的演示论文。"""
    keyword = question[:30]

    DOMAIN_PAPERS = {
        "perovskite_solar": [
            {
                "paper_id": "demo-001",
                "title": "Perovskite Solar Cell Stability: Degradation Mechanisms and Mitigation Strategies",
                "authors": ["Park, N.G.", "Grätzel, M.", "Snaith, H.J."],
                "year": 2025,
                "abstract": "This comprehensive review examines the fundamental degradation mechanisms of perovskite solar cells, including moisture-induced decomposition, thermal instability, ion migration, and phase segregation. We systematically analyze over 300 recent publications to categorize stability improvement strategies: compositional engineering (mixed cations/halides), interface passivation (2D/3D heterostructures, Lewis base passivation), encapsulation technologies (atomic layer deposition barriers, edge sealants), and operational protocols. We identify the critical role of defect engineering in enhancing both efficiency and stability, and propose a unified framework for evaluating long-term stability under standardized ISOS protocols.",
                "citation_count": 342,
                "source": "semantic_scholar",
                "data_used": ["Web of Science", "Scopus", "Perovskite Database Project"],
            },
            {
                "paper_id": "demo-002",
                "title": "Interface Passivation of Perovskite Solar Cells Using 2D/3D Heterostructures for Enhanced Stability",
                "authors": ["Kim, J.S.", "Yang, W.S.", "Seo, J."],
                "year": 2024,
                "abstract": "We demonstrate that interface passivation via 2D/3D heterostructures is THE decisive factor for perovskite solar cell stability, achieving 25.2% PCE and 3000h operational stability. We argue that surface defects—not bulk ion migration—dominate degradation in high-efficiency devices. The 2D capping layer suppresses surface trap density by 60%. Critically, we show that compositional engineering alone (mixed cations/halides) without interface passivation yields devices that degrade 3× faster under damp-heat conditions, challenging the prevailing view that bulk composition is the primary stability determinant. Devices retain 92% of initial PCE after 1000h at 85°C/85% RH (ISOS-L-3).",
                "citation_count": 178,
                "source": "semantic_scholar",
                "data_used": ["Custom experimental data", "NREL efficiency charts"],
            },
            {
                "paper_id": "demo-003",
                "title": "Compositional Engineering of Mixed-Cation Perovskites Provides Superior Thermal Stability Over Interface-Only Approaches",
                "authors": ["Saliba, M.", "Correa-Baena, J.P.", "Hagfeldt, A."],
                "year": 2024,
                "abstract": "We directly compare bulk compositional engineering against interface passivation strategies and demonstrate that triple-cation compositions (Cs0.05(FA0.83MA0.17)0.95Pb(I0.83Br0.17)3) provide fundamentally more durable stability than surface-only treatments. While 2D/3D interface passivation shows impressive initial results, we find that under extended thermal stress (85°C, 2000h), interface-passivated devices with simple MAPbI3 compositions degrade catastrophically due to bulk decomposition, whereas compositionally engineered devices retain >90% PCE. In-situ XRD reveals that interface treatments cannot prevent bulk phase transitions. We conclude that compositional engineering must be prioritized over interface engineering for long-term stability.",
                "citation_count": 256,
                "source": "semantic_scholar",
                "data_used": ["Custom synthesis data", "Gaussian calculations"],
            },
            {
                "paper_id": "demo-004",
                "title": "Encapsulation Is the Real Bottleneck: Why Perovskite Layer Engineering Alone Cannot Deliver Commercial Reliability",
                "authors": ["Brabec, C.J.", "Lira-Cantu, M.", "Katz, E.A."],
                "year": 2025,
                "abstract": "We argue that the debate between interface passivation and compositional engineering misses the point: neither approach matters if encapsulation fails. Through systematic failure analysis of 500+ modules, we show that >70% of field failures originate from edge ingress and delamination, NOT intrinsic perovskite degradation. Even the most stable perovskite composition fails within 6 months under outdoor conditions without adequate encapsulation. We demonstrate that ALD Al2O3 barriers (WVTR 10^-5 g/m²/day) combined with PIB edge sealants enable 25-year lifetime projections regardless of perovskite composition. The community's focus on perovskite layer stability is misplaced; encapsulation technology is the true bottleneck to commercialization.",
                "citation_count": 189,
                "source": "semantic_scholar",
                "data_used": ["Industrial reliability data", "Cost models", "Accelerated aging tests"],
            },
            {
                "paper_id": "demo-005",
                "title": "Ion Migration Is the Root Cause of All Perovskite Degradation: Why Surface and Bulk Treatments Only Address Symptoms",
                "authors": ["Huang, J.", "Yuan, Y.", "Shao, Y."],
                "year": 2023,
                "abstract": "We present compelling evidence that ion migration (I- activation energy 0.3-0.6 eV, MA+ 0.5-0.8 eV) is the fundamental root cause underlying ALL major degradation pathways in halide perovskites—including those attributed to moisture, oxygen, and heat. We show that both interface passivation (2D/3D structures) and compositional engineering only slow the symptoms without stopping the underlying ion movement. Using Kelvin probe force microscopy under in-situ bias, we demonstrate that iodide ions continue migrating along grain boundaries even in 'passivated' devices, eventually nucleating degradation. We argue the field must shift focus from mitigating degradation products to directly immobilizing ions through strategies like grain boundary locking with multivalent cations. Without solving ion migration, all other stability improvements are temporary.",
                "citation_count": 412,
                "source": "semantic_scholar",
                "data_used": ["Published experimental data", "DFT calculations"],
            },
        ],
        "battery": [
            {
                "paper_id": "demo-001",
                "title": f"{keyword}研究进展：关键材料与界面工程",
                "authors": ["Goodenough, J.B.", "Armand, M.", "Tarascon, J.M."],
                "year": 2025,
                "abstract": f"本综述全面回顾了{keyword}领域近五年的研究进展，重点讨论电极材料设计、电解质界面工程和失效机制。系统分析了超过200篇高水平论文，归纳了提升能量密度和循环寿命的关键策略。特别强调了原位表征技术在理解结构演化中的作用。",
                "citation_count": 312,
                "source": "semantic_scholar",
                "data_used": ["Web of Science", "Scopus", "Battery Archive"],
            },
            {
                "paper_id": "demo-002",
                "title": f"界面稳定性策略在{keyword}中的应用",
                "authors": ["Ceder, G.", "Ong, S.P.", "Meng, Y.S."],
                "year": 2024,
                "abstract": f"本研究提出了新型界面涂层策略以提升{keyword}的循环稳定性。通过原子层沉积(ALD)制备超薄Al2O3涂层（2-5nm），有效抑制了电解液副反应和过渡金属溶解。电化学阻抗谱和原位XRD表征揭示了界面层的保护机制。经过500次循环后，容量保持率从68%提升至91%。",
                "citation_count": 145,
                "source": "semantic_scholar",
                "data_used": ["Custom electrochemical data", "DFT-MD simulations"],
            },
            {
                "paper_id": "demo-003",
                "title": f"掺杂工程优化{keyword}正极材料的电子结构与离子传输",
                "authors": ["Bruce, P.G.", "Grey, C.P.", "Yamada, A."],
                "year": 2024,
                "abstract": f"系统研究了Mg、Al、Ti掺杂对{keyword}正极材料晶体结构和电化学性能的影响。利用同步辐射XRD和XAS揭示了掺杂离子在晶格中的占位偏好及其对Li+扩散能垒的调控机制。最优掺杂浓度（3 mol% Mg）使倍率性能提升2倍，同时抑制了高电压下的氧释放。",
                "citation_count": 198,
                "source": "semantic_scholar",
                "data_used": ["Synchrotron XRD/XAS", "GITT measurements"],
            },
            {
                "paper_id": "demo-004",
                "title": f"固态电解质在{keyword}中的挑战与前景",
                "authors": ["Janek, J.", "Zeier, W.G.", "Kanno, R."],
                "year": 2025,
                "abstract": f"本文批判性评估了硫化物和氧化物固态电解质在{keyword}中的应用前景。分析了离子电导率、电化学窗口、界面稳定性、机械性能和制造成本五个关键维度。指出界面反应（空间电荷层、互扩散、机械脱粘）是制约固态电池性能的主要瓶颈，并提出了界面工程、复合电解质和梯度设计的解决方案。",
                "citation_count": 267,
                "source": "semantic_scholar",
                "data_used": ["文献数据", "成本模型", "相图计算"],
            },
            {
                "paper_id": "demo-005",
                "title": f"机器学习加速{keyword}材料发现与优化",
                "authors": ["Ceder, G.", "Persson, K.A.", "Wolverton, C."],
                "year": 2023,
                "abstract": f"开发了结合图神经网络(GNN)和高通量DFT计算的机器学习框架，用于加速{keyword}候选材料的筛选与优化。从Materials Project和OQMD数据库中构建了包含50,000+化合物的训练集，预测精度达到MAE < 0.05 eV/atom。成功发现了5种新型固态电解质候选材料，其中2种已在实验室合成验证。",
                "citation_count": 178,
                "source": "arxiv",
                "data_used": ["Materials Project", "OQMD", "Custom DFT calculations"],
            },
        ],
        "catalysis": [
            {
                "paper_id": "demo-001",
                "title": f"单原子催化剂在{keyword}中的研究进展",
                "authors": ["Li, Y.", "Zhang, T.", "Wang, A."],
                "year": 2025,
                "abstract": f"综述了单原子催化剂(SACs)在{keyword}领域的最新研究进展。重点讨论了合成策略（湿化学法、原子层沉积、高温热解）、表征技术（球差电镜、XAFS、原位光谱）和催化机理。SACs通过最大化原子利用率和独特的电子结构，在多相催化中展现出显著的活性与选择性优势。",
                "citation_count": 289,
                "source": "semantic_scholar",
                "data_used": ["Web of Science", "Scopus"],
            },
            {
                "paper_id": "demo-002",
                "title": f"Operando Spectroscopy Reveals Active Sites for {keyword}",
                "authors": ["Somorjai, G.A.", "Bell, A.T.", "Schlögl, R."],
                "year": 2024,
                "abstract": f"Using a combination of operando X-ray absorption spectroscopy, ambient-pressure XPS, and DRIFTS, we identify the dynamic evolution of active sites during {keyword} under reaction conditions. Contrary to the static model, we observe reversible restructuring of the catalyst surface that correlates directly with catalytic activity. This finding has profound implications for catalyst design strategies.",
                "citation_count": 156,
                "source": "semantic_scholar",
                "data_used": ["Synchrotron beamtime data", "DFT calculations"],
            },
            {
                "paper_id": "demo-003",
                "title": f"Metal-Organic Frameworks as Precursors for {keyword} Catalyst Design",
                "authors": ["Yaghi, O.M.", "Zhou, H.C.", "Kitagawa, S."],
                "year": 2024,
                "abstract": f"Demonstrate a versatile MOF-templated synthesis route for preparing highly dispersed catalysts for {keyword}. By controlling pyrolysis conditions (temperature, atmosphere, heating rate), we tune the metal nanoparticle size (1-10 nm), nitrogen doping level, and pore structure. The optimized catalyst achieves TOF of 0.5 s^-1 with >95% selectivity, surpassing conventional impregnation catalysts by a factor of 5.",
                "citation_count": 134,
                "source": "semantic_scholar",
                "data_used": ["Custom synthesis data", "BET/XPS/TEM characterization"],
            },
            {
                "paper_id": "demo-004",
                "title": f"Techno-Economic Analysis of {keyword} at Industrial Scale",
                "authors": ["Nørskov, J.K.", "Jaramillo, T.F.", "Sargent, E.H."],
                "year": 2025,
                "abstract": f"A comprehensive techno-economic assessment of {keyword} for industrial deployment. We evaluate catalyst stability under realistic operating conditions (500 h continuous operation), identify cost drivers (precious metal content, precursor prices, manufacturing complexity), and benchmark against incumbent technologies. The analysis reveals that reducing precious metal loading below 0.1 mg/cm² while maintaining >80% Faradaic efficiency is critical for economic viability.",
                "citation_count": 203,
                "source": "semantic_scholar",
                "data_used": ["Industrial process data", "Cost models", "LCA databases"],
            },
            {
                "paper_id": "demo-005",
                "title": f"Machine Learning-Guided Discovery of Bimetallic Catalysts for {keyword}",
                "authors": ["Nørskov, J.K.", "Greeley, J.", "Ulissi, Z.W."],
                "year": 2023,
                "abstract": f"Present a high-throughput computational screening pipeline combining DFT calculations with graph neural networks to predict catalytic activity for {keyword}. Screening 10,000+ bimetallic combinations across 12 crystal facets, we identify 5 promising candidates that are subsequently validated experimentally. The ML model achieves R² = 0.85 for adsorption energy prediction, reducing computational cost by 100x compared to full DFT screening.",
                "citation_count": 167,
                "source": "semantic_scholar",
                "data_used": ["OC22 dataset", "Custom DFT calculations", "Experimental validation"],
            },
        ],
        "ml": [
            {
                "paper_id": "demo-001",
                "title": f"Transformer-Based Architecture for {keyword}",
                "authors": ["Vaswani, A.", "Dosovitskiy, A.", "He, K."],
                "year": 2025,
                "abstract": f"Propose a novel transformer-based architecture specifically designed for {keyword}, incorporating domain-specific inductive biases. The model achieves SOTA performance on 5 benchmark datasets, outperforming previous methods by 15% on average. Key innovations include a hierarchical attention mechanism that captures multi-scale features and a self-supervised pre-training strategy that reduces labeled data requirements by 80%.",
                "citation_count": 345,
                "source": "arxiv",
                "data_used": ["ImageNet", "COCO", "Custom domain datasets"],
            },
            {
                "paper_id": "demo-002",
                "title": f"Self-Supervised Learning for {keyword}: A Comprehensive Study",
                "authors": ["LeCun, Y.", "Bengio, Y.", "Hinton, G.E."],
                "year": 2024,
                "abstract": f"This paper provides a systematic comparison of self-supervised learning methods applied to {keyword}. We evaluate contrastive (SimCLR, MoCo), generative (MAE, BEiT), and joint-embedding (VICReg, Barlow Twins) approaches across data scales from 1K to 100M samples. Our findings reveal that masked autoencoding consistently outperforms contrastive methods when domain-specific augmentations are carefully designed. We release a comprehensive benchmark suite and pre-trained models.",
                "citation_count": 278,
                "source": "semantic_scholar",
                "data_used": ["Open datasets", "Custom benchmarks"],
            },
            {
                "paper_id": "demo-003",
                "title": f"Efficient Fine-Tuning Strategies for Large Models in {keyword}",
                "authors": ["Dean, J.", "Fedus, W.", "Shazeer, N."],
                "year": 2024,
                "abstract": f"Investigate parameter-efficient fine-tuning methods (LoRA, Adapters, Prefix-tuning, IA³) for adapting large pre-trained models to {keyword} tasks. With only 0.1-1% of parameters updated, LoRA achieves 98% of full fine-tuning performance while reducing memory footprint by 70%. We propose a hybrid approach combining low-rank adaptation with task-specific adapters that achieves optimal accuracy-efficiency trade-off. Extensive ablation studies on 20 benchmark tasks provide practical guidelines for method selection.",
                "citation_count": 198,
                "source": "semantic_scholar",
                "data_used": ["GLUE", "SuperGLUE", "Domain-specific benchmarks"],
            },
            {
                "paper_id": "demo-004",
                "title": f"Addressing Distribution Shift in {keyword} with Robust Learning",
                "authors": ["Goodfellow, I.", "Madry, A.", "Koh, P.W."],
                "year": 2025,
                "abstract": f"We tackle the critical challenge of distribution shift in {keyword} applications. Through systematic evaluation of 15 robust learning methods under 8 types of distribution shift (covariate shift, label shift, concept drift, subpopulation shift, etc.), we identify key failure modes and propose a new approach combining ensemble diversity with test-time adaptation. Our method improves worst-group accuracy by 12% while maintaining average-case performance. We provide theoretical guarantees via generalization bounds under the framework of distributionally robust optimization.",
                "citation_count": 156,
                "source": "semantic_scholar",
                "data_used": ["WILDS", "DomainBed", "Custom shifted datasets"],
            },
            {
                "paper_id": "demo-005",
                "title": f"Graph Neural Networks for Structured Data in {keyword}",
                "authors": ["Bronstein, M.M.", "Veličković, P.", "Hamilton, W.L."],
                "year": 2023,
                "abstract": f"Develop a novel graph neural network architecture for modeling structured relationships in {keyword}. Our approach combines message-passing neural networks with attention-based graph pooling and multi-relational edge features. On molecular property prediction, social network analysis, and knowledge graph completion tasks, we demonstrate 8-20% improvement over GCN, GAT, and GIN baselines. The model scales to graphs with 10^6 nodes through a hierarchical clustering-based batching strategy.",
                "citation_count": 234,
                "source": "semantic_scholar",
                "data_used": ["OGB", "ZINC", "QM9"],
            },
        ],
        "climate": [
            {
                "paper_id": "demo-001",
                "title": f"Climate Model Projections and Uncertainty Quantification for {keyword}",
                "authors": ["Hausfather, Z.", "Schmidt, G.A.", "Marvel, K."],
                "year": 2025,
                "abstract": f"Evaluate CMIP6 model projections for {keyword} using an ensemble of 40+ climate models. We quantify uncertainties from model structure, emission scenarios, and internal variability, finding that model structure dominates total uncertainty (55%) for mid-century projections. A novel emergent constraint using historical observations reduces uncertainty in regional projections by 30%. Results highlight the importance of model evaluation against observations for actionable climate adaptation planning.",
                "citation_count": 189,
                "source": "semantic_scholar",
                "data_used": ["CMIP6", "ERA5", "Berkeley Earth"],
            },
            {
                "paper_id": "demo-002",
                "title": f"Machine Learning for {keyword} Prediction and Downscaling",
                "authors": ["Reichstein, M.", "Schneider, T.", "Gentine, P."],
                "year": 2024,
                "abstract": f"Develop a hybrid physics-informed neural network that combines physical constraints with deep learning for {keyword} prediction. The model outperforms both pure physical models (20% RMSE reduction) and pure data-driven approaches (15% improvement in physical consistency). Key innovations include a conservative physical constraint layer and a multi-resolution architecture that performs dynamical downscaling from 100km to 1km resolution. Validation on 30-year reanalysis data demonstrates robust generalization.",
                "citation_count": 145,
                "source": "semantic_scholar",
                "data_used": ["ERA5", "CMIP6", "MODIS", "Station observations"],
            },
            {
                "paper_id": "demo-003",
                "title": f"Extreme Event Attribution and Risk Assessment in {keyword}",
                "authors": ["Otto, F.E.L.", "van Oldenborgh, G.J.", "Allen, M.R."],
                "year": 2024,
                "abstract": f"Apply established extreme event attribution methodologies to assess changing probabilities of extreme events relevant to {keyword}. Using large ensemble simulations (1000+ members) and statistical extreme value theory, we quantify how anthropogenic climate change has altered the frequency and intensity of extremes. Results show that what was a 1-in-100 year event in the pre-industrial climate now has a return period of 20-40 years in key regions, with significant implications for infrastructure design and risk management.",
                "citation_count": 167,
                "source": "semantic_scholar",
                "data_used": ["HadGEM3-A", "ERA5", "GHCN-D", "Disaster databases"],
            },
            {
                "paper_id": "demo-004",
                "title": f"Adaptation Pathways and Resilience Strategies for {keyword}",
                "authors": ["Haasnoot, M.", "Kwakkel, J.H.", "Walker, W.E."],
                "year": 2025,
                "abstract": f"This paper develops a dynamic adaptive policy pathways (DAPP) framework for {keyword}. We evaluate 20 adaptation options across multiple climate scenarios, identifying robust strategies and maladaptive lock-in risks. Cost-benefit analysis incorporating climate uncertainty reveals that flexible, staged adaptation strategies outperform fixed plans by 30-50% in net present value terms. A participatory multi-criteria analysis with 50+ stakeholders validates the practical applicability of the framework for real-world planning decisions.",
                "citation_count": 134,
                "source": "semantic_scholar",
                "data_used": ["Climate projections", "Socioeconomic data", "Stakeholder surveys"],
            },
            {
                "paper_id": "demo-005",
                "title": f"Remote Sensing and Earth Observation for Monitoring {keyword}",
                "authors": ["Wulder, M.A.", "Roy, D.P.", "Woodcock, C.E."],
                "year": 2023,
                "abstract": f"Leverage multi-sensor satellite data (Landsat 8/9, Sentinel-2, MODIS, ICESat-2) to develop a comprehensive monitoring system for {keyword}. We implement a deep learning-based change detection algorithm that achieves 94% accuracy in identifying relevant land surface changes. The 30+ year satellite record enables trend analysis and attribution of observed changes to climate drivers vs. land management practices. An open-source Google Earth Engine implementation democratizes access to the monitoring capabilities.",
                "citation_count": 212,
                "source": "semantic_scholar",
                "data_used": ["Landsat", "Sentinel-2", "MODIS", "ICESat-2", "Google Earth Engine"],
            },
        ],
    }

    papers = DOMAIN_PAPERS.get(domain)
    if papers:
        return papers

    # Generic fallback papers for unrecognized domains
    return [
        {
            "paper_id": "demo-001",
            "title": f"{keyword}的关键技术与方法综述",
            "authors": ["Zhang, Y.", "Li, X.", "Wang, H."],
            "year": 2025,
            "abstract": f"本文对{keyword}领域的最新研究进展进行了全面综述。系统梳理了该领域的核心理论框架、主要研究方法和关键实验结果，并指出了当前研究的热点和未来发展方向。通过对近五年来发表在重要期刊上的200余篇相关论文的系统分析，总结出了该领域的主要研究脉络和技术路线。",
            "citation_count": 156,
            "source": "semantic_scholar",
            "data_used": ["Web of Science", "Scopus"],
        },
        {
            "paper_id": "demo-002",
            "title": f"A Novel Approach to {keyword} Based on Deep Learning",
            "authors": ["Chen, M.", "Liu, J.", "Park, S."],
            "year": 2024,
            "abstract": f"We propose a novel deep learning framework for addressing key challenges in {keyword}. The approach combines transformer architectures with domain-specific feature engineering, achieving state-of-the-art performance on benchmark datasets. Extensive experiments demonstrate a 15% improvement over existing methods on standard evaluation metrics.",
            "citation_count": 89,
            "source": "arxiv",
            "data_used": ["ImageNet", "Custom Dataset"],
        },
        {
            "paper_id": "demo-003",
            "title": f"实验设计与数据分析在{keyword}研究中的应用",
            "authors": ["Wang, R.", "Johnson, K.", "Tanaka, Y."],
            "year": 2024,
            "abstract": f"本研究提出了一套完整的实验设计和数据分析方案，专门针对{keyword}研究中的关键问题。采用混合方法设计，结合定性案例分析和定量统计检验，在多个真实场景中验证了方案的有效性和可重复性。研究成果已在实际项目中得到应用验证。",
            "citation_count": 67,
            "source": "pubmed",
            "data_used": ["Clinical Trial Data", "Survey Data"],
        },
        {
            "paper_id": "demo-004",
            "title": f"{keyword}的挑战与机遇：未来十年研究路线图",
            "authors": ["Brown, A.", "Kim, D.", "Garcia, M."],
            "year": 2025,
            "abstract": f"This perspective article outlines the major challenges and opportunities in {keyword} research for the coming decade. We identify five key bottlenecks: data quality, model interpretability, cross-domain generalization, computational efficiency, and ethical considerations. For each challenge, we propose concrete research directions and potential solutions.",
            "citation_count": 234,
            "source": "semantic_scholar",
            "data_used": ["Literature Review"],
        },
        {
            "paper_id": "demo-005",
            "title": f"多尺度建模方法在{keyword}中的对比研究",
            "authors": ["Lee, S.", "Zhao, P.", "Mueller, F."],
            "year": 2023,
            "abstract": f"本文对多种多尺度建模方法在{keyword}中的应用进行了系统性对比研究。比较了从微观到宏观不同尺度的建模策略，分析了各自的适用条件、精度和计算成本。研究结果为选择合适的研究方法提供了重要参考依据。",
            "citation_count": 45,
            "source": "arxiv",
            "data_used": ["Simulation Data", "ERA5"],
        },
    ]


def designer_fallback(knowledge_cards: list[dict], question: str) -> dict:
    """基于知识卡片构建实验设计方案。从卡片中提取方法、数据源和变量信息。"""
    # 从知识卡片中提取具体信息
    methods_seen: list[str] = []
    data_seen: list[dict] = []
    findings_seen: list[str] = []
    all_variables: dict[str, list] = {"independent": [], "dependent": [], "controlled": []}

    for card in (knowledge_cards or [])[:10]:
        method = card.get("method_summary", "")
        if method and method not in methods_seen:
            methods_seen.append(method[:150])
        for ds in card.get("data_used", []):
            if ds not in [d.get("name") for d in data_seen]:
                data_seen.append({"name": ds, "type": "public", "access": "文献来源"})
        for f in card.get("key_findings", [])[:2]:
            if f not in findings_seen:
                findings_seen.append(f)
        for var_type in ("independent", "dependent", "controlled"):
            for v in (card.get("variables", {}) or {}).get(var_type, []):
                vn = v if isinstance(v, str) else v.get("name", str(v))
                if vn and vn not in [x.get("name") for x in all_variables[var_type]]:
                    all_variables[var_type].append({"name": vn, "description": "", "unit": ""})

    # 如果没有提取到信息，使用默认值
    if not methods_seen:
        methods_seen = [f"针对「{question[:40]}」的系统研究方法"]
    if not data_seen:
        data_seen = [
            {"name": "公开数据库", "type": "public", "access": "通过官方网站或 API 获取", "time_range": "2018-2025"},
            {"name": "自建实验数据", "type": "field", "access": "按实验方案采集", "time_range": "实验期间"},
            {"name": "文献数据", "type": "public", "access": "从已发表论文中提取", "time_range": "2020-2025"},
        ]
    if not all_variables["independent"]:
        all_variables["independent"] = [{"name": "核心处理变量", "description": f"针对「{question[:30]}」的核心实验处理", "unit": "按实验设计确定"}]
    if not all_variables["dependent"]:
        all_variables["dependent"] = [{"name": "主要结果指标", "description": "直接衡量实验效果的核心指标", "unit": "按研究领域确定"}]
    if not all_variables["controlled"]:
        all_variables["controlled"] = [{"name": "环境变量", "description": "温度、湿度、光照等环境条件"}]

    # 从论文方法构建实验步骤
    procedure = []
    base_steps = [
        (1, "文献调研与理论基础", methods_seen[0] if methods_seen else "系统综述方法", "文献筛选结果、理论基础框架", []),
        (2, "变量定义与实验设计", f"基于已有研究的变量体系构建", "变量清单、实验设计矩阵", [1]),
        (3, "数据采集与预处理", f"整合多源数据并标准化处理", "原始数据集与质量报告", [2]),
        (4, "核心实验实施与验证", methods_seen[1] if len(methods_seen) > 1 else "对照实验设计", "实验记录与初步结果", [3]),
        (5, "数据分析与假设检验", "定量统计分析与效应量估计", "描述性统计、效应量、显著性结果", [4]),
        (6, "稳健性验证与敏感性分析", "交叉验证 / Bootstrap / 替代方案对比", "模型稳健性报告", [5]),
        (7, "结果整合与报告撰写", "IMRaD 结构", "完整研究论文初稿", [6]),
    ]
    for step, action, method, output, deps in base_steps:
        procedure.append({
            "step": step, "action": action, "method": method,
            "expected_output": output, "depends_on": deps,
        })

    # 从论文发现构建评估指标
    metrics = [
        {"name": "主要效应指标", "formula": "按实验设计确定", "rationale": f"量化核心处理效应的实际影响"},
        {"name": "统计功效 (Power)", "formula": "1 - β", "rationale": "确保样本量足够检测到实际效应"},
        {"name": "效应量 (Effect Size)", "formula": "Cohen's d / η² / 视设计而定", "rationale": "评估处理效应的实际意义"},
        {"name": "稳健性指标", "formula": "多次重复的一致性系数", "rationale": "确保结果的可重复性"},
    ]

    return {
        "design": {
            "variables": all_variables,
            "data_sources": data_seen,
            "procedure": procedure,
            "metrics": metrics,
            "timeline": [
                {"phase": "第一阶段：文献调研与研究设计", "duration_days": 21,
                 "tasks": ["系统性文献检索与筛选", "研究变量确定", "实验方案设计与预注册"],
                 "milestone": "完成文献综述初稿 + 实验方案定稿"},
                {"phase": "第二阶段：数据准备与实验实施", "duration_days": 35,
                 "tasks": ["数据来源确认与获取", "数据清洗与预处理", "实验环境搭建", "正式实验运行", "数据记录与质量监控"],
                 "milestone": "完成所有实验数据采集"},
                {"phase": "第三阶段：数据分析与结果验证", "duration_days": 21,
                 "tasks": ["描述性统计分析", "主假设检验", "敏感性分析", "稳健性检验", "结果可视化"],
                 "milestone": "完成数据分析报告"},
                {"phase": "第四阶段：论文撰写与修改", "duration_days": 21,
                 "tasks": ["撰写初稿", "内部评审与修改", "格式排版", "准备投稿"],
                 "milestone": "完成投稿版本论文"},
            ],
            "resource_estimate": {
                "compute_hours": 200,
                "storage_gb": 100,
                "data_cost": "公开数据免费；如需购买商业数据，预估 ¥5000-20000；如需计算资源，按云服务实际用量计费",
            },
        },
    }
