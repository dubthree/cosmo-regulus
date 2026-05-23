"""Cost-per-million-tokens model.

Decomposes the fully-burdened cost of LLM-inference tokens delivered from
a space-based compute facility into:

- Amortized GPU hardware cost (capex)
- Amortized launch cost (driven by mission delivered-kg)
- Power amortization (solar PV + battery + thermal)
- Tolerance overhead (replica count * throughput, scrub bandwidth)
- Ops + amortized program NRE

Iso-quality is enforced by the tolerance policy -- different (shielding,
replica, scrub) settings achieve the same quality threshold at different
$/M-tokens.

TODO:
- TokenCostModel class with parameter dict (loaded from data/cost_assumptions.toml)
- amortize_hardware(gpu_count, gpu_cost_usd, design_life_years)
- amortize_launch(mass_kg, dollars_per_kg)
- tokens_per_second(gpu_count, model_size_b, batch_size)
- cost_per_million_tokens(...) -> float
"""

from __future__ import annotations

# Default planning numbers (override via TokenCostModel.from_toml)
DEFAULT_GPU_COST_USD: float = 30_000  # per H100-class accelerator
DEFAULT_LAUNCH_COST_USD_PER_KG: float = 3_000  # Starship-delivered planning number
DEFAULT_DESIGN_LIFE_YEARS: float = 25.0


def cost_per_million_tokens(*args, **kwargs) -> float:
    raise NotImplementedError("TODO")
