"""Structured content. Every factual claim is traceable to a source noted
next to it (repository README, portfolio page, or public GitHub data).
Verified on 2026-12-12. Update this file, then run build.py.
"""

PROFILE = {
    "name": "SANJOG SANTRA",
    "handle": "sanjog1000",
    "role": "CUDA · GPU architecture · HPC · efficient AI infrastructure",
    # portfolio /about: "Third semester, November 2026", B.Tech CSE, IIEST Shibpur
    "program": "B.Tech CSE · 2nd year",
    "school": "IIEST Shibpur",
    "location": "India",
    # current README footer quote (author's own words)
    "quote": "Building, measuring and understanding high-performance systems, not just using them.",
}

# rotating hero taglines: each one is a true statement about current work
TAGLINES = [
    "tiling GEMM kernels for register reuse",
    "routing vector search to CPU or CUDA",
    "tracing rays through a BVH on the GPU",
    "optimizing LLM inference on an A100",
]

LINKS = {
    "portfolio": "https://sanjogsantra.netlify.app/",
    "writing": "https://sanjogsantra.netlify.app/blog",
    "research": "https://sanjogsantra.netlify.app/research",
    "github": "https://github.com/sanjog1000",
    "repos": "https://github.com/sanjog1000?tab=repositories",
    "linkedin": "https://www.linkedin.com/in/sanjog-santra-72497b244/",
    "x": "https://x.com/Sanjogsantrsoc8",
    "email": "mailto:sanjogsantraofficial10@gmail.com",
}

CONTACT = [
    # key, label, handle shown, link
    ("github", "GitHub", "sanjog1000", LINKS["github"]),
    ("linkedin", "LinkedIn", "sanjog-santra", LINKS["linkedin"]),
    ("x", "X", "@Sanjogsantrsoc8", LINKS["x"]),
    ("email", "Email", "sanjogsantraofficial10", LINKS["email"]),
]

# portfolio /blog (both published Dec 3, 2026)
WRITING = [
    {
        "title": "Building AetherTrace",
        "sub": "Numerical robustness, Monte Carlo sampling and performance engineering in a CUDA path tracer",
        "meta": "GPU graphics · CUDA · Monte Carlo",
        "url": "https://sanjogsantra.netlify.app/blog/aethertrace-technical-blog",
    },
    {
        "title": "Inside LuminaryRenderer",
        "sub": "From ray-sphere intersections to Monte Carlo light transport and HDR bloom",
        "meta": "CPU graphics · C++17 · HDR",
        "url": "https://sanjogsantra.netlify.app/blog/luminaryrenderer-cpu-path-tracer",
    },
]

# Identity console (portfolio /about and current README)
WHOAMI = [
    ("name", "Sanjog Santra"),
    ("program", "B.Tech Computer Science & Engineering, 2nd year"),
    ("institute", "IIEST Shibpur, India"),
    ("focus", "CUDA, GPU architecture, HPC, systems, AI inference"),
    ("building", "gemm-foundry  +  HopperKV"),
    ("reading", "Programming Massively Parallel Processors"),
    ("seeking", "research collaboration and internships"),
]

# portfolio /about: "implement an algorithm, check its behavior, find where it spends its time"
METHOD = ["IMPLEMENT", "VERIFY", "MEASURE", "OPTIMIZE"]

# ------------------------------------------------------------------ projects
# The single project registry. Everything else (README order, card numbering,
# alt text, compact cards) is derived from it.
#   tier      "featured": has its own animated component (module in "component")
#             "additional": rendered by the shared compact card (components/project_card.py)
#   order     display order inside its tier (lower first)
#   visible   False keeps a project out of the README and assets entirely
#   verified  must be True before a project can be visible
#   layout    featured only: "full" (1000 wide) or "half" (490 wide, paired in order)
# Add a project: copy the AetherCore entry. Promote: set tier "featured" and write
# a component. Demote: set tier "additional" (it then needs metrics + tags only).
PROJECT_LIMITS = {"featured": 5, "additional": 4}   # overflow is reachable via "All repositories"

