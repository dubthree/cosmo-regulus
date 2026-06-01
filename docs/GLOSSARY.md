# Glossary

A reference for every acronym, unit, measurement, concept, and named artifact
used in cosmo-regulus. Organized alphabetically. Cross-references appear as
**bold** terms.

---

## A

**ABFT (Algorithm-Based Fault Tolerance)**
A class of techniques that detect and correct errors in matrix computations by
embedding mathematical checksums into the data before a computation, then
verifying the checksums afterward. ReaLM uses ABFT to catch corrupted
activations inside LLM inference. cosmo-regulus evaluates tolerance policies
without requiring ABFT-capable hardware, which is why it targets plain
commercial GPUs rather than ASICs.

**Amortization**
Spreading a large one-time cost (hardware purchase, launch) across a system's
useful life to arrive at an annual cost figure. This project amortizes GPU
purchase price and launch mass over a 25-year design life when computing
**$/M-tokens**.

**ASIC (Application-Specific Integrated Circuit)**
A chip designed for one particular task. Radiation-hardened ASICs are common
in traditional space systems. cosmo-regulus deliberately targets commercial
GPUs (not ASICs) because they are orders of magnitude more capable for LLM
inference per dollar.

---

## B

**B200**
NVIDIA's Blackwell-generation data-center GPU. 144 GB HBM3e. One of two GPU
SKUs in the model registry (`env/seu_rate.py`); H100 is the default for v0
experiments.

**Beam test**
A validation experiment in which a particle accelerator directs a known ion or
proton beam at a hardware target (a GPU module, a memory chip) and the
measured upset count is compared to the predicted rate from a model. Beam tests
at LBNL (Lawrence Berkeley National Laboratory) or TAMU (Texas A&M) are the
gold standard for **cross-section** measurement. cosmo-regulus uses published
beam-test data (Project Suncatcher, HBM2e/HBM3 modules) but does not perform
its own beam tests.

---

## C

**Capex (Capital Expenditure)**
The upfront hardware cost: GPU purchase price, mechanical integration, power
systems. Distinct from launch cost and operations cost. In the v0 model, GPU
capex is $30k/unit (H100-class planning number).

**Chang'E-4**
China's lunar lander and rover mission that arrived on the Moon's far side in
January 2019. The first spacecraft to land on the lunar far side. Its **LND**
instrument made the first time-resolved radiation dose measurements on the
lunar surface and is the **primary environment anchor** for every
**lambda_SEU** number in this project.

**cm^2 (square centimeter)**
The unit for **cross-section** in particle physics. A cross-section of
1e-14 cm^2/bit means a single memory bit has an effective "target area" of
10^-14 cm^2 when exposed to a particle beam.

**CME (Coronal Mass Ejection)**
A large ejection of magnetized plasma from the Sun. CMEs drive the most intense
**SEP events**. The LASCO instrument on the SOHO spacecraft catalogs CMEs; a
v1 environment model would ingest LASCO event data to trigger **SEP** burst
mode in the adaptive scheduler.

**Common-mode failure**
A fault that affects multiple supposedly independent replicas at the same time.
During a large **SEP** event, all replicas on a single compute node are
bathed in the same elevated particle flux simultaneously, so their upsets are
correlated, not independent. The v0 quality model treats replicas as fully
independent (optimistic); v1 will account for common-mode correlation.

**Connecting Ridge**
A ridge on the rim of Shackleton Crater, approximately 89.9° S latitude on the
Moon. Planned landing site for several lunar surface infrastructure missions
because it receives near-continuous solar illumination (important for power)
and is close to permanently shadowed craters that may contain water ice. It is
the default "site" parameter for all cosmo-regulus Pareto runs.

**CREME96**
Cosmic Ray Effects on Micro-Electronics, 1996 revision. A widely used NASA
model for estimating radiation environments and device upset rates in orbit.
cosmo-regulus deliberately does NOT use CREME96 as a primary anchor because it
is an extrapolation model; instead, this project anchors on **measured** data
from Chang'E-4 LND and LRO CRaTER.

**Cross-section (sigma, cm^2/bit)**
In particle physics, the effective target area a memory bit presents to an
incoming particle. A larger cross-section means a particle is more likely to
deposit enough energy in that bit to flip its value. HBM3 per-bit cross-section
is approximately 1e-14 cm^2/bit (order-of-magnitude, from Project Suncatcher).
Cross-section is a property of both the particle energy and the memory process
node.

