"""Cost-per-million-tokens model.

Decomposes the fully-burdened cost of LLM-inference tokens delivered from
a space-based compute facility into:

- Amortized GPU hardware cost (capex)
- Amortized launch cost (driven by mission delivered-kg)
- Power amortization (folded into program NRE in v0 -- not modeled separately)
- Tolerance overhead (replica count multiplies hardware count; scrub overhead
  reduces effective throughput)
- Ops + amortized program NRE (folded into hardware amortization in v0)

Iso-quality is enforced by the tolerance policy -- different (shielding,
replica, scrub) settings achieve the same quality threshold at different
$/M-tokens.

v0 model (first-cut)
--------------------

We use the simplest defensible decomposition:

    total_cost_per_year = (gpu_count * gpu_cost / design_life
                          + gpu_count * gpu_mass * launch_cost_per_kg / design_life)
                          * replica_factor

    effective_tok_per_s = gpu_count * single_gpu_tok_per_s * (1 - scrub_overhead)

    cost_per_M_tokens = total_cost_per_year / (effective_tok_per_s * seconds_per_year) * 1e6

Throughput baseline: 500 tok/s per H100 single-stream for a 70B-parameter dense
model. This is approximately the published llama.cpp / vLLM number for FP8/INT8
inference on H100 at long-context single-stream; batch=1 single-stream rather
than a serving-cluster throughput number. A v1 model should plug in a real
serving-cluster throughput curve (tok/s/GPU vs batch size).
"""

from __future__ import annotations

from dataclasses import dataclass

# Default planning numbers (override via TokenCostModel constructor)
DEFAULT_GPU_COST_USD: float = 30_000  # per H100-class accelerator
DEFAULT_LAUNCH_COST_USD_PER_KG: float = 3_000  # Starship-delivered planning number
DEFAULT_DESIGN_LIFE_YEARS: float = 25.0
DEFAULT_GPU_MASS_KG: float = 10.0  # H100 PCIe ~1.6 kg, SXM module + carrier scales up
DEFAULT_GPU_POWER_W: float = 700.0  # H100 SXM TDP; unused in v0 (folded into NRE), reserved for v1

# Throughput baseline: 500 tok/s per H100 single-stream for a 70B dense model.
# First-cut planning number; see module docstring.
DEFAULT_TOK_PER_S_PER_GPU: float = 500.0

SECONDS_PER_YEAR: float = 365.25 * 24.0 * 3600.0


@dataclass(frozen=True)
class TokenCostModel:
    """Cost-per-million-tokens model for space-based LLM inference.

    All defaults are first-cut planning numbers; override in tests / sweeps.
    """

    gpu_count: int
    gpu_cost_usd: float = DEFAULT_GPU_COST_USD
    launch_cost_per_kg_usd: float = DEFAULT_LAUNCH_COST_USD_PER_KG
    design_life_years: float = DEFAULT_DESIGN_LIFE_YEARS
    gpu_mass_kg: float = DEFAULT_GPU_MASS_KG
    power_W: float = DEFAULT_GPU_POWER_W  # unused in v0; reserved for v1 power modeling
    replica_factor: float = 1.0
    scrub_overhead: float = 0.0
    tok_per_s_per_gpu: float = DEFAULT_TOK_PER_S_PER_GPU

    def __post_init__(self) -> None:
        if self.gpu_count <= 0:
            raise ValueError(f"gpu_count must be positive, got {self.gpu_count}")
        if self.design_life_years <= 0:
            raise ValueError(f"design_life_years must be positive, got {self.design_life_years}")
        if not 0.0 <= self.scrub_overhead < 1.0:
            raise ValueError(f"scrub_overhead must be in [0, 1), got {self.scrub_overhead}")
        if self.replica_factor < 1.0:
            raise ValueError(f"replica_factor must be >= 1.0, got {self.replica_factor}")

    def amortized_hardware_cost_per_year_usd(self) -> float:
        return self.gpu_count * self.gpu_cost_usd / self.design_life_years

    def amortized_launch_cost_per_year_usd(self) -> float:
        total_mass_kg = self.gpu_count * self.gpu_mass_kg
        return total_mass_kg * self.launch_cost_per_kg_usd / self.design_life_years

    def total_cost_per_year_usd(self) -> float:
        base = (
            self.amortized_hardware_cost_per_year_usd() + self.amortized_launch_cost_per_year_usd()
        )
        # Replica multiplies the effective hardware footprint (we pay for N copies
        # of the model's worth of GPUs); applied as a single scaling factor on
        # the base hardware + launch line.
        return base * self.replica_factor

    def effective_tokens_per_second(self) -> float:
        # Scrub overhead reduces useful tok/s; replica factor does NOT multiply
        # throughput because the replicas vote on the same token stream (we get
        # the same answer N-times-over, not N independent token streams).
        return self.gpu_count * self.tok_per_s_per_gpu * (1.0 - self.scrub_overhead)

    def cost_per_million_tokens(self) -> float:
        tok_per_year = self.effective_tokens_per_second() * SECONDS_PER_YEAR
        if tok_per_year <= 0:
            raise ValueError("effective_tokens_per_second is non-positive")
        return self.total_cost_per_year_usd() / tok_per_year * 1.0e6