PROJECTS = {
    "hopperkv": {
        "motion": "Schematic animation of a paged KV-cache decode step (illustrative, not a profiled trace).",
        "name": "HopperKV", "tier": "featured", "order": 1, "visible": True, "verified": True,
        "component": "hopperkv", "layout": "full",
        "repo": "https://github.com/sanjog1000/hopper-weave",
        "page": "https://sanjogsantra.netlify.app/projects/hopperkv",
        # owner's status update, 2026-12-13 (the public README predates it)
        "status": "VALIDATED ON NVIDIA A100 · OPTIMIZING",
        "sub": "A C++17/CUDA LLM inference engine for KV-cache management and Hopper-aware execution",
        "built": ["validated on NVIDIA A100", "CUDA error handling", "RAII device buffers", "tensor shape/stride metadata"],
        "ongoing": ["correctness refinement", "performance optimization"],
        "planned": ["TMA", "WGMMA", "FP8", "H100 tuning"],
        "stack": "C++17 · CUDA · CMake · validated: A100 · target: Hopper",
        "summary": ("C++17/CUDA LLM inference engine for KV-cache management. *Validated on NVIDIA A100*; "
                    "correctness refinement and performance optimization are under way, and Hopper-specific "
                    "TMA, WGMMA and FP8 paths are future work. No benchmarks published yet."),
    },
    "gemm": {
        "motion": "Animation of tiles loading into shared memory and accumulating through register blocking.",
        "name": "gemm-foundry", "tier": "featured", "order": 2, "visible": True, "verified": True,
        "component": "gemm", "layout": "full",
        "repo": "https://github.com/sanjog1000/gemm-foundry",
        "page": "https://sanjogsantra.netlify.app/projects/gemm-foundry",
        "status": "A100-VALIDATED · OPTIMIZING",
        "sub": "An architecture-aware CUDA GEMM library, from SIMT baselines to Tensor Core paths",
        # kernel names: public README; statuses: owner's update, 2026-12-13
        "ladder": [
            ("naive", "validated"),
            ("tiled smem", "validated"),
            ("register-blocked", "validated"),
            ("WMMA tensor core", "in progress"),
            ("Ampere async", "in progress"),
            ("Hopper TMA/WGMMA", "planned"),
        ],
        "metrics": [
            ("A100", "validated on NVIDIA A100 (SM80)"),
            ("cuBLAS", "comparison under way"),
            ("4", "dtypes dispatched: FP32 · FP64 · FP16 · FP8"),
        ],
        "stack": "C++17 · CUDA · CMake · Apache-2.0",
        "summary": ("architecture-aware CUDA GEMM library. Naive, tiled and register-blocked kernels are "
                    "*validated on NVIDIA A100*; advanced optimization and benchmarking against cuBLAS are under "
                    "way, with results not yet published."),
    },
    "deepseekr": {
        "motion": "Animation of an HNSW search: greedy descent, beam search, top-k selection, rerank and fusion.",
        "name": "DeepSeekr", "tier": "featured", "order": 3, "visible": True, "verified": True,
        "component": "deepseekr", "layout": "full",
        "repo": "https://github.com/sanjog1000/DeepSeekr",
        "page": "https://sanjogsantra.netlify.app/projects/deepseekr",
        "status": "OPEN SOURCE · BENCHMARKED VS FAISS",
        "sub": "A heterogeneous CPU-GPU retrieval engine: five native ANN indexes, CUDA search, BM25 + hybrid ranking",
        # DeepSeekr README "Performance evaluation and comparison with FAISS" (FAISS 1.16.1,
        # three fresh processes per profile, native search only: no encoding, HTTP or index load)
        "metrics": [
            ("1M", "vectors · IVF-PQ on NVIDIA L4", "Recall@10 0.960 · 39.5× faster than its exact Flat"),
            ("1.96×", "lower p50 than FAISS · exact Flat CPU", "Quora 100K × 384D · Recall@10 1.0 · EPYC"),
            ("74 MiB", "exact index vs FAISS 146 MiB", "FP16 rows · same Quora workload"),
        ],
        "stack": "C++17 · CUDA · SIMD · Python gateway · React UI",
        "caveat": "FAISS 1.16.1 leads CUDA exact-Flat latency · search-only timings",
        "summary": ("heterogeneous CPU–GPU retrieval engine with five native indexes, CUDA Flat FP16 and IVF-PQ, "
                    "and BM25 + hybrid ranking. Evaluated against FAISS 1.16.1: 1.96× lower exact-Flat p50 on CPU "
                    "with half the index size, and IVF-PQ at one million vectors on an NVIDIA L4 with 0.960 "
                    "Recall@10. FAISS stays faster on CUDA exact search."),
    },
    "aethertrace": {
        "motion": "Actual render, with an animated BVH traversal.",
        "name": "AetherTrace", "tier": "featured", "order": 4, "visible": True, "verified": True,
        "component": "aethertrace", "layout": "half",
        "repo": "https://github.com/sanjog1000/AetherTrace",
        "page": "https://sanjogsantra.netlify.app/projects/aethertrace",
        "article": "https://sanjogsantra.netlify.app/blog/aethertrace-technical-blog",
        "status": "CUDA PATH TRACER",
        "sub": "Monte Carlo light transport with BVH/AABB acceleration, NEE + MIS and GGX sampling",
        # AetherTrace README measurement tables (Tesla T4, CUDA 13.0.88)
        "metrics": [("1.47×", "Round 7→8, 8 SPP"), ("−54.4%", "MSE @ 32 SPP (VNDF)")],
        "stack": "C++17 · CUDA · CURAND",
        "summary": "CUDA path tracer with BVH acceleration, NEE + MIS and GGX sampling, measured on a T4.",
    },
    "luminary": {
        "motion": "The actual 2500 by 1600 render at 150 samples per pixel, with an illustrative noise fade as samples accumulate.",
        "name": "LuminaryRenderer", "tier": "featured", "order": 5, "visible": True, "verified": True,
        "component": "luminary", "layout": "half",
        "repo": "https://github.com/sanjog1000/LuminaryRenderer",
        "page": "https://sanjogsantra.netlify.app/blog/luminaryrenderer-cpu-path-tracer",
        "article": "https://sanjogsantra.netlify.app/blog/luminaryrenderer-cpu-path-tracer",
        "status": "CPU PATH TRACER",
        "sub": "A C++17 Monte Carlo renderer with thin-lens depth of field, value noise, HDR tone mapping and bloom",
        # LuminaryRenderer README: 2500 × 1600 at 150 samples per pixel
        "metrics": [("150", "samples / pixel"), ("2500×1600", "final frame")],
        "stack": "C++17 · CPU · MIT",
        "summary": "C++17 CPU Monte Carlo renderer with depth of field, HDR and bloom.",
    },
    # Prepared, not shown: fill in from the published repository, then set
    # verified and visible to True. Every field below must come from that source.
    "aethercore": {
        "name": "AetherCore", "tier": "additional", "order": 1, "visible": False, "verified": False,
        "repo": None,                      # e.g. "https://github.com/sanjog1000/AetherCore"
        "status": "",                      # short, upper case, e.g. "OPEN SOURCE"
        "sub": "",                         # one sentence, under ~110 characters
        "metrics": [],                     # up to 3 (value, label) pairs, measured and sourced
        "tags": [],                        # up to 5 short stack tags
        "summary": "",                     # one README sentence
    },
}