**CRaTER**
See **LRO CRaTER**.

---

## D

**Design life**
The planned operational lifespan of a system. cosmo-regulus uses 25 years as
the lunar surface compute design life; this denominator drives the amortized
cost per year in the **$/M-tokens** model.

**Dose**
The amount of energy deposited per unit mass of material by ionizing radiation.
See **mGy(Si)/yr** for the unit used in this project.

**Dose rate**
Dose delivered per unit time (e.g., µGy/hr). The Chang'E-4 LND measured
13.2 ± 1 µGy/hr on the lunar surface. Integrating dose rate over a year
gives the annual dose of approximately 116 mGy(Si)/yr.

---

## E

**$/M-tokens (dollars per million tokens)**
The headline economic metric. One "token" is roughly 0.75 words of text
processed by an LLM. Dollars per million tokens delivered is the standard
unit of comparison for LLM inference economics (analogous to $/kWh for
electricity). This project computes $/M-tokens from first principles for
space-based inference: hardware + launch + shielding costs divided by
throughput delivered.

---

## F

**FP8 / INT8**
8-bit floating-point and 8-bit integer number formats. Running LLM inference
in FP8 or INT8 instead of FP16 or FP32 roughly doubles throughput on modern
GPUs with negligible accuracy loss for inference. The 500 tok/s/GPU baseline
in this model assumes FP8 inference of a 70B-parameter model.

**Fluence**
The total number of particles passing through a unit area over a time period
(particles/cm^2). Fluence integrates **flux** over time. Used to compute the
total dose or total upset count during a mission phase.

**Flux (particle flux, phi)**
The number of particles passing through a unit area per unit time
(particles/cm^2/s). The higher the flux, the higher the SEU rate. GCR
background flux at the lunar surface is approximately 4-5 particles/cm^2/s
above 10 MeV. A major SEP event can raise this by 4 orders of magnitude
(10,000x) for hours.

---

## G

**GCR (Galactic Cosmic Ray)**
Highly energetic charged particles originating from outside our solar system
(supernova remnants, active galaxies). GCRs are the baseline radiation
environment everywhere in deep space and on the lunar surface. They are
omnidirectional and cannot be stopped entirely -- only attenuated. The
Chang'E-4 LND measurement reflects the GCR-dominated lunar environment
during solar minimum conditions.

**GOES**
A NOAA/NASA geostationary weather satellite constellation that includes proton
flux detectors. GOES proton flux data is the standard real-time data source for
detecting **SEP events**. A v1 adaptive scheduler would ingest GOES data to
trigger burst mode.

**GPU SKU**
A specific GPU model identifier (Stock Keeping Unit). cosmo-regulus models two:
H100 (96 GB HBM3) and B200 (144 GB HBM3e). The SKU determines the number of
sensitive bits and, therefore, the **lambda_SEU** for a given environment.

---

## H

**H100**
NVIDIA's Hopper-generation data-center GPU. 96 GB HBM3, ~$30k hardware cost
(planning). The default GPU SKU for all v0 Pareto runs.

**HBM (High-Bandwidth Memory)**
A stacked DRAM architecture used in data-center GPUs for on-chip memory.
HBM3 (H100) and HBM3e (B200) are the current generations. HBM is the
dominant failure mode modeled in v0 because it holds the model weights,
key-value cache, and activations -- all of which can produce wrong outputs
if corrupted. HBM is more susceptible to SEUs than SRAM because it uses a
different cell geometry.

**HBM3 per-bit cross-section**
1e-14 cm^2/bit. The effective target area of a single HBM3 memory bit for
an incoming particle. This is the single most sensitive model constant;
a real beam test can shift it by factors. Source: order-of-magnitude
consistent with Project Suncatcher (Google, 2025) beam-test data.

**HZETRN / OLTARIS**
NASA radiation transport codes (High-Z and Energy TRaNsport, On-Line Tool for
the Assessment of Radiation in Space). These tools compute how a given
shielding material attenuates a GCR or SEP spectrum. The mass-attenuation
coefficient used in `env/shielding.py` (mu = 0.02 cm^2/g) is derived from
OLTARIS/HZETRN trend data.