def project_list(tier=None):
    """Visible projects in display order: featured first, then additional,
    each tier capped by PROJECT_LIMITS. Returns [(key, entry)]."""
    out = []
    for t in ("featured", "additional"):
        if tier and t != tier:
            continue
        rows = sorted(((k, p) for k, p in PROJECTS.items() if p["tier"] == t and p["visible"]),
                      key=lambda kp: kp[1]["order"])
        for k, p in rows:
            if not (p["verified"] and p.get("repo")):
                raise ValueError(f"project {k!r} is visible but not verified or has no repo")
        out += rows[:PROJECT_LIMITS[t]]
    return out


def project_number(key):
    """Two-digit card label, following README order."""
    keys = [k for k, _ in project_list()]
    return f"{keys.index(key) + 1:02d}"


# current README tech stack + languages verified in public repositories
STACK = [
    ("languages", ["C++", "CUDA", "C", "Python", "JavaScript", "TypeScript"]),
    ("gpu + hpc", ["shared-mem tiling", "register blocking", "Tensor Cores / WMMA", "CURAND", "SIMD", "CUDA events"]),
    ("ml + data", ["PyTorch", "NumPy", "pandas", "scikit-learn"]),
    ("systems", ["CMake", "Git", "Linux", "Google Colab", "HTML / CSS", "React"]),
]
STACK_HOT = {"C++", "CUDA", "Python", "shared-mem tiling", "register blocking", "Tensor Cores / WMMA", "PyTorch"}

# portfolio /research "Research interests" + README "Current focus"
RESEARCH = [
    # three layers of the mesh: hardware, kernels and systems, applications
    ("GPU ARCHITECTURE", "warp scheduling, SMs and the memory hierarchy"),
    ("MEMORY SYSTEMS", "locality, allocation and asynchronous transfers"),
    ("HIGH-PERF COMPUTING", "parallel algorithms and reproducible measurement"),
    ("NUMERICAL KERNELS", "GEMM tiling, register reuse and kernel optimization"),
    ("HETEROGENEOUS CPU–GPU", "routing work to the device that serves it best"),
    ("SYSTEMS + PERFORMANCE", "computer systems, profiling and bottleneck analysis"),
    ("LLM INFERENCE", "attention, KV-cache reuse and efficient AI infrastructure"),
    ("INFORMATION RETRIEVAL", "semantic, lexical and hybrid search"),
    ("VECTOR SEARCH", "ANN indexing, HNSW, IVF and quantization"),
]
FOCUS = [
    "optimizing gemm-foundry and benchmarking it against cuBLAS",
    "refining HopperKV correctness and performance on A100",
    "studying attention and KV-cache mechanisms",
]

SECTIONS = [
    # key, index, title, net label
    ("identity", "01", "Identity", "NET  ID_CORE"),
    ("work", "02", "Selected work", "NET  PROJ_BUS[4:0]"),
    ("research", "03", "Research interests", "NET  RSRCH_MESH"),
    ("stack", "04", "Technical stack", "NET  TOOLCHAIN"),
    ("telemetry", "05", "GitHub telemetry", "NET  TELEM_SNAP"),
    ("contact", "06", "Contact", "NET  IO_PADS"),
]