---

## I

**ISO-quality (iso-quality)**
The constraint that all configurations being compared must deliver the same
output quality (fraction of tokens delivered without corruption). The Pareto
frontier is the set of configurations that achieve the target quality at
the lowest possible combination of shielding cost and per-token cost.

**ISRU (In-Situ Resource Utilization)**
Using materials found at a destination (e.g., lunar regolith) rather than
launching them from Earth. In this project, the regolith berm shielding
strategy is an ISRU approach: the Moon's own surface material is used as
radiation shielding, which is far cheaper than launching equivalent aluminum
from Earth.

---

## L

**Lambda_SEU (lambda_SEU, lambda, upsets/s)**
The per-GPU single-event upset rate: how many memory bit flips a GPU is
expected to experience per second. This is the single number the entire
environment model produces, and it is the input to both the quality model
and the adaptive scheduler. Representative values from the v0 model (H100,
lunar polar surface, Chang'E-4 LND anchor):

- Quiet GCR, no shielding: ~3.8e-2 upsets/s/GPU (~3,300 upsets/day)
- Quiet GCR, 100 cm regolith: ~1.9e-3 upsets/s/GPU (~164 upsets/day)
- Peak SEP, 100 cm regolith: ~19 upsets/s/GPU (~1.6M upsets/day) -- the Pareto worst-case design point
- Peak SEP, no shielding: ~380 upsets/s/GPU (~33M upsets/day)

**LASCO**
Large Angle and Spectrometric Coronagraph. An instrument on the ESA/NASA SOHO
spacecraft. LASCO is the primary catalog for **CME** detection and is
indirectly useful for predicting incoming **SEP events**.

**Launch cost ($/kg)**
The cost to deliver one kilogram of payload to the lunar surface. The v0 model
uses $3,000/kg as a Starship-cadence planning number. At this price, launching
1,000 H100 GPUs (10 kg each) costs $30M in launch cost alone, amortized over
25 years.

**LBNL**
Lawrence Berkeley National Laboratory. Operates the 88-Inch Cyclotron used for
heavy-ion beam tests of radiation-sensitive electronics. The gold standard for
measuring **cross-sections** in the US.

**LEO (Low Earth Orbit)**
Earth orbit at roughly 200-2000 km altitude. Inside the Earth's magnetic field,
which provides partial shielding from GCRs; however, passes through the South
Atlantic Anomaly expose electronics to significant proton flux. The LRO CRaTER
data provides an orbital reference point above LEO.

**LET (Linear Energy Transfer)**
The energy deposited per unit path length by a charged particle moving through
a material (units: MeV·cm^2/mg). A higher-LET particle deposits more energy
in a small volume and is more likely to cause an **SEU**. Heavy ions have high
LET; protons have relatively low LET. The full SEU calculation integrates over
the LET spectrum of the environment.

**LND (Lunar Lander Neutrons and Dosimetry)**
The radiation sensor suite aboard the Chang'E-4 lander, designed and built by
Kiel University and the Christian-Albrechts-Universitat. LND measures dose rate
in silicon, dose rate from neutral particles (neutrons, gamma rays), and
provides LET spectra. Zhang et al. (2020) published the first time-resolved
dose-rate measurements from the lunar surface using LND data.

**LRO CRaTER (Cosmic Ray Telescope for the Effects of Radiation)**
A NASA instrument aboard the Lunar Reconnaissance Orbiter (launched 2009).
CRaTER measures the LET spectrum at ~50 km lunar altitude, using a tissue-
equivalent plastic detector to simulate biological and electronic
dose. Mazur et al. (2011) established the orbital dose reference that
cross-checks Chang'E-4 LND to within approximately 15%.

---

## M

**Majority vote / voting quorum**
A fault-tolerance technique in which N replicas independently process the same
input and the output is accepted only if a majority (or all) replicas agree.
With three replicas, two must agree; this detects and corrects single-replica
upsets. The v0 quality model assumes a perfect majority vote (if the vote
disagrees, it correctly identifies the corrupted replica). A v1 model will
account for silent corruption (two replicas agree on a wrong answer).

**Mass attenuation**
The reduction in particle flux as a function of shielding material thickness
and density. Modeled in `env/shielding.py` as exponential attenuation:
transmitted_fraction = exp(-mu * rho * thickness), where mu is the mass
attenuation coefficient (cm^2/g) and rho is the material density (g/cm^3).

**mGy(Si)/yr (milligray per year in silicon)**
The unit for annual radiation dose absorbed by silicon electronics. 1 Gy
(gray) = 1 J/kg of absorbed energy. 1 mGy = 0.001 Gy. The "(Si)" qualifier
indicates the dose is measured in or converted to what a silicon detector
would see. The Chang'E-4 LND headline number: ~116 mGy(Si)/yr at the
unshielded lunar surface.

**µGy/hr (microgray per hour)**
Dose rate unit: 1 millionth of a gray per hour. The LND measured
13.2 µGy/hr. Converting: 13.2 µGy/hr × 24 hr/day × 365.25 days/yr
= ~116,000 µGy/yr = 116 mGy/yr.

---

## N

**NRE (Non-Recurring Engineering)**
One-time engineering costs: design, qualification, test campaigns. In v0, NRE
is folded into the hardware amortization line rather than modeled separately.

---

## P

**Pareto frontier (Pareto curve)**
The set of solutions where you cannot improve one objective without making
another worse. Here: you cannot reduce shielding cost without increasing
per-token cost (or vice versa), at a given quality threshold. Points on the
Pareto frontier are the only rational choices; all others are dominated.
Named after Italian economist Vilfredo Pareto.

**Poisson process**
A random process where events (here: SEUs) occur independently at a constant
average rate (lambda). The probability of k events in time t is
P(k) = (lambda*t)^k * e^(-lambda*t) / k!. cosmo-regulus models SEUs as a
Poisson process parameterized by **lambda_SEU**.

---

## Q

**Quality (output quality)**
In this model: the fraction of tokens delivered without uncorrected corruption.
A quality of 0.95 means at most 5% of tokens are corrupted and escape
detection. This is the user-facing service level objective that the shielding
+ replica + scrub configuration must meet.

**Quality factor (Q)**
A dimensionless multiplier that converts physical absorbed dose (in Gy or rad)
to biological dose equivalent (in Sv or rem), based on how much biological
damage a given particle type causes compared to a reference X-ray. The Chang'E-4
LND measured an average quality factor of Q = 4.3 at the lunar surface,
reflecting the heavy-ion component of GCRs. Not to be confused with output
quality in the economic model.

---

## R

**Regolith**
The loose surface layer of rock, mineral fragments, dust, and particles found on
the Moon. Lunar regolith is approximately 1.5 g/cm^3 density and provides
useful radiation shielding because of its mass. The key advantage over launched
aluminum shielding: it is already on-site (**ISRU**). Regolith berm
construction uses a rover to pile material around and over the compute facility.

**Regolith berm**
A pile or wall of regolith built around a compute facility to provide
radiation shielding. The v0 cost model assumes $10/m^3 of regolith moved
(rover-time + energy amortization). This is the largest unvalidated
assumption in the v0 model (flagged as the biggest TBR).

**Replica / replication**
Running N independent copies of the same LLM inference workload in parallel
and comparing their outputs. Each replica runs on a physically separate set of
GPUs; if one copy is corrupted, the others can outvote it. Replicas multiply
hardware and launch cost linearly but do not multiply throughput (you get one
agreed-upon answer, not N answers).

**ReaLM**
Xie et al., DAC 2025. "Reliability-Aware LLM Inference." The closest published
open-source LLM fault-tolerance framework (MIT license). Implements ABFT for
matrix multiplications inside transformer inference. cosmo-regulus cites ReaLM's
fault model but does not require ABFT hardware, making it applicable to
unmodified commercial GPUs.

**RedNet**
Wang, Qiu et al., 2024. Application-aware fault tolerance for orbital DNN
inference. The closest published bridge between measured space radiation and
neural network inference reliability. RedNet targets CNNs and DNNs rather than
LLMs; cosmo-regulus extends the concept to modern transformer-based models.

---

## S

**SAVE**
Zheng et al., USENIX ATC 2025. Software-only fault tolerance for ML inference
under GPU HBM bit flips. Closest in hardware target (commercial GPU, no custom
silicon) to cosmo-regulus. Read for the resilience-region methodology.

**Scrubbing (memory scrub)**
Periodically reading every memory location, checking for errors (via ECC or
comparison against a reference copy), and rewriting the corrected value. On
Earth, ECC DRAM does this automatically. In the cosmo-regulus model, a "scrub"
is a deliberate full-model weight refresh that resets any accumulated HBM bit
errors. Each scrub takes ~60 seconds of throughput downtime in the v0 model.

**SEL (Single-Event Latch-up)**
A potentially destructive fault where a particle strike causes a parasitic
current path to form in a CMOS device, drawing excessive current until the
device is power-cycled. Unlike an SEU (which is non-destructive), an SEL can
permanently damage hardware if not detected and cleared quickly. SEL mitigation
is a hardware design problem; cosmo-regulus assumes upstream hardware
mitigation and does not model it.

**SEP (Solar Energetic Particle)**
High-energy protons and heavier ions ejected from the Sun during solar flares
and **CME** events. SEP events can increase the particle flux at the lunar
surface by 4 orders of magnitude (10,000x) over the GCR background for periods
of hours to days. The v0 model uses a piecewise SEP burst: 10,000x flux for
6 hours starting at t = 12 h. All Pareto runs are evaluated at peak-SEP flux
(worst-case design point).

**SEU (Single-Event Upset)**
A non-destructive bit flip in a memory cell caused by a high-energy particle
depositing enough charge to change the cell's stored value from 0 to 1 or
vice versa. SEUs do not damage hardware but corrupt the data or instructions
stored at that location. An SEU in a model weight, activation, or key-value
cache entry can produce an incorrect or nonsensical inference output.

**SEU rate (lambda_SEU)**
See **lambda_SEU**.

**Suncatcher (Project Suncatcher)**
Google Research, November 2025. Empirical beam-test study measuring SEU rates
on TPU and AMD GPU memory (HBM2e/HBM3) at LBNL and TAMU. The closest
published beam-test data for modern ML accelerator memory. cosmo-regulus uses
Suncatcher as the primary sanity check on the HBM3 per-bit cross-section
assumption.

---

## T

**TAMU**
Texas A&M University. Operates the Cyclotron Institute, which is another primary
facility for single-event effects beam testing in the US.

**TBR (To Be Resolved)**
A flag on an assumption or value that has not yet been validated against
published data or measurement. The regolith deployment cost ($10/m^3) is
marked as the largest TBR in v0.

**TID (Total Ionizing Dose)**
The cumulative dose absorbed by a device over its operational life. While SEUs
are instantaneous single-event effects, TID causes gradual degradation:
threshold voltage shifts, leakage current increases, and eventually functional
failure. The v0 model uses a coarse TID multiplier on the upset cross-section;
full TID modeling requires proprietary vendor data.

**Tok/s (tokens per second)**
Inference throughput: how many language model tokens a GPU can process per
second. The v0 baseline is 500 tok/s per H100 for a 70B-parameter model in
FP8 single-stream inference.

**Transformer**
The neural network architecture underlying modern LLMs (GPT, Llama, Claude,
etc.). Consists of stacked self-attention and feed-forward layers. Inference
on a 70B-parameter transformer requires approximately 140 GB of memory for
weights alone (at 2 bytes per parameter).

---

## U

**Upsets/s**
See **lambda_SEU**.

---

## V

**Voting quorum**
See **majority vote**.

---

## Cited works

| Short name | Full citation |
|---|---|
| Zhang 2020 | Zhang et al., "First measurements of the radiation dose on the lunar surface," *Science Advances* 6:eaaz1334 (2020). PMC7518862. |
| Mazur 2011 | Mazur et al., "Proton flux on the lunar surface," *Space Weather* 9:S07002 (2011). |
| Mewaldt 2010 | Mewaldt et al., "Galactic cosmic ray composition and spectra," *ApJ* 723:L1 (2010). |
| ReaLM 2025 | Xie et al., "ReaLM: Reliability-Aware LLM Inference," DAC 2025. arXiv:2503.24053. |
| SAVE 2025 | Zheng et al., "SAVE," USENIX ATC 2025. |
| RedNet 2024 | Wang, Qiu et al., arXiv:2407.11853 (2024). |
| Suncatcher 2025 | Google Research, "Project Suncatcher," November 2025. |
