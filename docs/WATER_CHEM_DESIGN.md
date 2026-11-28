# Water Chemistry Engine Design

**Document:** `docs/WATER_CHEM_DESIGN.md`  
**Status:** Working design — active implementation  
**Revision:** 2026-09-13
**Project:** Water Chemistry Engine
**Engine distribution:** `water-chemistry-engine`
**Engine import package:** `water_chemistry_engine`
**License:** Mozilla Public License 2.0  
**Initial audience:** Brewers, meadmakers, distillers, application developers, and other validated water-treatment consumers

## 1. Purpose

The Water Chemistry Engine is a reusable, scientifically grounded system for analyzing source water and designing practical water blends and treatment plans.

It is not intended merely to reproduce traditional brewing-water calculators that require callers to manually trial salt additions until displayed ions look close to a target. The engine should accept source-water chemistry, a target/reference profile, available water sources, permitted treatments, and practical constraints, then calculate and rank useful treatment plans automatically as those capabilities are implemented.

The engine remains independent of web frameworks, databases, graphical interfaces, operating systems, and hardware. It should be usable by:

- separately maintained web/API applications;
- Mechani-Brew;
- Python scripts and notebooks;
- third-party software and automation;
- recipe and batch-planning workflows;
- future alternative-language implementations that conform to versioned contracts and test vectors.

## 2. Product goals

The project should make sophisticated water treatment reusable and explainable without hiding the underlying chemistry or source attribution.

The engine should:

1. Model source water, target/reference water, blends, treatment additions, and resulting water as distinct concepts.
2. Preserve the difference between reported, measured, inferred, estimated, and calculated data.
3. Preserve exact values, ranges, qualified bounds, `ND`/not-detected states, reporting bases, named reported statistics, original units, and source-document metadata.
4. Blend two or more waters by volume.
5. Determine practical mineral additions automatically.
6. Optimize water proportions and treatment additions jointly when appropriate.
7. Produce several meaningfully different ranked solutions instead of claiming one universal optimum.
8. Explain why each solution was selected, where it compromises, and why some targets are infeasible.
9. Preserve each source water and treatment ingredient's contribution to every modeled ion.
10. Support dated source-water profiles so an earlier successful treatment can be reproduced from changed current water.
11. Use FermUnits for dimensional quantities while retaining water-chemistry semantics in this engine.
12. Support BeerJSON 1.0 as the current brewing interchange boundary and richer FermentationJSON interchange when its water schemas are ready.
13. Provide a small structured consumer API while keeping all scientific logic out of consuming product layers.
14. Remain suitable for future conforming implementations in Swift, Kotlin, Dart, JavaScript, or other languages.
15. Preserve water identity, sampling stage/context, and result-specific timing when reports distinguish them.
16. Keep regulatory or advisory limits separate from measured or reported water chemistry.
17. Preserve source-reported disinfectants and other relevant analytes even when the current optimizer does not use them, beginning with chlorine and chloramine reporting.
18. Treat intended water use as calculation/request context rather than an intrinsic property of a source-water profile.

## 3. Non-goals

The initial project is not intended to be:

- a universal industrial water-treatment package;
- a municipal treatment-plant simulator;
- a general geochemistry platform;
- an inventory-management or purchasing system;
- an accounting system;
- a laboratory information-management system;
- a replacement for qualified laboratory analysis;
- a claim that matching an ion profile guarantees flavor or product quality;
- dependent on Mechani-Brew, a database, or any particular application framework.

The architecture may permit later use outside brewing, but Version 1 should optimize for beer, mead, distilling, and closely related fermentation uses.

## 4. Engineering principles

1. **Keep chemistry separate from consumer presentation.** No equations, conversion rules, or optimization policies belong only in application views, handlers, database models, or other product layers.
2. **Use explicit quantities.** Dimensional inputs and outputs use FermUnits/Pint quantities or are converted into them at a boundary.
3. **Preserve meaning as well as magnitude.** `mg/L as CaCO3`, bicarbonate concentration, alkalinity, hardness, conductivity, TDS, and pH are not interchangeable merely because numerical conversions can be written.
4. **Preserve source attribution and document metadata.** Water identity, publisher, analysis provider when explicitly known, report title/date, observation timing, retrieval date, source URL, page/table reference, and notes must remain attachable without conflating the water itself with the document that reported it.
5. **Preserve reported data exactly.** A value explicitly reported by a source must never be silently replaced by a calculated substitute.
6. **Keep derived data derived.** Values that can be recalculated from stored source data should normally be calculated on demand rather than persisted as though they were independent measurements.
7. **Do not disguise estimates as measurements.** Calculated, inferred, representative, bounded, censored, not-detected, and measured values remain distinguishable.
8. **Preserve censoring and detection semantics.** `ND`, `<X`, `>X`, and qualified range endpoints must not be coerced into ordinary numeric values without an explicit calculation policy.
9. **Separate chemistry from regulatory references.** MCLs, MCLGs, action levels, treatment techniques, notification limits, and similar thresholds are reference metadata, not source-water concentrations.
10. **Prefer deterministic and reproducible behavior.** Identical versioned inputs and solver settings should produce identical results within documented numerical tolerances.
11. **Explain infeasibility.** The engine must say why a requested target cannot be reached under supplied constraints.
12. **Rank tradeoffs rather than claim one universal optimum.** Users may reasonably prefer accuracy, simplicity, lower dilution, fewer products, or lower total additions.
13. **Make model versions visible.** Saved plans should identify the chemistry and optimization versions plus the exact consumer-supplied target/reference profile version that produced them.
14. **Validate against independent reference data.** Legacy calculator code can inform the project but is never authoritative by itself.
15. **Avoid premature abstraction.** Shared calculator infrastructure should be extracted only after concrete duplication demonstrates a stable shared requirement.
16. **Preserve before modeling.** A source report may contain chemically or operationally relevant analytes that the current optimizer cannot yet use. Preserve supported reported data faithfully rather than discarding it merely because no calculation consumes it today.
17. **Keep intended use contextual.** The same source water may be used for brewing liquor, dilution, spirit proofing, coffee brewing, or another purpose. Intended use belongs to the calculation or application context and must not mutate the identity or reported chemistry of the source water.

## 5. System architecture and dependency direction

```text
FermUnits
    │
    ▼
water-chemistry-engine
    │
    ├── external web/API applications
    ├── Mechani-Brew
    ├── Python/automation consumers
    ├── alternative conforming implementations
    └── test and research tooling

BeerJSON 1.0 ───────┐
                    ├── boundary adapters ── water-chemistry-engine domain models
FermentationJSON ───┘
```

Responsibilities are intentionally separated:

- **FermUnits** supplies quantity representation, dimensional validation, unit conversion, equivalent chemistry conversions, explicit unit definitions, the semantic `PHValue` used by reported and target pH, and the exact definitional transform between pH and dimensionless hydrogen-ion activity.
- **Water Chemistry Engine** supplies reusable water-chemistry semantics, reported-value semantics, blending, stoichiometry, aqueous/treatment calculations, comparison, optimization, warnings, and structured results.
- **BeerJSON/FermentationJSON adapters** translate external interchange documents to and from engine boundary/domain models.
- **Consumer applications or separate domain libraries** supply domain-specific interpretation/prediction, persistence, users, forms, visual presentation, document ingestion/review workflows, and product-specific interaction.

The shared water representation and deterministic water-chemistry capabilities must not acquire brewing-, coffee-, bread-, or other domain-specific predictive/sensory assumptions merely because products may later use the same engine. Domain models should depend on the shared water core rather than forcing the core to depend on a particular product domain.

When real application use exposes missing **reusable water chemistry**, treatment mechanics, measurement semantics, validation, optimization, or calculation semantics, that capability belongs in the engine. Recipe interpretation, malt/grain models, beer-style guidance, coffee extraction models, dough behavior, presentation, persistence, authentication, workflow, and interaction state remain consumer/domain responsibilities.

The engine never imports a consumer application, database ORM, or product-specific presentation framework.

## 6. Tooling decisions

### 6.1 Python and package management

- Python 3.11 is the minimum supported runtime; CI tests Python 3.11 through 3.14.
- `uv` for Python installation, dependency resolution, environments, and locking.
- `uv_build` for the pure-Python engine distribution.
- A standard single-project `src/` package layout.
- Tooling should remain as consistent as practical with FermUnits, Mechani-Brew, and the other Calculators projects.

### 6.2 Current and planned core libraries

- **FermUnits 0.1.3 through 1.x:** required by
  `water-chemistry-engine`; resolved from PyPI with the supported
  `>=0.1.3,<2.0.0` dependency range. FermUnits 0.1.3 remains the minimum
  because it established the public quantity typing, semantic `PHValue`, and
  Python 3.11 boundary consumed by the engine. The locked development and
  release environment uses FermUnits 1.0.0 and its stable 1.x compatibility
  contract.
- **Pint:** transitive quantity implementation through FermUnits.
- **NumPy:** transitive numerical-array implementation through SciPy.
- **SciPy 1.17:** direct, bounded dependency for the implemented HiGHS-backed
  mixed-integer treatment optimizer.
- **Pydantic:** planned for validation/serialization at engine API and interchange boundaries where justified.
- **Frozen dataclasses / simple immutable domain objects:** preferred for internal scientific models where serialization behavior is unnecessary.

NumPy, SciPy, and other substantial dependencies should not be added merely because they are expected eventually; add them when an implemented feature needs them.

### 6.3 Consumer applications and boundaries

Consumer products are maintained outside this repository. They may use web frameworks, native frameworks, command-line interfaces, APIs, or other presentation stacks without changing the engine architecture.

The engine should expose framework-neutral structured inputs, outputs, errors, notices, and eventually versioned request/result contracts. Application persistence and presentation-technology decisions are deliberately outside the engine design.

The first known consumer is a separate web-application project, but its stack is not an engine dependency and is documented outside this repository.

### 6.4 Quality tooling

- `pytest` for unit, integration, regression, and reference tests.
- `Hypothesis` for property-based testing.
- Ruff for linting and formatting.
- mypy for static type checking.
- GitHub Actions for CI.
- Coverage reporting as a diagnostic, not as a substitute for meaningful tests.

## 7. Repository and packaging strategy

The repository is public and engine-only. End-user web, native, and other product implementations are separate projects.

```text
water-chemistry-engine/
├── .github/
│   └── workflows/
│       └── ci.yml
├── src/
│   └── water_chemistry_engine/
├── tests/
├── docs/
│   ├── WATER_CHEM_DESIGN.md
│   ├── WATER_CHEM_REFERENCES.md
│   ├── PROJECT_STRUCTURE.md
│   ├── ROADMAP.md
│   ├── decisions/
│   └── research/
├── reference-data/        # scientific validation inputs, not app profiles
│   └── water/
├── schemas/
│   └── water/
├── test-vectors/
│   └── water/
├── scripts/
├── CHANGELOG.md
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
├── LICENSE
└── README.md
```

`water-chemistry-engine` is the only installable distribution in this
repository. The repository root is the Python project root, and the importable
package lives under `src/water_chemistry_engine/`. The former monorepo-style
`packages/` wrapper is unnecessary now that consumer applications are separate
projects.

No shared calculator-core package should be introduced until at least two concrete projects demonstrate a stable requirement that is genuinely shared and does not belong in this engine.

## 8. Current engine package structure

The 0.2 engine remains a flat package while the domain boundaries are still
small enough to be understandable without premature subpackages. Major module
groups are:

- reported/source semantics: `concentrations`, `reported_values`,
  `reported_properties`, `reported_statistics`, `reported_disinfectants`,
  `reporting_context`, `source_document`, `water_identity`, and `profiles`;
- calculation-ready state and resolution: `chemical_state` and
  `source_resolution`;
- deterministic water construction: `blending`, `treatment_ingredients`,
  `treatment_stoichiometry`, and `treatment_application`;
- result interpretation/presentation data: `target_profiles`,
  `target_comparison`, `contribution_matrix`, `preparation_instructions`,
  `forward_notices`, and `forward_calculator`;
- internal cross-stage validation: `_workflow_validation`;
- reusable supporting semantics: `ions`, `alkalinity_conversions`, and
  `quantity_types`.

Data-driven real-report fixtures live under `test-vectors/water/reports/` rather
than inside the engine package.

The package may be reorganized into subpackages when real code size and import
boundaries justify it. The design document intentionally avoids maintaining an
exhaustive file-by-file tree that can drift from the repository.

## 9. Core domain model

### 9.1 Canonical ion identifiers

Initial canonical ions are represented by stable string-backed identifiers:

- calcium;
- magnesium;
- sodium;
- potassium;
- chloride;
- sulfate;
- bicarbonate;
- carbonate.

Additional analytes should be added deliberately and should not require redesigning the entire profile model.

### 9.2 Exact ion concentration

An exact reported ion concentration contains:

- an ion identifier;
- a FermUnits/Pint quantity convertible to mass per volume.

Canonical comparison calculations may normalize to mg/L, but the supplied quantity and its unit semantics must remain available at the appropriate boundary.

### 9.3 Ranged ion concentration

The current implementation supports linear ranges whose endpoints can themselves preserve source qualifiers. Each endpoint is one of:

- exact numeric value;
- upper bound such as `<X`;
- lower bound such as `>X`;
- `ND` / not detected, with an optional explicitly supplied detection limit.

A range may also carry an independently reported ordinary average.

For an ordinary **linear concentration** whose two endpoints are exact numeric values, calculation behavior is explicit:

```text
reported_average exists                    → use reported_average
policy allows exact-range midpoint         → derive midpoint(minimum, maximum)
otherwise                                  → remain unresolved
```

There is no default midpoint substitution. A caller must supply a
`SourceResolutionPolicy` with `allow_exact_range_midpoints=True` before an
exact-ended range without a reported average becomes calculation-ready. The
midpoint is derived data; it is not stored as `reported_average` and must never
be presented as though the source reported it.

A `reported_average` field may be populated only when the source explicitly identifies the value as an ordinary average. When a reported average accompanies a reported range, the reported average takes precedence over the mathematical midpoint. For example, a source may report calcium as average `51 mg/L`, range `50–53 mg/L`; calculations use the reported `51 mg/L`, not the midpoint `51.5 mg/L`.

A qualified range without an independently reported average has no automatic representative calculation value under the current policy.

### 9.4 Bounds, `ND`, and qualified range endpoints

The engine now represents these source-reported concentration forms directly:

- exact numeric value;
- exact or qualified range;
- upper bound such as `<0.3`;
- lower bound such as `>X`;
- `ND` / not detected;
- ranges such as `ND–11.1` or `<3–14`.

`ND` is a first-class source-reported state:

```text
ND ≠ 0
ND ≠ automatically <X
```

If a report says `ND` but does not publish the applicable detection/reporting limit for that result, the engine must not invent one. If the source explicitly reports a numerical detection limit, it can be retained on the not-detected result/endpoint.

The endpoints of a reported ion range are consistent if they admit at least one pair of nonnegative concentrations with the minimum less than or equal to the maximum. For example, a minimum of `<20` mg/L and an exact maximum of 14 mg/L admit the pair (8, 14). A minimum of `>20` mg/L and the same maximum admit no pair.

For this check, an exact endpoint includes its value. A `>L` endpoint excludes L and a `<U` endpoint excludes U. An `ND` endpoint with an explicitly supplied detection limit admits concentrations below that limit for the purpose of checking feasibility. Bare `ND` supplies no numerical upper bound. A strict upper limit must be positive so the endpoint admits at least one nonnegative value. Preserve the reported endpoint and its qualifier in all accepted ranges.

An ordinary mean of the same observations must satisfy every known constraint that follows from their minimum and maximum. An exact maximum bounds the mean even when the minimum is `ND`. A minimum reported as `>L` requires a mean above L, and a maximum reported as `<U` requires a mean below U. A limit on the minimum such as `<L` does not impose an upper bound on the mean.

Bounds, `ND`, and qualified endpoints do not automatically receive a representative calculation value. Any policy that substitutes a numeric value must be explicit, domain-specific, reproducible, and surfaced in assumptions/warnings.

Reported statistic and result-context metadata may accompany exact, bounded, not-detected, and ranged concentration results without changing their source-reported result form.

### 9.5 Reported water properties

Some water-report properties are important but are not ordinary ion concentrations. Initial structured properties are:

- alkalinity;
- total hardness;
- total dissolved solids (TDS);
- electrical conductivity.

These support exact values and, for linear quantities, reported ranges and independently reported ordinary averages.

Alkalinity and total hardness currently use an explicit reporting basis, initially:

- `as CaCO3`.

`as CaCO3` is a chemical reporting basis, not merely a unit label. The engine must preserve it semantically. The model should be extensible to other explicitly reported bases such as bicarbonate alkalinity reported as HCO3 without hiding the basis in an opaque unit string.

Conductivity may carry a reference temperature when the source provides one. A reference temperature must remain optional; the engine must not infer 25 °C or another temperature merely because that is common practice.

#### 9.5.1 Reported disinfectants and non-optimization analytes

Water reports may contain constituents that are important to product quality, treatment decisions, or later domain modules even though they are not part of the current canonical brewing-ion optimization panel. The source-report model and import path must be able to preserve such values without pretending that the optimizer already models their effects.

The first required disinfectant/reporting concepts are:

- unqualified chlorine when the source itself reports only `chlorine` and does not identify a more specific residual/fraction;
- free chlorine, when explicitly reported;
- total chlorine, when explicitly reported;
- combined chlorine, when explicitly reported;
- chloramine or a named chloramine species, using the source's terminology when explicitly reported;
- chlorine dioxide, when explicitly reported.

The original reporting basis or analytical label should be retained when supplied, for example `mg/L as Cl2`. **Chloride (`Cl-`) is chemically and semantically distinct from chlorine, total chlorine, and chloramine and must never be used as a substitute for them.**

The engine/importer must not automatically calculate chloramine or combined chlorine by subtracting free chlorine from total chlorine unless a documented analytical rule for that specific representation supports the derivation. Any such result would be derived data, not a reported measurement.

The initial engine representation is intentionally focused: `ReportedDisinfectant` carries a stable disinfectant concept, source label, optional reporting basis, source-result context/statistic, and exact/range/reported-average concentration semantics. Named chloramine species preserve the source species name without requiring a universal analyte framework. More general analyte abstractions or additional qualified disinfectant result forms should be introduced only when real reports require them.

The same preserve-before-modeling principle may later apply to iron, manganese, nitrate, nitrite, silica, dissolved oxygen, hydrogen sulfide, trihalomethanes, and other report analytes. Adding a reported analyte must not automatically make it an optimization variable or imply that the engine has a validated treatment model for it.

### 9.6 Alkalinity and bicarbonate are not interchangeable

A reported total alkalinity value must remain total alkalinity. The engine must not silently derive or overwrite bicarbonate from total alkalinity.

For example:

```text
Reported: total alkalinity = 108 mg/L as CaCO3
```

must remain that reported measurement.

The engine does, however, support a narrower and chemically different normalization: when a source explicitly identifies a result as **bicarbonate alkalinity** but expresses that bicarbonate result on a CaCO3 mass basis, the equivalent-mass basis can be converted to an HCO3 mass concentration. This is a reporting-basis normalization of an explicitly identified bicarbonate result, not an inference that total alkalinity equals bicarbonate.

Likewise, if a source directly reports a result as `mg/L HCO3`, that value can be represented as the existing bicarbonate ion concentration while preserving its source statistic/context. Niagara's report fixture exercises this case separately from its reported total alkalinity.

Any future model that derives carbonate species from total alkalinity, pH, dissolved inorganic carbon, or other equilibrium inputs must label those species **derived**, retain the assumptions/model version, and coexist with—not replace—the reported alkalinity.

The 0.4.1 repair makes calculation support operation-specific. Membership in
`Ion` establishes chemical identity and source-report preservation; it does not
by itself grant ordinary target-comparison, treatment-material optimization, or
equilibrium-speciation support. The current linear blend and manual-treatment
paths may retain bicarbonate and carbonate only as **formal inventory**. Their
result metadata and notices must not describe them as equilibrium species
concentrations.

Carbonate-system targets may retain a numerical formal-inventory comparison for
reference reproducibility, but they make the overall profile comparison
indeterminate. Total-alkalinity targets are preserved as alkalinity with their
reporting basis and compare as `NOT_CALCULATED`; the engine does not manufacture
a bicarbonate target from them. The pH near 8.3 associated with a titration
equivalence region must never be encoded as a universal species switch.

#### 0.5 conservative-equivalent total-alkalinity balance

Release 0.5 promotes total alkalinity from a preserved-only source/target
property into the calculated forward workflow through the named
`conservative_equivalent_alkalinity_v1` model. The model calculates an
equivalent balance across source resolution, additive-volume blending, and
specifically reviewed treatment additions. It does not calculate carbonate
speciation, pH, precipitation, mineral dissolution, biological reactions, or
unmodeled acid/base reactions.

Reported, calculated, and target alkalinity must remain conceptually distinct.
This requirement does not prescribe public class names and does not require a
breaking replacement of the existing public `Alkalinity` type. A calculated
result is an exact modeled state rather than a reported measurement; it must
carry its value and reporting basis, model identifier/version, resolution
status, contribution records, and applicable stable limitation codes. A target
criterion must express target meaning rather than reinterpreting a
source-reported average as a preferred value.

The report-native representation preserves, when supplied, the original
analyte wording and unit, reported-result identity as total alkalinity or acid-
neutralizing capacity (ANC), named reported statistic, analytical method,
titration endpoint or method code, filtered/unfiltered sample state,
result/sampling context, and source-document provenance. Calculated and target
representations must not acquire invented analytical metadata merely to share
an API shape with reported data.

These optional source-only fields use the cohesive public
`AlkalinityAnalyticalContext` rather than extending `ReportedResultContext`,
which remains the timing and sampling-context model. Result identity uses
`AlkalinityResultIdentity`, filtered/unfiltered state uses
`SampleFiltrationState`, original analyte/unit wording and method identifiers
preserve source text, and an explicitly reported titration endpoint uses
`PHValue`. Reported alkalinity also supports the existing `ReportedStatistic`
concept. `TargetWaterProfile` rejects this source-only analytical metadata.

For backward compatibility, an `Alkalinity` value with no explicit analytical
identity retains the existing total-alkalinity calculation behavior while the
identity metadata remains unknown. When a source explicitly identifies its
result as ANC, the record is preserved but
`conservative_equivalent_alkalinity_v1` leaves source alkalinity unresolved with
`ACID_NEUTRALIZING_CAPACITY_UNSUPPORTED`; the model does not silently equate ANC
with total alkalinity.

The canonical internal calculation axis is equivalents per volume. Values may
be presented as `mg/L as CaCO3`, where `as CaCO3` is a reporting-equivalent
basis rather than a claim that dissolved calcium carbonate is present. The
initial treatment calculation is:

```text
delta_alkalinity_mg_per_liter_as_caco3 =
    (ingredient_mass_g / ingredient_molar_mass_g_per_mol / water_volume_l)
    * alkalinity_equivalents_per_mole
    * 50_043.45_mg_per_equivalent
```

The project must use one documented CaCO3 equivalent-mass constant
consistently. Under the reviewed sodium-bicarbonate rule,
`alkalinity_equivalents_per_mole = 1`; therefore 1.000 g NaHCO3 per liter
contributes approximately 595.7 mg/L total alkalinity as CaCO3 under the
complete-dissolution, no-reaction assumptions.

An equivalent-per-mole rule belongs to the named conservative-equivalent model
and a specifically reviewed material. It is not a universally valid intrinsic
property required of every chemical identity. This separation preserves formal
ion stoichiometry, modeled alkalinity contribution, and equilibrium speciation
as different concepts and permits later signed rules for reviewed acids,
hydroxides, or other materials without silently generalizing beyond evidence.

Source alkalinity follows the existing source-resolution policy: an exact
reported value or independently reported average is usable; an exact-ended
range requires explicit midpoint permission; and a missing, bounded, or
otherwise unresolved value remains unknown. Blending is volume-weighted only
when every positive-volume source is resolved. Known partial contributions
remain auditable when a total is unknown. A known treatment contribution never
turns an unknown starting alkalinity into a known final value, and the engine
never infers alkalinity from bicarbonate, carbonate, pH, hardness, or charge
balance.

Treatment contributions and calculated alkalinity are signed and must never be
silently clamped to zero. The result is labeled **modeled final total
alkalinity**, not reported or measured final alkalinity. Formal NaHCO3
bicarbonate inventory remains independently labeled as formal carbonate
inventory and must not be presented as equilibrium final bicarbonate.

Target comparison must support exact values, ranges, lower bounds, and upper
bounds with signed deviation and an explicit comparison status. The optimizer
may select sodium bicarbonate only when initial/blended alkalinity is resolved,
a supported total-alkalinity criterion is present, sodium is accounted for
normally, and the request requires neither pH nor equilibrium speciation. Every
returned rounded plan must be replayed through the ordinary forward workflow to
prove that its modeled final alkalinity matches the reported plan result.

The implemented forward slice covers source resolution, additive-volume
blending, the reviewed sodium-bicarbonate contribution, modeled final total
alkalinity, exact/range/lower-bound/upper-bound target comparison, and
contribution-matrix reporting. One-sided reported source values remain
unresolved and are never treated as exact starting alkalinity. Optimizer
admission covers fixed blends, proportional dilution, and bounded source-volume
selection. Sodium bicarbonate is selectable only with resolved starting
alkalinity and an alkalinity criterion, and every chosen practical dose is
replayed through the ordinary forward workflow before acceptance.

Forward-result notices include stable codes for a policy-authorized source-
alkalinity range midpoint and for a reported alkalinity/ANC value that remains
unresolved. They do not warn merely because alkalinity was omitted, and an
unresolved zero-volume source does not create notice noise.

`AlkalinityBalanceResult.limitations` includes
`LABORATORY_TITRATION_NOT_SIMULATED`. Analytical context can preserve a source's
method and endpoint, but the conservative equivalent balance does not claim to
reproduce the exact result of that laboratory procedure.

### 9.7 pH is a logarithmic scientific invariant

pH requires behavior different from linear water properties.

The fundamental relationship is:

```text
pH = -log10(a_H+)
```

where `a_H+` is hydrogen-ion activity. A concentration-based `[H+]` treatment is an approximation and must be documented as such when used.

FermUnits 0.1.3 and later own the finite semantic `PHValue` and exact bidirectional
activity transform represented by this definition. It does not define `pH` as
a Pint unit: `Q_(7.0, "pH")` must not be used for chemical pH because Pint can
interpret that symbol as picohenry. The engine's reported and target pH
contracts use `PHValue`, while the engine retains reporting metadata,
range/statistic policy, and every model-dependent pH operation.

The definition-level transform does not make activity interchangeable with
hydrogen-ion concentration. Converting between activity and concentration
requires an explicit activity coefficient and therefore a selected activity
model and sufficient chemical state. Those choices, along with acid/base and
carbonate equilibria, ionic-strength behavior, temperature-dependent chemistry,
blending/treatment effects, prediction, and application-specific targets,
remain responsibilities of this engine. Any ideal-solution approximation such
as an activity coefficient of 1 must be explicit and versioned here rather than
hidden in FermUnits.

The implemented `ReportedPH` model preserves semantic `PHValue` objects for:

```text
value              # exact reported pH
minimum            # reported lower endpoint
maximum            # reported upper endpoint
reported_average   # ONLY when the source explicitly reports an average
```

The following rules are mandatory and enforced by tests:

1. **Never compute an arithmetic midpoint or arithmetic mean directly in pH space.**
2. If an exact pH is reported, it may be used as that exact reported value.
3. If a source explicitly supplies a reported average pH, preserve and use that reported average when a representative value is required.
4. If only a minimum and maximum pH are reported, preserve the range but do **not** invent an average or generic calculation value.
5. A minimum/maximum range alone is insufficient to reconstruct the mean of the underlying observations.
6. Averaging only the two range endpoints in hydrogen-ion space would produce an endpoint-derived representative, not the true average of the observations that generated the range; it must not be labeled an average.
7. If individual pH observations are available and an aggregate is intentionally calculated, convert each observation to linear hydrogen-ion activity (or an explicitly documented concentration approximation), perform the specified weighted or unweighted averaging in that linear space, and convert back to pH:

```text
a_i = 10^(-pH_i)
mean_a = sum(w_i * a_i) / sum(w_i)
derived_pH = -log10(mean_a)
```

8. Any such aggregate is **derived pH**, never `reported_average`.
9. Measurement temperature and activity-model assumptions should be retained when known and when material to the calculation.

FermUnits 0.1.3 and later validate the mathematical domain of the semantic pH
representation (finite pH) and activity transform (finite activity greater than
zero), without imposing a supposedly universal 0-through-14 pH range.
`ReportedPH` and `TargetWaterProfile` likewise accept any finite `PHValue`.
Any future narrower validation must be an explicit, evidence-backed domain or
application policy rather than being mistaken for a FermUnits or thermodynamic
invariant.

#### 9.7.1 Reusable calculated-pH capability

`ReportedPH` describes only what a source actually reported. Calculated pH is a separate **derived engine result**.

The engine should expose one reusable aqueous pH capability, conceptually:

```python
result = calculate_ph(chemical_state)
```

The pH algorithm must not be duplicated for source water, blended water, and treated water. The calculation receives a normalized aqueous chemical state and should not care how that state was produced. A chemically equivalent state should therefore yield the same result whether it came from one source profile, several blended sources, or a blend plus treatment additions.

A chemical state may represent useful checkpoints such as:

```text
source-water state
        │
        ├── blend one or more sources ──► blended-water state
        │                                      │
        │                                      └── apply additions ──► final treated-water state
        │
        └──────────────── each state may be passed to calculate_ph(...)
```

Calculated pH must obey these rules:

1. It never overwrites or populates `ReportedPH`.
2. It is returned as derived result data associated with the chemical state being evaluated.
3. It identifies the chemistry model/version, assumptions, relevant temperature/reference conditions, source fields used, and warnings/approximation status where applicable.
4. If the supplied state is scientifically insufficient for the selected model, return an explicit insufficient-data result rather than guessing.
5. Changing composition, temperature, or other model-relevant inputs invalidates the previously calculated pH for that state.
6. The calculation must not imply precision unsupported by the model or inputs.
7. The reusable pH capability belongs in `water-chemistry-engine`; consumer applications only construct/select the state and request the calculation.

Working-water pH is distinct from **recipe-aware mash-pH prediction**. Mash pH additionally depends on grain buffering and mash-specific chemistry and is a consumer/domain feature, not an Engine feature. A brewing consumer may ultimately build that model by composing lower-level Engine acid/base, carbonate, equilibrium, or generic buffer-system primitives with malt/grain-specific data.

### 9.8 Reported statistic semantics

Real reports use several statistically distinct summary concepts. At minimum the source/report model must be capable of distinguishing:

- single observation;
- ordinary reported average;
- running annual average (RAA);
- locational running annual average (LRAA);
- percentile result such as a 90th percentile;
- highest result;
- lowest result;
- other explicitly named statistics.

`reported_average` remains narrowly defined: it means an ordinary average explicitly reported by the source. It must not become a generic bucket for RAA, LRAA, percentile, highest/lowest, or other named statistics.

For an ion range, `reported_statistic_value` pairs a separately reported numerical statistic with its `reported_statistic` metadata. A range of 10–20 mg/L with a running annual average of 14 mg/L retains all three numbers. With midpoint selection disabled, this range has no representative concentration unless a separate ordinary average was reported.

The implemented `ReportedStatistic` / `ReportedStatisticKind` model preserves these meanings without forcing every statistic into a separate top-level property. A percentile retains its percentile value, while `OTHER` requires an explicit label.

### 9.9 Observation timing and data coverage

Timing exists at more than one level.

A `SourceWaterProfile` currently supports either:

- a single `observed_on` date; or
- an inclusive `ObservationPeriod(start, end)`.

Those two profile-level forms are mutually exclusive.

Real annual reports also demonstrate that individual constituents may have their own dates or periods that differ from the overall report/profile period. The implemented `ReportedResultContext` therefore supports:

```text
profile/report observation period
+
optional result-specific observation date or period
```

When result-level timing is present, it is the more specific timing for that result.

The implemented `ResultCoverage` model represents **coverage semantics** such as:

- single observation;
- observation-period summary;
- typical/representative analysis;
- historical/reference profile.

A source profile must not be forced to invent a precise sample date when a commercial report supplies only a "Typical Analysis" or a utility supplies only an annual summary.

### 9.10 Water identity and sampling context

Real bottled and municipal reports show that these concepts are distinct and should not be collapsed into one `provider` string:

- provider/company;
- brand;
- product or water type;
- physical source/source system;
- treatment plant or facility where relevant.

Similarly, the chemistry may describe different stages/locations:

- raw source water;
- treated/finished water;
- treatment-plant output;
- distribution system;
- customer tap;
- bottled finished product.

The implemented `WaterIdentity`, `PhysicalWaterSource`, and `WaterStage` models preserve these distinctions. Chemistry from different stages is not interchangeable, and a stage must not be inferred when the source does not say.

### 9.11 Regulatory and advisory references are not source chemistry

Water-quality tables often place measured results beside regulatory/reference values such as:

- MCL;
- MCLG;
- MRDL;
- MRDLG;
- action level;
- treatment technique;
- FDA Standard of Quality;
- notification/advisory limits.

These values are useful metadata for interpreting a report but they are **not measurements of the source-water profile**. Importers must never map them into ion/property concentrations merely because they appear in the same table row.

If retained, regulatory/reference thresholds must live in a separate structure from reported chemistry.

### 9.12 SourceDocumentMetadata

`SourceDocumentMetadata` identifies the document that reported the water-quality data. It is intentionally separate from `WaterIdentity`, which identifies the supplied/produced water itself.

The current immutable metadata object supports:

- `publisher`;
- optional `analysis_provider` when the report explicitly identifies one;
- title;
- publication date;
- source URL;
- retrieval date;
- page/section reference;
- notes.

`publisher` means the organization issuing the document. `analysis_provider` means the laboratory or other analysis provider only when that role is explicit. Neither field should be guessed from the other. Physical source identity, brand/product identity, sampling location, water stage, and observation timing belong in their own domain concepts rather than being hidden inside source-document metadata.

### 9.13 SourceWaterProfile

A source-water profile represents measured or reported chemistry for water that is actually available for blending or treatment.

The current `SourceWaterProfile` supports:

- a human-readable name;
- one reported concentration entry per modeled ion;
- optional `ReportedPH`;
- mutually exclusive profile-level `observed_on` or `observation_period`;
- optional `WaterIdentity`;
- optional `SourceDocumentMetadata`;
- optional alkalinity;
- optional total hardness;
- optional TDS;
- optional conductivity;
- zero or more separately identified reported disinfectant results;
- no duplicate ion entries.

Individual reported results may additionally carry `ReportedStatistic` and `ReportedResultContext`, allowing result-specific timing, coverage, water stage, and sample location without forcing those details into the whole profile.

The source-report representation must also be extensible to reported disinfectants and other supported analytes outside the canonical optimization-ion panel. Preserving such a reported value does not make it an optimizer variable or imply a validated treatment model for it.

Only the profile's explicit modeled-ion `concentrations` are resolved into the
derived ion state. Total alkalinity is resolved separately by the 0.5 named
conservative-equivalent model and is never silently converted to bicarbonate or
carbonate. Total hardness, TDS, conductivity, pH, and disinfectants remain
preserved reported properties unless a caller deliberately invokes a separately
documented conversion or future validated model.

A source-water profile describes the water and its provenance. It must not encode the downstream purpose for which a particular calculation happens to use that water.

Source-water profile types may include:

- municipal;
- well;
- spring;
- bottled;
- purified;
- reverse-osmosis;
- distilled;
- laboratory-prepared;
- process water;
- user-measured water.

A report year is not automatically an observation date. If a source gives only an annual reporting period, aggregate year, or typical analysis, preserve that semantics rather than inventing a date such as January 1.

### 9.14 TargetWaterProfile and matchable reference profiles

A matchable target/reference profile represents desired or reference chemistry, not an incoming water supply. The calculation machinery may try to reproduce either one, but the metadata must preserve the scientific distinction between **a desired target** and **a reference profile being reproduced**.

Current target profiles support:

- name;
- exact or ranged ion concentrations;
- optional pH target;
- optional total-alkalinity target with an explicit reporting basis;
- style associations;
- notes;
- optional explicit `TargetProfileProvenance`, including evidentiary
  classification, document attribution, and paired stable key/version;
- duplicate-ion protection.

Consumer-supplied collections may use `TargetProfileCatalog`, an optional
in-memory validator with an explicit catalog key/version. It admits only
evidence-based, document-attributed profiles with a complete, unique profile
key/version and at least one represented criterion. Exact lookup prevents the
engine from silently selecting a latest version. Conflicting sourced profiles
must retain distinct identities or versions rather than overwrite or merge one
another. The catalog is neither persistent storage nor an Engine-owned profile
registry. Water Chemistry Designer and other consumers own database storage,
curation, source/licensing records, distribution, selection, and updates.

Near-term generic target/reference semantics may additionally add:

- stable profile identifier/version;
- source/reference attribution;
- evidentiary/profile classification;
- preferred value within an acceptable range;
- hard minimum and maximum;
- optimization weight;
- additional supported generic water properties such as hardness, TDS, or disinfectant criteria when concrete standards require them.

Matchable profile classifications may include:

- custom/user target;
- previous successful treated-water result;
- published standard;
- published recommendation;
- style recommendation;
- published brewery/practitioner reference;
- treated point-of-use reference;
- experimental reference water;
- historical city or regional reference;
- experimentally or analytically optimized target.

These labels describe evidence, not merely intended use. A documented New York City analysis may be a regional reference that a user chooses to reproduce for dough; it is not thereby an "optimal pizza water" target. Likewise, water used in a published bread experiment is an experimental reference unless the experiment actually establishes an optimum.

The implemented provenance boundary deliberately leaves legacy and ordinary
unclassified targets with `provenance=None`; it does not infer that they are
user targets. Classifications that claim published, practitioner, regional,
historical, experimental, or analytical support require a
`SourceDocumentMetadata` attribution. User targets and previously achieved
treated-water targets may be represented without inventing a publication.

Historical brewing-city tables such as Pilsen, Burton-on-Trent, Dublin, Munich, London, Dortmund, Edinburgh, Vienna, Antwerp, and Cologne are **target/reference profiles**, not claims about present-day municipal source water. Each published version must retain its own source/reference attribution; conflicting published profiles should not be silently merged into one supposedly canonical city profile.

Well-sourced coffee, tea, bread, sourdough, or pizza target/reference **data** may therefore be supplied by consumers without adding domain-specific scientific models to the Engine. Domain-specific prediction, profile persistence/curation, and sensory/process guidance belong in consumers or separate domain libraries that may compose generic Engine calculations.

### 9.15 WaterBlend

A blend records actual source-water volumes or fractions. Actual volumes should be retained whenever known; fractions can be derived.

The implemented fixed-blend boundary operates on exact derived `AqueousChemicalState` inputs rather than directly on reported source results. Callers may provide fixed source volumes, or fixed fractions together with the total physical blend volume needed by later treatment calculations. The result retains normalized source volumes and fractions plus per-source ion contributions. A zero-volume/zero-fraction source has no chemical effect.

For a conservative linear constituent, the basic blend relation is:

```text
C_blend = sum(V_i * C_i) / sum(V_i)
```

This formula does not apply blindly to pH or to censored/not-detected values that lack an explicit numeric calculation policy. Source-report resolution therefore occurs before blending. For each supported ion, a fixed blend concentration is produced only when every positive-volume source has a known derived concentration for that ion. If any contributing source is unknown, the final blend concentration remains unknown; known partial source contributions are retained for audit but are not presented as the total. An explicitly known zero remains a known value rather than being confused with missing data.

The current fixed-blend implementation also applies this linear relation to bicarbonate and carbonate as a **first-order approximation**. Mixing waters can shift carbonate speciation through pH-dependent equilibrium, CO2 exchange, and precipitation, so those species are not assumed to be rigorously conservative. Before reusable calculated-pH work or optimization begins relying materially on carbonate species, the engine must either surface this approximation as a structured assumption/warning or replace it with an equilibrium-aware treatment appropriate to that capability.

Dilution with RO, distilled, deionized, or otherwise low-mineral water is an
ordinary multi-source blend when that water is represented by an explicit
source profile. The engine does not need a separate "ion-free dilution rate"
chemistry primitive. A consumer may offer such a convenience control, but it
must resolve to the same ordinary blend semantics rather than a second dilution
calculation path.

### 9.16 Future treatment chemical identity and material model

The treatment model must separate the ideal chemical identity used by
stoichiometry from the real material a user measures and adds. The current
`TreatmentIngredient` objects are deliberately ideal chemical identities even
though the class name predates this distinction; future public authoring may
retain or rename that type, but commercial-material semantics must remain
separate.

A chemical identity requires information such as:

- stable identifier;
- display name;
- authoritative chemical formula/composition;
- hydration state;
- molar mass and stoichiometric ion yields;
- evidence/source for the chemical definition.

Hydration state is part of chemical identity. For example, calcium chloride
anhydrous (`CaCl2`) and calcium chloride dihydrate (`CaCl2·2H2O`) contain
different active-ion fractions per gram and must not be represented as unit
conversions or interchangeable product forms.

A treatment material describes the physical/commercial preparation that is
actually dosed. It may require:

- stable material identifier and display description;
- underlying chemical identity;
- physical or product form;
- purity or assay, including a preserved range when that is how the material is
  specified;
- solution concentration with an explicit basis, such as mass fraction or mass
  per volume;
- supported dose representation, including mass and, only when justified,
  volume;
- density when volume-to-mass conversion requires it;
- reference temperature or applicable temperature conditions for density;
- validated practical-use limits;
- composition/specification evidence;

The Engine owns this generic material model and may provide a deliberately
small set of validated ideal chemical identities. Consumer applications own
commercial-product catalogs, brand and supplier records, availability,
purchasing data, licensing, and persistence. They translate a selected product
record into the Engine's material representation rather than requiring the
Engine to store or distribute the product catalog.
- optional manufacturer/product metadata when it is part of a sourced material
  definition.

"Liquid" is therefore not a hydration state analogous to anhydrous or
dihydrate. It is a material/solution containing an underlying chemical
identity. A mass-fraction solution can be resolved from measured solution mass
to active chemical mass without density. A volume dose requires an explicit
basis that can defensibly resolve active mass: mass fraction additionally
requires solution density, while an exact active-mass-per-solution-volume basis
does not. Any volume-dependent basis must retain its applicable temperature
condition. The engine must never assume that a concentrated aqueous solution
has density 1 g/mL.

Reported assay or concentration ranges must remain ranges. The engine must not
silently replace a commercial specification such as 77–80% with its arithmetic
midpoint and present that value as measured or exact. If a deterministic
calculation requires one representative value, the caller or material policy
must select it explicitly and the result must retain that assumption.

Solubility and dissolution kinetics are related but distinct. Equilibrium
solubility/saturation depends on conditions such as temperature, pH, ionic
composition, and for carbonate systems CO2 state; dissolution rate additionally
depends on particle size, mixing, contact time, and other process conditions.
A single generic solubility scalar must not be treated as a complete prediction
of whether an addition dissolves during a real process.

Calcium carbonate/chalk is intentionally excluded from the current simple
complete-dissolution ingredient set. Its useful dissolved contribution depends
strongly on carbonate/CO2 equilibrium and dissolution/precipitation behavior,
so assigning every added gram fixed dissolved Ca2+ and carbonate contributions
would overstate what the water actually receives. Specific claims about where
undissolved chalk remains or when it later reacts require direct evidence before
becoming engine behavior.

The initial 0.4 implementation provides the public
`ExactMassDosedTreatmentMaterial` boundary for the narrow case where one gram
of measured material is exactly one gram of its identified treatment chemical.
Its positive mass dose increment records operational resolution without
performing rounding. The supported facade supplies the reviewed built-in
chemical identities for constructing these materials; general chemical-
identity authoring remains outside that facade. Assay variation, liquid
preparations, volume dosing, and material-specific use limits remain outside
this initial type.
Each optimizer request separately supplies a positive maximum measured mass for
every permitted material. That batch-specific value is an explicit operational
constraint, must permit at least one whole declared dose increment, and must not
be presented as a sourced universal safety, sensory, solubility, or regulatory
limit.

Release 0.5 adds pure anhydrous calcium chloride (`CaCl2`) as a separate
supported chemical identity from calcium chloride dihydrate (`CaCl2·2H2O`).
Both remain ideal chemical identities: neither represents an unspecified
commercial flake, assay range, solution, or retained-moisture condition.

Release 0.5 also adds mass-dosed treatment-material types with explicitly
dimensionless active-chemical mass fractions and separate solid or aqueous-
solution form. Exact fractions resolve measured material mass to active
chemical mass and then reuse ordinary `TreatmentAddition` semantics. Ranged
fractions preserve their endpoints and return active-mass bounds; they cannot
produce an exact addition or silently use a midpoint. Active mass can be
resolved without density. Under 9.16.1 a positive mass-dosed aqueous
solution also requires density at the applicable temperature to calculate
final water. Solid additions retain their existing mass-based behavior.
Optional composition-source metadata retains the document behind a material
definition separately from the chemical identity and from any
practical-use-limit policy.

Release 0.5 represents a practical-use limit as a separate, sourced and
versioned caller-selected policy. The policy binds to one exact material key,
states its applicability, and expresses a maximum measured material mass per
total water volume. `TreatmentMaterialUseLimitVolumeBasis` makes that
denominator calculation policy explicit; its initial and only supported value
is the optimizer's requested total water volume (the pre-dose blend volume).
This is not the source-report `WaterStage`, finished-product volume, mash-water volume, or an
unspecified process volume. An optimizer request retains both that policy and
its own explicit maximum measured mass. The engine rejects a request whose
maximum exceeds the volume-scaled policy; it does not silently clamp the
request, reinterpret another denominator basis, or treat the policy as a
universal safety, sensory, solubility, or regulatory claim. If the policy
permits less than one whole material dose increment at the requested volume,
the request is rejected rather than treated as permission for a zero-only
candidate. Both comparisons with the volume-scaled policy allowance use a
relative tolerance of 1e-12 and zero absolute tolerance to accommodate
floating-point rounding in unit conversion and volume scaling.

The optimizer admits solid exact mass-fraction materials. See the
[final mixture volume design](#9161-final-mixture-volume) for the aqueous
material restriction. Whole increments, request maximums, and mass ranking
refer to material mass; stoichiometric ion and reviewed alkalinity coefficients
use the corresponding resolved active chemical mass. Returned plan additions
retain both quantities and are replayed through the ordinary forward path.
Ranged compositions remain excluded because no uncertainty or representative-
value policy has been adopted. Plan material additions provide operator text
from measured material mass plus resolved active mass; nested forward
preparation instructions remain an audit description of the active chemical
replay and are not substituted for the physical-material dose.

An exact mass-fraction aqueous solution may also be resolved from a measured
volume when exact density and its reference temperature are supplied. The
caller must provide the actual measurement temperature; it must match the
density reference condition after unit conversion. A mismatch is unsupported
because the engine does not interpolate density tables or apply an inferred
thermal correction. The result retains measured volume, measurement
temperature, solution mass, active chemical mass, the ordinary treatment
addition, and operator-facing text. Composition and density provenance remain
separate. This is a manual resolution path and is not admitted to the optimizer.
Under 9.16.1 the resolver carries the measured volume into the forward calculation.

An aqueous solution specified directly as exact active chemical mass per
solution volume has a distinct manual resolution path. It requires the
concentration's reference temperature and a matching measurement temperature,
then calculates active mass directly from measured volume times concentration.
Density and total solution mass are neither required nor inferred because this
reporting basis already relates active mass to solution volume. The result
retains measured volume, measurement temperature, active chemical mass, the
ordinary treatment addition, and operator-facing text. Its concentration
source remains distinct from chemical identity. Temperature correction and
optimizer admission remain unsupported.

The mass-per-volume resolver likewise passes the measured dose volume to
the forward calculation under the following design.

#### 9.16.1 Final mixture volume

Each accepted external liquid dose contributes its solution volume to the
final mixture. The blend volume and source-report concentrations remain
available for comparison with final water.

For each conservative linear constituent i:

```text
V_final   = V_blend + sum(v_j)
C_final,i = (V_blend * C_blend,i + sum(m_ij)) / V_final
```

Here `V_blend` is the physical blend volume from 9.15, `v_j` is the volume
added by treatment j, and `m_ij` is the stoichiometric mass of constituent i
supplied by that treatment. Total alkalinity uses the same balance in signed
equivalents under `conservative_equivalent_alkalinity_v1`. For example,
adding 100 mL of sodium-free stock to 1.000 L containing 100 mg of sodium
gives a final sodium concentration of 100 mg / 1.100 L, or 90.91 mg/L.

##### Assumptions

The result records the applicable assumptions by name:

- comparable volume measurement temperatures, without thermal correction;
- additive liquid volumes;
- zero modeled volume change from dissolving a solid; and
- zero modeled ions and alkalinity from the carrier water of an external stock.

##### Dose volume

- A volume-dosed aqueous solution contributes its measured solution volume.
  Both the mass-fraction-plus-density and mass-per-volume resolvers carry
  that volume into the forward calculation.
- A mass-dosed aqueous solution contributes its measured solution mass
  divided by the supplied exact density at the matching measurement
  temperature. The engine must never infer a density of 1 g/mL.
- A solid contributes zero modeled volume. Dissolving it in water drawn from
  the batch and returning all that water counts as a solid addition. The
  blend already includes that water and its constituents.

A zero-mass dose contributes nothing and needs no density. For a positive
mass-dosed aqueous stock, `ExactMassFractionTreatmentMaterial.treatment_addition()`
must determine the stock volume or raise an error identifying the material
before the dose enters the forward calculation. Pass the resolved addition
to the forward calculation. The two-argument `TreatmentAddition(ingredient, mass)`
declares a solid dose with zero modeled volume change. Rebuilding an aqueous
dose this way from `active_ingredient_mass()` loses the stock volume. The
active mass alone remains available without density for display or records.

Preparation instructions for resolved stocks identify the stock, the
quantity the operator weighed or measured, and the measurement temperature.
The density-derived volume of a weighed stock enters the volume balance.
After a positive stock addition the instructions report the calculated final
volume as the expected result of mixing.

##### Final state and contribution matrix

Final ions, final alkalinity, final target comparison and all matrix
contributions use the same `V_final`. Reported source concentrations and the
pre-dose blend profile retain their own bases.

```text
source cell    = V_s * C_s,i / V_final
treatment cell = m_ij / V_final
```

For a fully resolved constituent, the cells sum directly to its final
concentration. If any contributing amount is unknown, the known cells give
a partial subtotal and the final concentration remains unknown, as in 9.15.

##### Optimizer and practical-use limits

The 0.5 optimizer admits only solid materials.
Future aqueous admission requires a known dose volume, the forward model's
denominator, ranking by deviation in the reported concentration units, and
forward replay that reproduces each plan's score and chemistry. A density
at the applicable temperature determines volume for a mass-dosed solution.
Multiplying target inequalities by a positive final volume preserves their
feasibility, but ranking by the resulting mass residual can reverse plan
order when volumes differ.

Practical-use limits apply to measured material mass per requested pre-dose
blend volume. Adding a liquid product cannot increase its own allowance.

##### Deferred until a consumer needs liquid or acid workflows

Revisit unknown-volume estimates, a measured final-volume override, carrier
composition and aqueous optimization together with a consumer workflow. For
a known amount, unknown positive dilution bounds a signed concentration
between its known-volume estimate and zero. An unknown amount still leaves
the constituent unresolved. A public volume-basis enum and interval-aware
target statuses are deferred with that work.

When a consumer needs liquid or acid dosing, revisit retaining the originating
treatment material on each resolved addition so the forward calculation can
validate the dose volume against its material form.

### 9.17 Future TreatmentPlan

A complete plan should contain:

- stable strategy identity and a result-local plan identity;
- source-water volumes and fractions;
- measured treatment-material additions and resolved active chemical amounts;
- blended-water profile;
- predicted final profile;
- per-source and per-treatment contribution matrix;
- objective and component scores;
- target deviations;
- constraint outcomes;
- distinct input-support, feasibility, target-fit, and operational-practicality
  outcomes;
- warnings and explanation codes;
- assumptions;
- solver status/tolerances;
- chemistry, solver, and conformance-data versions.

Optimizer plans must reuse the ordinary blend and treatment domain semantics.
Applying an accepted plan through the standard forward path with its practical
measured doses must reproduce the final chemistry stored in the plan; the
optimizer must not introduce a parallel chemistry representation for generated
additions.

### 9.18 Intended water use is calculation context

The same physical source water can be evaluated or treated differently depending on what the user intends to do with it. Brewery examples include brewing liquor, dilution water, spirit-proofing water, and other validated process uses. Future domains may add contexts such as coffee brewing without changing the source-water representation.

The design should therefore leave room for a lightweight `IntendedWaterUse` or equivalent request-context concept. It may select applicable questions, targets, limits, warnings, or calculation models, but it is not part of `SourceWaterProfile` and it must not alter reported source chemistry.

Version 1 does **not** require a generalized cross-domain suitability-criteria framework. Only intended-use distinctions with concrete, validated behavior should be implemented. Additional brewery purposes and future domain-specific criteria can be added when their requirements are established by actual use cases and evidence.

## 10. Reported, representative, and derived data policy

The engine must enforce a strict distinction between what a source said and what the engine calculated, selected, normalized, or inferred.

### 10.1 Exact reported value

An exact value is stored as reported. It is used directly when the scientific model treats it as representative.

### 10.2 Reported statistic

A report may label a result with a statistic such as ordinary average, RAA, LRAA, percentile, highest, or lowest. That label is part of the source data and must be preserved.

The engine must not assume that every table column named "average" represents the same statistical operation, and adapters must not map a named regulatory statistic into `reported_average` merely because it contains the word "average".

### 10.3 `reported_average`

The field name is specifically **`reported_average`**. It may be populated only when the source itself reports an ordinary average or when a documented importer maps a source concept that is explicitly equivalent to that meaning.

It is not a convenience cache for:

- a midpoint;
- a selected representative value;
- a reconstructed mean;
- RAA/LRAA;
- a percentile;
- highest/lowest results;
- another derived statistic.

### 10.4 Linear numeric range without reported average

For linear quantities such as ion concentration, alkalinity, hardness, TDS, and conductivity, a midpoint may be derived on demand **only when both endpoints are exact numeric values and the calculation policy permits a midpoint representative**:

```text
minimum + maximum stored
midpoint calculated on demand when needed
midpoint not persisted as reported data
```

### 10.5 Linear numeric range with reported average

Store all three independently:

```text
minimum
maximum
reported_average
```

The reported average is used for representative calculations even if it differs from the range midpoint.

### 10.6 Qualified ranges, bounds, and `ND`

A range such as `ND–11.1` or `<3–14` is not an ordinary numeric interval. A midpoint must not be calculated unless an explicit policy first resolves each qualified endpoint into a justified numeric value.

Likewise:

- `ND` has no implicit numeric value;
- `<X` is not automatically `X`;
- `>X` is not automatically `X`;
- detection/reporting limits must remain separate when provided.

Any numeric substitution policy must be explicit and must produce **derived** data with assumptions/warnings.

The implemented source-profile resolution boundary requires a caller-supplied `SourceResolutionPolicy`. Exact reported values and independently reported averages remain directly usable, but a range-only linear reported quantity has no default `calculation_value`. Ion concentrations, alkalinity, total hardness, TDS, conductivity, and reported disinfectant concentrations expose policy-controlled resolution for an exact numeric range, and derive a midpoint only when `allow_exact_range_midpoints` is explicitly enabled. This prevents later comparison or optimization code from silently opting into midpoint substitution merely by reading a convenience property. Bounds, `ND`, and qualified ion ranges without an independently reported average remain unresolved and are omitted from the derived aqueous state rather than treated as zero. Each reported ion receives a structured resolved/unresolved outcome so the calculation method or unresolved reason remains auditable.

### 10.7 Nonlinear quantities

A generic midpoint policy must never be applied automatically to nonlinear/logarithmic quantities such as pH. Each such quantity requires its own scientifically justified aggregation semantics.

### 10.8 Derived values

Derived values should carry or be reproducibly associated with:

- model/version;
- assumptions;
- source fields used;
- calculation method;
- warning/approximation status where applicable.

The deterministic calculation layer uses an exact derived aqueous chemical state with canonical float concentrations in mg/L. An ion omitted from that state is **unknown/not represented**, not zero. Forward treatment application records a structured per-ion resolved/unresolved outcome. A known treatment contribution to an omitted ion remains available for audit, including the treatment index and requested addition that produced it, but it is not called the final total concentration unless the starting state explicitly contains a known value (including an explicit zero when zero is genuinely known).

Canonical unit normalization is not permission to erase original reporting semantics. Derived or normalized values must not overwrite source measurements.

## 11. Source versus target semantics

Source and target profiles are deliberately separate types because they answer different questions.

A **source profile** says:

> This is what this available water source was measured or reported to contain.

A **target profile** says:

> This is the chemistry we would like the treated water to approach or satisfy.

Consequences:

- source profiles emphasize source-document metadata, water identity, dates, plants/locations, report semantics, averages, ranges, and detection limits;
- target profiles emphasize desired values, acceptable ranges, weights, hard limits, and use context;
- historical city profiles belong under target/reference data unless there is a specific historical source-water analysis being represented;
- an achieved treated liquor from a prior successful batch may later be saved as a target for reproduction without pretending it was the original source water.

The deterministic comparison boundary operates on an exact derived `AqueousChemicalState`. Exact target values are closed point criteria. Ordinary exact-ended target ranges include both endpoints.

For ions, `IonConcentrationUpperBound` and `IonConcentrationLowerBound` express strict qualifiers in source reports (< and >) and inclusive limits in targets (≤ and ≥). Target comparison accepts equality and treats an excursion within an absolute tolerance of 1e-9 mg/L as zero deviation. Optimizer plans take their target fit from forward replay. Any workflow converting a source observation into a target must ask the caller to choose that target explicitly and identify any change in meaning, such as converting a reported <20 mg/L to a requested maximum of 20 mg/L.

Signed deviation is negative below a criterion, positive above it, and zero when the criterion is satisfied. A missing state ion remains indeterminate rather than becoming zero. Qualified source-style ranges and `ND` target records remain representable for provenance but are explicitly unsupported for numeric matching until a concrete target semantics exists. A target pH is likewise retained as not calculated until the reusable working-water pH model is implemented; reported source pH is never substituted for derived working-water pH.

## 12. Reference data and real-world fixtures

Reference data is version-controlled and is never accepted merely because it appeared in an old calculator or an uncited table.

### 12.1 Real-report pressure-test corpus

A cross-project review with FermentationJSON examined recent municipal and bottled-water reports from:

- San Francisco;
- Bend;
- Santa Cruz;
- California Water Service / Chico;
- Boulder;
- Asheville;
- Niagara Bottling;
- Primo Water / Sparkletts.

This corpus exposed reporting patterns that must shape the calculator model rather than being treated as parser edge cases: `ND`, explicit bounds, censored range endpoints, several kinds of reported statistics, result-specific timing, typical-analysis coverage, distinct water identities, multiple sampling stages, and regulatory limits adjacent to measured results.

These reports should remain a standing pressure-test corpus for both the calculator and FermentationJSON schemas.

### 12.2 Source-water fixtures

The repository currently contains five data-driven real-report fixtures under `test-vectors/water/reports/`:

- **Santa Cruz 2025** — multiple treatment-plant profiles, exact numeric ranges, independently reported averages, pH ranges, and no invented bicarbonate from alkalinity;
- **Niagara 2024 / 2023 analysis** — bottled finished-product context, multi-facility reported averages, explicit conductivity reference temperature, and directly reported `mg/L HCO3` normalized to the existing bicarbonate ion field while total alkalinity remains separate;
- **Primo / Sparkletts 2023** — Typical Analysis coverage, sulfate `ND–11.1 mg/L`, ordinary ranges, range-only pH, and conductivity without an invented reference temperature;
- **California Water Service / Chico 2025** — qualified potassium range `ND–4.2` with an independently reported average, plus several ordinary ranges/averages;
- **Bend 2025** — result-specific observation timing, including sodium reported in the later annual report from a 2023 sample.

Other reviewed reports—including San Francisco, Boulder, Asheville, Portland, and additional municipal/bottled-water examples—remain useful pressure-test material but do not need fixtures unless they expose a genuinely new semantic or scientific requirement.

Fixtures must retain water/report identity, reporting period or coverage type, source URL, page/table location, original units/bases, statistic labels, sampling context when reported, and the original result form.

### 12.3 Target fixtures

Historical city and brewery profiles may be useful targets but must retain source/reference attribution. A source that publishes one Burton profile and another source that publishes a different Burton profile should produce two independently attributable records, not an undocumented average.

### 12.4 Reference-data format policy

The repository may use internal version-controlled fixtures that are richer than BeerJSON when necessary to test engine semantics such as ranges, qualified endpoints, reported averages/statistics, `ND`, detection limits, result-level timing, sample context, and source-document metadata.

Such fixtures are **test/reference formats**, not a new public interchange standard.

Public brewing interchange should use BeerJSON 1.0 where its schema can represent the data, and FermentationJSON once its richer water model is available.

## 13. BeerJSON and FermentationJSON interoperability

### 13.1 BeerJSON 1.0 is the current compatibility boundary

Until FermentationJSON water schemas are ready, BeerJSON 1.0 should be supported as the established brewing interchange format wherever its model is sufficient.

The engine's internal domain model must not be limited to BeerJSON's capabilities.

BeerJSON 1.0 water concentration fields represent a single concentration value. They do not natively preserve the richer semantics now required by this engine, including:

- min/max concentration ranges;
- independently reported averages;
- upper-bound/detection-limit semantics;
- detailed source-document metadata and attribution;
- richer alkalinity/hardness reporting metadata.

### 13.2 BeerJSON import

BeerJSON-defined water information should be imported without loss of information that BeerJSON itself contains.

Adapters should preserve original BeerJSON values/units at the boundary where practical while producing valid engine domain objects.

### 13.3 BeerJSON export

Export from the richer engine model may be lossy.

When a richer measurement must be represented as BeerJSON's single value, the export policy must be explicit and deterministic. A likely representative-value precedence for linear quantities is:

```text
exact value
or, for a range:
    reported_average if present
    otherwise derived midpoint if export of a representative value is explicitly permitted
```

Any discarded range, bound, source-document metadata, attribution, or reporting semantics must be surfaced in a structured export-loss report. The adapter must never silently imply that an exported representative value was the only value originally known.

For pH, a range-only measurement has no automatically invented representative value and therefore must not be exported as an averaged pH unless an explicit, scientifically valid policy provides one.

### 13.4 FermentationJSON

FermentationJSON is intended to become the richer portable interchange/archive representation for:

- source-water profiles;
- target-water profiles;
- treated brewing liquor;
- water blends;
- water treatment plans;
- exact/range/bound/not-detected/uncertainty semantics;
- qualified range endpoints;
- named reported statistics such as ordinary average, RAA, LRAA, percentile, highest, and lowest;
- canonical and original reported quantities;
- reporting bases;
- measurement/reference conditions such as conductivity temperature;
- profile-level and result-level observation timing;
- water identity and sample/water stage;
- source-document metadata, attribution, and citations;
- regulatory/reference thresholds kept separate from chemistry;
- model assumptions and warnings.

A likely conceptual FermentationJSON reported-result structure is:

```text
reported result
├── result form (exact/range/bound/not detected)
├── reported statistic
├── unit
├── reporting basis
├── reference/measurement conditions
├── optional detection/reporting limits
├── observation date/period
├── sampling context / water stage
└── source-document metadata / attribution
```

Canonicalized values and calculator-derived representative values sit outside the immutable description of what the report actually said.

The engine models and FermentationJSON schemas should be semantically compatible but need not be structurally identical. Serialization remains an adapter responsibility.

FermentationJSON should maintain lossless import of all BeerJSON 1.0-defined information and report losses when richer FermentationJSON data is exported back to BeerJSON.

## 14. External report-ingestion boundary

Document parsing, OCR/AI extraction, confidence scoring, user review, and persistence are consumer-application responsibilities and are not engine dependencies.

The engine receives structured candidate data only after the consumer has established the intended source/report identity and measurement interpretation. Engine-domain validation must then preserve the same scientific contracts used for manually constructed profiles, including ranges, qualified/censored values, `ND`, reported statistics, pH semantics, alkalinity/hardness basis, chlorine/chloramine identity, timing/context, and source-document metadata.

An ingestion workflow must never rely on the engine to invent missing report facts or silently reinterpret ambiguous values. Reusable deterministic import helpers may be added later only when multiple concrete consumers demonstrate a stable engine-level boundary.

## 15. Calculation pipeline

```text
Validate inputs and domain semantics
        │
        ▼
Normalize dimensional quantities with FermUnits
        │
        ▼
Resolve representative values only under explicit measurement rules
        │
        ▼
Construct available source-water blend space
        │
        ▼
Calculate fixed or candidate blends
        │
        ▼
Construct derived blended-water chemical state
        │
        ▼
Resolve treatment-material dose and assay/concentration
        │
        ▼
Determine active chemical amount
        │
        ▼
Apply chemical-identity stoichiometry
        │
        ▼
Construct final treated-water chemical state and contribution matrix
        │
        ├────────► calculate_ph(state) when explicitly requested or required
        │          by a calculation policy, using the same reusable pH engine
        ▼
Evaluate hard constraints and target deviations
        │
        ▼
Optimize under named policies
        │
        ▼
Generate distinct candidate plans
        │
        ▼
Rank, explain, and return structured results
```

Blending and treatment remain distinct operations internally even when optimized jointly. The blend state and final treated-water state are useful calculation checkpoints, but they are not separate chemistry engines.

Reported/derived semantics are resolved before a calculation uses a representative value. The calculation layer must never guess silently.

The planned pH capability must be reusable and state-based. Once a validated
model and input contract exist, any consumer should be able to request pH for a
source, blended-water, or final treated-water state through one calculation
rather than product-specific variants. The Version 1 milestone may use bounded
internal equilibrium calculations required for working-water pH, but it does
not publish a general carbonate-speciation or aqueous-equilibrium solver; those
remain Version 2 capabilities.

## 16. Version 1.0 scope and release sequence

Version 1.0 is the stable reusable engine, not an end-user application release. Consumer products may begin earlier against pinned pre-1.0 engine versions and should feed integration findings back into the engine deliberately.

The release sequence is incremental:

- **0.2:** deterministic source -> fixed blend -> mineral additions -> result -> target/reference path;
- **0.3:** supported consumer-facing Python API around the proven forward path;
- **0.3.1:** FermUnits 1.0 compatibility and release-workflow maintenance;
- **0.4:** first automatic optimizer with practical ranked candidate plans,
  explicit diagnostics, and the minimum exact-composition treatment-material
  semantics required for safe recommendations;
- **0.5:** broader treatment materials, classified target/reference semantics,
  and richer comparison behavior;
- **0.6:** optimizer and public-contract hardening beyond the first useful
  strategy set;
- **0.7:** reusable working-water pH and richer diagnostics if scientifically ready;
- **0.8:** BeerJSON/FermentationJSON interchange, versioned contracts, conformance work, and 1.0 hardening;
- **1.0:** stable documented engine and conformance boundary.

### 16.1 Version 1 engine capabilities

1. **Reported source-water representation** preserving exact/ranged/bounded/`ND` values, statistics, pH, reporting bases, identity, timing/context, provenance, and supported disinfectants.
2. **Target/reference semantics** that distinguish desired targets from sourced references and preserve evidentiary classification/provenance.
3. **Deterministic forward treatment** through explicit source resolution, fixed multi-source blending, supported mineral additions, derived blend/final states, contribution accounting, preparation instructions, notices, and target comparison.
4. **Practical treatment materials** that keep chemical identity separate from commercial/product assay or solution concentration and resolve measured material doses to active chemical amounts before optimization relies on them.
5. **Automatic optimization** for supported blends/additions with explicit feasibility/compromise diagnostics, practical rounding, and ranked named policies.
6. **Reusable working-water pH** only if a defensible state-based model, minimum-input contract, reference cases, and limitations are validated. Missing support remains explicit rather than guessed.
7. **Interchange and conformance** through BeerJSON/FermentationJSON adapters where appropriate, versioned result/request contracts, reference data, and portable test vectors.
8. **Supported consumer API** that remains framework-neutral and does not return HTML, ORM objects, or product-specific state.

### 16.2 Consumer-facing API milestone (0.3)

The published 0.2 module APIs are sufficient for pinned early consumers, but
that release's `water_chemistry_engine.__init__` exports only `__version__`.
Release 0.3 establishes a bounded documented facade around the proven
forward-calculation boundary, provides integration examples, defines pre-1.0
compatibility expectations, and adds tests for the supported surface.

The completed 0.3 implementation establishes that package-root facade. Its
explicit `__all__` includes the forward entry
point, request/input models, the complete nested source/blend/treatment audit
graph, contribution matrices, preparation instructions, comparison types,
notice codes, and supported simple treatment ingredients required for a
complete workflow.
`docs/CONSUMER_API.md` defines the supported boundary and compatibility policy;
API-level tests exercise a complete calculation, its audit and instruction
outputs, and conservative unknown propagation using only root imports. The
facade delegates to the existing 0.2 workflow and does not duplicate scientific
logic.

The first external review of this work identified that exporting only the
outer forward-result types left their nested audit unions outside the declared
compatibility boundary. Those nested result types are therefore part of the
facade. The completed source-input work also exports the complete
`SourceWaterProfile`
reporting/provenance construction graph and adopts FermUnits `PHValue` for
reported and target pH. Generalized treatment-ingredient authoring remains a
separate 0.4 contract decision. Focused external follow-up reviews verified the
result and source-input remediations before release validation began.

Convenience helpers should be driven by real consumer friction. They must not
erase reported-value semantics, silently choose representative values, or move
reusable water-chemistry policy into an application. Purpose-specific
interpretation and prediction remain consumer/domain responsibilities.

### 16.3 Version 1 validation data and consumer profiles

Engine-owned data is limited to what validates reusable scientific behavior:

- validated treatment chemical identities and practical material definitions,
  with composition/specification provenance;
- real municipal/bottled-water report fixtures that pressure-test reporting
  semantics;
- independently calculated stoichiometric reference cases; and
- portable conformance vectors.

Consumer applications own curated beer, mead, distilling, coffee, tea,
bread/pizza, historical-city, regional, RO, distilled, and other selectable
profile libraries. They preserve source/reference attribution, licensing, and
version history in their persistence layer, then construct Engine domain
objects at the calculation boundary. The Engine does not distribute or update
those catalogs.

### 16.4 Deliberately deferred from the Version 1 critical path

Engine work deferred from Version 1 includes:

- acid and alkali optimization;
- general-purpose aqueous equilibrium, precipitation, saturation, and
  solubility modeling beyond focused validated needs;
- generic acid-dose-to-target-water-pH calculation;
- generic buffer-system/equilibrium solving if a defensible reusable contract
  can be established;
- robust uncertainty propagation through optimization;
- sophisticated cost or multi-batch planning beyond reusable caller-supplied
  constraints; and
- a generalized non-additive `TreatmentOperation` framework for activated
  carbon, ion exchange, modeled reverse osmosis, deaeration, softening, and
  similar processes.

Recipe-dependent mash-pH prediction, malt/grain buffering models, residual-
alkalinity interpretation for brewing, recipe-aware mash/sparge optimization,
and other purpose-specific models are not merely deferred Engine features;
they belong in consumers or separate domain libraries that compose generic
Engine primitives.

Product-owned document extraction/review, persistence, accounts, and user-interface milestones are outside the engine roadmap.

## 17. Version 2.0 — advanced generic aqueous and reactive chemistry

Version 2 may add capabilities that require deeper chemistry models or
materially different optimization constraints while retaining a domain-neutral
contract:

- acid additions;
- alkali additions;
- alkalinity neutralization;
- acid dose to a target water pH where validated;
- deeper carbonate/bicarbonate and CO2 equilibrium chemistry beyond the focused
  working-water pH capability;
- reusable carbonate-speciation and equilibrium-state calculations;
- a general buffer-system/equilibrium solver only if it can be expressed
  without malt, grain, beer-style, coffee, dough, or other domain assumptions;
- precipitation, saturation, solubility, and dissolution behavior where
  practical and validated, including the chemistry needed before chalk can be
  modeled as an actionable treatment;
- ordered treatment/process-state effects where chemistry depends on sequence;
- reaction-time/kinetic behavior where validated and necessary;
- uncertainty propagation;
- optimization using uncertain or ranged source-water reports;
- sensitivity and worst-case plans;
- Pareto-front exploration;
- optional treatment-cost inputs; and
- broader reusable process-water workflows.

A domain consumer may use these primitives to implement recipe-aware mash-pH,
coffee extraction, dough behavior, or another specialized model. Those domain
models and their interpretation remain outside the Engine.

## 18. Version 3.0 — broader generic treatment models

Version 3 may add non-additive/reactive treatment models after concrete
validated workflows establish reusable contracts, including activated carbon,
dechlorination, reverse osmosis, ion exchange, softening/dealkalization,
deaeration, and membrane processes.

A generalized non-additive `TreatmentOperation` abstraction should be
introduced only after multiple implemented workflows demonstrate the common
contract, not to anticipate a particular consumer domain.

## 19. Version 4.0 — advanced generic process-water modeling

Broader process-water calculations may be considered when they can be expressed
through reusable water-state, treatment, and validation contracts. Industrial,
food, beverage, and other consumers retain their own safety, regulatory,
materials-compatibility, sensory, and process-specific guidance.

## 20. Optimization design

The first optimizer uses SciPy 1.17's HiGHS-backed `scipy.optimize.milp`.
Material decisions are integer counts of declared dose increments so a
continuous optimum is not mistaken for a practical measured dose.
Proportional-dilution requests additionally use one continuous diluent-volume
variable while deriving all ordinary source volumes from their preserved
current proportions. Source-volume requests use one continuous bounded volume
variable per caller-permitted source and an exact total-volume equality
constraint. ADR 0006 records the dependency, Python-compatibility constraint,
and division of responsibility between the numerical solver and the engine's
validation and result semantics.

The optimizer admits ions and material contributions through its
operation-specific capability policy. Bicarbonate and carbonate species
targets remain unsupported. With a supported total-alkalinity criterion,
starting alkalinity must be resolved and every permitted material must have
a reviewed effect under `conservative_equivalent_alkalinity_v1`. A reviewed
effect may be zero. Unknown required starting alkalinity makes an otherwise
supported request indeterminate. An unreviewed material effect makes the
request unsupported.

A material contributing bicarbonate or carbonate additionally requires a
reviewed **nonzero** alkalinity effect and a supported total-alkalinity
criterion. Sodium bicarbonate is currently the only reviewed ingredient
that meets this condition. Its sodium contribution is included in the ion
balance, but a sodium target alone does not authorize its selection.
Carbonate speciation and pH remain outside this policy.

The initial integration deliberately limits each material variable to
1,000,000 dose increments. Requests above that project-tested numerical range
are explicitly unsupported rather than silently coarsened or trusted to a
numerically unreliable solve. This ceiling is an implementation safeguard, not
a claim about meaningful real-world dosing resolution. Solver success and its
documented matrix-coefficient and bound ranges are also treated as explicit
support boundaries rather than relying on the backend to reinterpret small
values as zero or large values as infinite. Solver success and its reported
objective are retained as audit data but are not accepted as the engine result:
the engine requires the complete decision vector, validates integer counts
within the backend's documented MIP feasibility tolerance and declared bounds,
rejects a non-finite or negative raw deviation objective, reconstructs the
objective from the returned counts, and verifies that reconstruction against
the ordinary forward calculation. The reconstructed value is the authoritative
plan score; the raw objective remains diagnostic audit data and is not required
to equal it more closely than the numerical backend guarantees.

### 20.1 Decision variables

Version 1 decision variables may include:

- volume or fraction of each source water;
- mass of each supported treatment material;
- treatment-material volume only when an explicit mass-per-volume basis or
  mass-fraction-plus-density data make active-mass conversion deterministic;
- optional binary variable indicating whether a treatment material is used;
- practical rounded amount where discrete dosing is required.

The first optimizer request must make blend authority explicit. A caller may
require the existing blend to remain fixed, allow its existing source
proportions to scale down to admit a diluent, or permit source volumes to vary
within supplied bounds. The optimizer must not silently change source
quantities or move between these policies. Existing manual treatment additions
are deliberately not decision-variable inputs for the first release.

For proportional dilution, current ordinary-source volumes define proportions,
not required minimum volumes. The selected non-diluent volume is distributed in
exactly those proportions, subject to each source's maximum, and the remainder
comes from the separately supplied diluent within its maximum. Every target ion
must be numerically resolved in the diluent before it can be a decision
variable; an omitted or unresolved result remains unknown rather than becoming
ideal-zero water. The optional no-dilution plan is meaningful only for this
policy, is solved independently under a zero-diluent constraint, and is omitted
when operationally equivalent to the preferred plan.

For source-volume optimization, `current_volume` provides a deterministic
reference point for the linear model but is not a minimum or a required blend.
Every selected source volume may vary from zero through its caller-declared
maximum, and selected volumes must sum to the requested total. The engine
constructs an internal feasible reference blend before solving and expresses
source decisions as volume changes around that reference; this algebraic
reference does not represent reported zero chemistry or alter the final plan.
Because any permitted source may receive positive volume, every target ion must
be numerically resolved for every source. A missing or unresolved result makes
the request indeterminate instead of silently excluding that source or treating
its concentration as zero.

### 20.2 Constraints

- Source volume fractions sum to one. Under every blend policy, the selected
  source volumes, including any diluent, must sum to the requested pre-dose
  blend volume.
- Source amounts remain within availability bounds.
- Treatment-material quantities remain within validated limits.
- Material assay/concentration semantics are sufficient to resolve each candidate dose to an active chemical amount.
- Hard target limits are respected when feasible.
- Decision variables cannot be negative.
- User-excluded waters, chemical identities, and treatment materials remain unused.
- Real RO water is a characterized source unless the caller deliberately
  selects a separately documented ideal-diluent model; unknown RO chemistry
  must not silently become zero.

### 20.3 Objective components

Objective components should be calculated separately rather than hidden in one undocumented score:

- weighted ion deviation;
- hard-constraint violation penalty;
- number of treatment products;
- total measured treatment-material mass;
- dilution-water usage;
- deviation introduced by dose rounding;
- optional application-provided cost.

### 20.4 Named policies

Named policies map to documented objective weights and constraints and must be versioned.

Examples:

- closest match;
- fewest products;
- lowest total addition;
- least dilution;
- no dilution;
- water-only;
- permitted ingredients only.

The first optimizer should normally return up to two useful preferred plans
when meaningfully different supported alternatives exist and should support an
optionally requested no-dilution best-effort plan. The engine should generate
candidate plans, remove duplicates/operational equivalents, then rank the
meaningful alternatives deterministically. It should explain the principal
tradeoff or binding constraint rather than requiring a consumer to infer it
from raw objective scores.

The bounded 0.4 strategy set implements that rule lexicographically. The first
plan minimizes absolute target deviation, then total measured material mass. A
second preferred plan is returned only when it preserves the same primary
target-deviation optimum while reducing the number of treatment products; it
minimizes binary product-use decisions before using measured mass as a tertiary
criterion. The plan reports the product-count and mass tradeoff. This is not a
claim that fewer products are chemically superior. A requested no-dilution
best-effort plan is solved independently and follows the preferred candidates,
so a result may contain two preferred plans plus that requested comparison.
When the no-dilution starting blend already exceeds an ion's target maximum,
the result identifies the ion and unavoidable starting deviation under the
constant-volume solid-addition model. An external stock lacking that ion
could dilute it if liquid treatments are admitted under 9.16.1.

### 20.5 Result exactness language

Result semantics must distinguish independent dimensions rather than treating
every mathematically returned answer as an achievable recommendation. At
minimum, distinguish input/model support, mathematical feasibility, target fit,
and operational practicality. Within those dimensions, report cases such as:

- exact within declared numerical tolerance;
- all target ranges satisfied;
- closest feasible under constraints;
- mathematically feasible but operationally impractical;
- infeasible with supplied sources/treatments;
- solver failure or indeterminate result.

## 21. Units and localization

### 21.1 Recommended canonical calculation units

- volume: liter;
- solid mass: gram;
- liquid treatment volume: milliliter;
- ion concentration: milligram per liter;
- molar concentration: mole or millimole per liter;
- equivalent concentration: milliequivalent per liter;
- temperature: degree Celsius;
- density: kilogram per liter or gram per milliliter;
- conductivity: microsiemens per centimeter where used canonically.

### 21.2 Consumer input and display units

Consumer boundaries may accept or display quantities such as:

- liters, milliliters, hectoliters;
- US liquid gallons, quarts, pints, fluid ounces;
- Imperial gallons, quarts, pints, fluid ounces;
- kilograms, grams, milligrams, micrograms;
- ounces, pounds, grains;
- mg/L, µg/L, g/L;
- ppm/ppb only under documented assumptions;
- mol/L, mmol/L;
- eq/L, mEq/L;
- hardness/alkalinity reporting units;
- brewing addition rates such as g/L, g/US gal, g/hL, and lb/US beer barrel.

The engine should normalize dimensional quantities without conflating unit conversion with chemical reporting semantics. Locale and product presentation are consumer concerns and must never change stored/scientific meaning.

### 21.3 FermUnits boundary

FermUnits handles physical quantities and conversions. Version 0.1.3 also owns
a non-Pint semantic `PHValue` and the exact pH-to-hydrogen-ion-activity
transform. It does not own an activity model, concentration/activity
conversion, calculated water pH, or measurement-result metadata.

The engine imports `Q_` and the public generic `Quantity` type from FermUnits,
not directly from Pint. Pint remains the underlying physical-unit
implementation and its genuine quantity objects cross the boundary, but
FermUnits owns the dependency, supported version range, registry, and public
typing surface used here.

The water engine retains semantic information and chemistry policy that is not
merely dimensional, including:

- analyte identity;
- `as CaCO3` basis;
- reported vs. derived status;
- reported versus calculated pH, ranges/statistics, measurement context, and
  every model-dependent pH operation;
- treatment chemical identity/hydration state and, where applicable, treatment-material assay/concentration semantics;
- source-document/reference attribution metadata;
- source/target semantics.

Reported/source quantities preserve supported scalar magnitude representations
(`int`, `float`, `Decimal`, or `Fraction`) rather than erasing Pint's magnitude
type with `Any` or coercing source data to binary floating point. Derived
engineering calculations may deliberately normalize to `float` at a documented
calculation boundary. Array/vectorized quantities remain out of scope until an
implemented feature requires them.

## 22. Public API direction

Release 0.3 establishes a deliberately bounded supported Python facade. The public API accepts framework-neutral structured requests/domain objects and returns structured results plus stable warning/explanation codes.

The 0.2 implementation exposed the forward workflow through module-level APIs
such as `ForwardWaterSource`, `SourceResolutionPolicy`, `TreatmentAddition`,
and `calculate_forward_water(...)`. Release 0.3 establishes the package root as
the supported consumer facade; specialized module paths remain importable but
are not the preferred compatibility boundary.

The implemented package-root direction is:

```python
from water_chemistry_engine import calculate_forward_water

result = calculate_forward_water(...)
```

The supported result graph includes the derived state, source-resolution,
fixed-blend, treatment-application, contribution-matrix,
preparation-instruction, comparison, and notice types needed to interpret the
complete forward result without importing their defining modules. Root export
does not imply that every transitive source-report or future ingredient model
is already a stable authoring contract; those boundaries are documented and
added deliberately.

Future capabilities such as `calculate_ph(...)` and `optimize_treatment(...)` should join the public facade only when their scientific contracts are implemented and validated.

The public API must not return HTML or depend on application database objects. Convenience APIs must not silently hide source-resolution policy, unknowns, or scientific assumptions.

## 23. Cross-platform conformance strategy

The Python engine is the reference implementation, not necessarily the runtime used by every future consumer.

The engine should:

1. stabilize behavior and domain contracts;
2. publish versioned request/result schemas where a platform-neutral contract is justified;
3. publish portable conformance vectors;
4. require alternative implementations to pass the shared vectors before claiming equivalent behavior.

This preserves calculation consistency without making the engine repository own any particular native/mobile product.

## 24. Testing and validation strategy

### 24.1 Unit tests

- domain validation;
- ion/concentration behavior;
- range and reported-average semantics;
- `ND`, upper/lower bound, and qualified range-endpoint semantics;
- named reported-statistic preservation;
- profile-level and result-level timing precedence;
- sample/water-stage preservation;
- regulatory-reference separation from chemistry;
- reporting-basis preservation;
- pH nonlinear semantics;
- stoichiometric contribution for each treatment chemical identity;
- material-dose resolution for representative solid assays and liquid concentration bases once implemented;
- unit conversions and dimensional rejection;
- target deviation/range logic;
- practical rounding;
- warning/explanation codes.

### 24.2 Required pH tests

Tests must prove that:

- a reported average pH is preserved exactly;
- a pH range without a reported average does not yield an arithmetic midpoint;
- range-only pH does not pretend to have a representative average;
- individual-observation aggregation, if implemented, occurs in linear hydrogen-ion activity/concentration space under an explicit model;
- any calculated pH aggregate is marked derived, not reported;
- `calculate_ph(...)` never mutates or populates `ReportedPH`;
- chemically equivalent states produce equivalent pH regardless of whether the state originated as a single source, blend, or treated-water result;
- insufficient chemical state produces an explicit insufficient-data outcome rather than a guessed pH;
- calculated pH results retain the selected model/version and material assumptions/reference conditions;
- changing a model-relevant input invalidates/requires recalculation of the previously derived pH at the application/result-state boundary.

### 24.3 Property-based tests

- blend fractions sum correctly;
- blended concentration remains within source extrema for conservative linear constituents;
- reordering source waters does not change a blend result;
- equivalent unit inputs produce equivalent canonical results;
- zero additions leave blend chemistry unchanged;
- no negative decision-variable volumes/additions are returned;
- adding a zero-volume source has no effect.

### 24.4 Reference tests

- official utility/laboratory water reports;
- published analytical examples where licensing permits;
- independently calculated stoichiometric examples;
- cross-checks against trusted brewing references;
- independently reconstructed historical calculation examples only after verifying their formulas and assumptions.

### 24.5 Optimizer tests

- known exact solutions;
- known infeasible problems;
- source-ion-above-target diagnostics;
- ingredient coupling cases;
- discrete weighing increments;
- deterministic candidate ranking;
- distinct-plan generation.

### 24.6 Cross-platform conformance vectors

Portable versioned request/result pairs should allow Swift, Kotlin, Dart, JavaScript, or other implementations to demonstrate conformance with the reference engine.

### 24.7 Conservative-equivalent alkalinity tests

The 0.5 alkalinity slice must cover at least:

- equal- and unequal-volume blends of known source alkalinities;
- missing and unresolved positive-volume source propagation;
- a zero-volume unknown source that does not contaminate the result;
- preservation of an explicitly reported zero;
- 1.000 g/L NaHCO3 contributing approximately 595.7 mg/L as CaCO3 and the
  independently correct sodium contribution;
- coexistence of reported total alkalinity and reported bicarbonate without
  deriving or overwriting either;
- exact, range, lower-bound, and upper-bound target comparison with signed
  deviation;
- contribution-matrix source and treatment audit records;
- optimizer rejection when starting alkalinity is unresolved or no appropriate
  alkalinity criterion is present;
- continued rejection of bicarbonate and carbonate optimizer targets;
- post-rounding forward replay reproducing a plan's reported final alkalinity;
- stable conservative-equivalent calculation-basis and limitation metadata;
  and
- working-water pH remaining explicitly `NOT_CALCULATED`.

## 25. Safety and scientific-integrity considerations

- Treat acids and alkalis as hazardous once supported.
- Include practical-dose limits and clear warning codes.
- Never infer missing concentration, concentration basis, purity/assay,
  hydration state, liquid density, applicable volume-reference temperature, or
  reporting basis without exposing the assumption.
- Never replace a ranged commercial assay/concentration with an unlabeled midpoint and present it as exact.
- Never model chalk as a fixed complete-dissolution Ca2+/carbonate addition without a validated carbonate/CO2 and dissolution/precipitation model.
- Never silently replace reported data with calculated data.
- Never silently convert alkalinity to bicarbonate.
- Never arithmetic-average pH.
- Never coerce `ND` to zero or an unspecified detection limit.
- Never treat a regulatory/advisory threshold as a measured concentration.
- Never confuse chloride with chlorine, total chlorine, or chloramine; preserve the source's disinfectant terminology and reporting basis.
- Keep source citations, report periods, and data dates visible.
- Prevent malformed units and impossible values from reaching optimizers.
- Put critical calculation limits in the engine, not only in consumer-side validation.
- Do not present target matching as a guarantee of flavor, fermentation performance, or safety.
- Externally extracted report values require deterministic engine validation before they are treated as normal source-profile data; interactive review policy belongs to the consuming product.

## 26. Current implementation status

As of this revision, the engine repository supports Python 3.11 through 3.14,
with Python 3.11 as the compatibility baseline, plus uv, Ruff, mypy, pytest,
Hypothesis, GitHub Actions, the installable `water-chemistry-engine`
distribution, and FermUnits from PyPI. The locked environment uses FermUnits
1.0.0, while a dedicated compatibility job retains coverage of the supported
0.1.3 floor. CI executes the runtime test suite across Python 3.11, 3.12, 3.13,
and 3.14, while Ruff and mypy are configured against Python 3.11 language
semantics. The reproducible project gate synchronizes the engine and development
dependencies before running formatting, linting, strict typing, tests, and the
engine distribution build.

Implemented and tested domain work includes:

- canonical ion identifiers;
- exact ion concentrations;
- exact and qualified concentration ranges;
- exact, upper-bound, lower-bound, and not-detected range endpoints;
- standalone upper-bound, lower-bound, and not-detected concentration results;
- independently reported ordinary averages for linear ranges;
- derived midpoint-on-demand behavior only for exact numeric linear ranges without a reported average;
- explicit refusal to invent a representative value for qualified ranges without a reported average;
- controlled reported-statistic semantics including single observation, ordinary average, RAA, LRAA, percentile, highest, lowest, and explicitly labeled other statistics;
- reusable result context for result-specific timing, coverage semantics, water stage, and sample location;
- `WaterIdentity` and physical-source identity separate from source-document metadata;
- `SourceDocumentMetadata` with publisher vs. optional explicit analysis provider, title/date/URL/retrieval/page-reference/notes;
- source-water profiles with mutually exclusive single observation dates and observation periods;
- target-water profiles;
- alkalinity with explicit `as CaCO3` basis;
- total hardness with explicit `as CaCO3` basis;
- TDS;
- conductivity with optional reference temperature;
- structured `ReportedPH` using FermUnits `PHValue`, with exact/range/reported-average semantics and enforced prohibition on arithmetic midpoint/mean behavior for range-only pH;
- bicarbonate-alkalinity reporting-basis conversion for an explicitly identified bicarbonate result without treating total alkalinity as bicarbonate;
- five data-driven real-report fixtures: Santa Cruz, Niagara, Primo/Sparkletts, Cal Water/Chico, and Bend;
- focused reported-disinfectant preservation, including unqualified chlorine, free/total/combined chlorine, chloramine/named chloramine species, chlorine dioxide, source labels/bases, and result context/statistics.

The full project gate is maintained with Ruff formatting/lint checks, strict mypy, and pytest. Hypothesis property tests exercise core blend, contribution-accounting, and target-comparison invariants in addition to the example-based suite.

The real-report pressure-test phase has served its immediate purpose. Additional reports should be added only when they expose a genuinely new semantic or scientific requirement rather than simply increasing fixture count.

First-class source-report preservation of chlorine/chloramine and related disinfectant reporting is now implemented. The Santa Cruz 2025 fixture pressure-tests an unqualified distribution-system `Chlorine` result as its own reported disinfectant rather than inferring free chlorine or mapping the result to chloride. Treatment/removal modeling remains deliberately out of scope for this representation layer.

Release 0.2 completes the **deterministic forward treatment calculation** boundary. Validated simple treatment-ingredient identities, generic stoichiometric ion contributions, exact derived aqueous chemical states, forward application of one or more additions to a known water volume, explicit source-profile-to-derived-state resolution, fixed source-water blending by volume or fraction, structured target/reference comparison, and end-to-end orchestration across those boundaries are implemented. The forward-calculator result retains every source-resolution result, the normalized fixed-blend result, treatment-application result, explicit blend/final states, and optional source/blend/final target comparisons rather than flattening the workflow into final numbers. Blend and treatment results both preserve structured per-ion resolution outcomes and contribution detail while keeping unknown totals unknown. Target comparison preserves exact/range/bound satisfaction and signed deviation, keeps missing state ions indeterminate, refuses to reinterpret qualified ranges or `ND` as numeric targets, and retains target pH as explicitly not calculated until a validated working-water pH model exists. Boundary classification uses a 1e-9 mg/L absolute tolerance solely to suppress floating-point representation noise from otherwise exact deterministic arithmetic; it is separate from the 0.5 versioned comparison policies whose explicit absolute bands can classify an outside result as close or far. No policy means no closeness classification, and no policy uses a percentage of the target. A combined row-per-ion contribution matrix now reshapes the existing blend and treatment audit records for presentation without recalculating chemistry. It preserves each source and treatment as a stable column, distinguishes positive-volume unknown source chemistry from zero-volume sources, distinguishes noncontributing treatment ingredients from unknown data, and retains known partial source/treatment contribution subtotals without presenting them as complete totals when the blend or final concentration is unresolved. Structured preparation instructions now transform those already-calculated blend/treatment results into deterministic human-readable actions while retaining canonical quantities for consumer reformatting. Zero-volume sources and zero-mass treatment rows remain in the calculation/audit results but are omitted from actionable instruction text because they require no physical action. Forward-result notices now surface calculation assumptions and result limitations that consumers should not have to reconstruct from nested audit records: midpoint use, unresolved contributing source results, first-order carbonate-species blending, the complete-dissolution treatment model, unknown final-target actuals, unsupported final-target criteria, and deferred final-target-pH comparison. Source- and blend-stage target comparisons remain available on their own structured results rather than duplicating target notices at every stage. These notices do not change chemistry and preserve structured codes/context alongside deterministic English messages. Release 0.3 adds the reviewed supported consumer facade, complete source-reporting/provenance construction graph, and FermUnits `PHValue` boundary around these proven capabilities. After a small FermUnits 1.0 compatibility release, the next implementation focus is the first practical optimizer plus only the treatment-material semantics it requires; broader material support and target/reference profile semantics follow without blocking that vertical slice.

## 27. Development milestones

### Milestone 0 — repository foundation — substantially complete

- public repository and MPL-2.0 license;
- single-project uv/`src` packaging;
- engine package skeleton;
- Ruff, mypy, pytest, Hypothesis, CI;
- core design and roadmap documents.

### Milestone 1 — FermUnits and measurement semantics — substantially complete

Completed:

- FermUnits dependency;
- ion identifiers;
- exact/range/bound/`ND`/qualified-endpoint semantics;
- ordinary reported-average and named reported-statistic semantics;
- source profiles and target profiles;
- source-document metadata, water identity, physical source, observation timing, coverage, and water-stage context;
- alkalinity/hardness/TDS/conductivity;
- structured reported-pH semantics;
- bicarbonate-alkalinity basis normalization for explicitly identified bicarbonate results;
- five data-driven real-report fixtures exercising the implemented semantics;
- reported disinfectant preservation beginning with chlorine/chloramine.

### Milestone 2 / release 0.2 — deterministic forward calculator — complete

Completed:

- validated simple treatment-ingredient identities, including hydration state;
- generic stoichiometric ion-contribution calculation;
- exact derived aqueous ion-state representation;
- forward application of zero or more simple mineral additions to a known water volume with per-treatment contribution detail;
- explicit source-profile-to-derived-state resolution under a caller-supplied representative-value policy, including auditable unresolved reasons;
- fixed one-, two-, and multi-source blending by volume or fraction with auditable per-source ion contributions and conservative unknown propagation;
- target/reference profile comparison for exact values, exact-ended ranges, and one-sided numeric bounds, including signed deviation and explicit indeterminate/unsupported outcomes;
- end-to-end forward orchestration from reported source profiles through source resolution, fixed blending, mineral additions, explicit blend/final states, and optional source/blend/final target comparison;
- combined source/treatment contribution matrices built from existing audit records without a second chemistry calculation;
- structured human-readable preparation instructions built from the fixed blend and treatment results without a second chemistry calculation;
- structured forward-result notices for material calculation assumptions, unresolved contributing source values, treatment-model assumptions, target limitations, and deferred target-pH comparison;
- Python 3.11–3.14 runtime support with Python 3.11 as the compatibility baseline.

### Milestone 3 / release 0.3 — supported consumer API — complete

Completed:

- documented top-level/public forward-calculation facade;
- supported source-reporting and provenance construction graph;
- FermUnits `PHValue` boundary for reported and target pH;
- integration examples around the 0.2 workflow;
- API-level compatibility tests;
- explicit pre-1.0 request/result evolution policy;
- application-driven convenience improvements only where they preserve scientific semantics.

### Patch release 0.3.1 — FermUnits 1.0 compatibility

- verify the published FermUnits 1.0 API and artifacts;
- update the dependency boundary and lockfile;
- prove the supported consumer workflow on Python 3.11 through 3.14; and
- refresh release-workflow actions that rely on forced legacy Node.js
  execution.

### Milestone 4 / release 0.4 — automatic optimizer and practical plans

- continuous blend/mineral optimization with explicit caller constraints;
- explicit preserve-blend, proportional-dilution, and source-optimization
  policies;
- a bounded initial set of materially distinct ranked strategies, including an
  optional no-dilution best-effort plan;
- structured source quantities, measured material doses, active chemical
  amounts, final chemistry, deviations, audit data, and explanations;
- separate support, feasibility, target-fit, and operational-practicality
  outcomes;
- practical dose rounding followed by full forward recalculation;
- deterministic candidate selection and ordering;
- exact-composition, mass-dosed treatment-material semantics sufficient for the
  supported optimizer inputs; and
- end-to-end proof that applying an accepted plan through the ordinary forward
  path reproduces its reported final chemistry.

### Milestone 5 / release 0.5 — total alkalinity, materials, profiles, and comparisons

- named conservative-equivalent total-alkalinity balance across source
  resolution, blending, reviewed treatment contributions, final state, target
  comparison, contribution matrices, and eligible optimizer requests;
- modeled alkalinity kept distinct from reported/target alkalinity and from
  carbonate speciation or calculated pH;
- broader solid-material purity/assay semantics and explicit ranged-assay
  policy;
- liquid concentration-basis semantics and mass dosing;
- volume dosing only where an explicit mass-per-volume basis or exact density
  and the applicable reference temperature support it;
- sourced, caller-selected practical-use limits and broader validated material
  definitions;
- generic target/reference classification and provenance enhancements;
- target/reference classification and provenance for consumer-supplied
  profiles;
- richer comparison policies without universal percentage thresholds; and
- scientific validation cases and conformance versioning.

### Milestone 6 / release 0.6 — optimizer and contract hardening

- additional named policies beyond the bounded 0.4 strategy set;
- stronger saved-plan, serialization, and compatibility contracts;
- explicit policy, solver, and model version reporting;
- expanded independent conformance cases and numerical hardening; and
- mixed-integer support only where a concrete policy requires it.

### Milestone 7 / release 0.7 — reusable working-water pH and diagnostics

- scientifically validated `calculate_ph(chemical_state)` capability if ready;
- explicit insufficient-data results;
- model/version/assumption reporting;
- same capability reusable for source, blend, and final treated states.

A weak pH approximation is not a release requirement; unsupported derived pH may remain unknown.

### Milestone 8 / release 0.8 — interchange and 1.0 hardening

- BeerJSON import/export with explicit loss reporting;
- FermentationJSON adapters when its water schema is ready;
- stable calculation/result contracts;
- expanded authoritative reference tests and conformance vectors;
- chemistry model, package, optimizer, and conformance-data versioning.

### Milestone 9 — Version 1.0 release

- stable end-to-end manual and optimized engine workflow;
- stable supported consumer API;
- documented assumptions, operating limits, and unsupported calculations;
- complete release/conformance gate.

### Early post-1.0

- reusable process-state and ordered-treatment context where chemistry requires
  it;
- additional generic treatment chains as concrete validated requirements
  justify them.

## 28. Open design questions

1. Exact boundary between frozen dataclasses and Pydantic boundary models.
2. Which additional convenience helpers real consumer use justifies without
   weakening the supported 0.3 boundary or hiding scientific policy.
3. Whether SciPy's MILP support is sufficient for all Version 1 discrete policies.
4. Authoritative chemical-identity and treatment-material sources for each supported addition, including hydration state, commercial assay/concentration conventions, density where required, and validated practical-use limits.
5. Exact supported calculation policy for ranged commercial assay or solution concentration specifications when a deterministic representative value is required.
6. Exact BeerJSON water adapter behavior and structured loss-report schema.
7. Exact FermentationJSON water-profile and treatment-plan adapter contract once its schema is stable enough to implement.
8. Whether additional alkalinity normalization belongs partly in FermUnits or entirely in engine semantics.
9. How target-match scores should be normalized and explained.
10. Whether charge-balance diagnostics should only warn or may optionally suggest likely missing information without altering source data.
11. How regulatory/reference thresholds should be represented when preserved for report fidelity without contaminating chemistry models.
12. Exact aqueous equilibrium/activity model, validated reference data, and minimum chemical-state inputs for the reusable `calculate_ph(...)` capability.
13. Exact reusable representation for reported disinfectants and other non-optimization analytes once chlorine/chloramine support expands beyond the first concrete cases.
14. Exact reusable process-state and treatment-sequence contract needed before
    order-of-addition or other stateful treatment chemistry is implemented.
15. Exact generic metadata vocabulary for target versus reference profile classification without overfitting to coffee, tea, or dough.
16. Whether a genuinely domain-neutral buffer-system/equilibrium solver can be
    specified and validated without importing malt, grain, coffee, dough, or
    other purpose-specific assumptions.

## 29. Versioning policy

Version independently where appropriate:

- Python package releases;
- chemistry-model revisions;
- measurement-semantics revisions;
- optimization-policy revisions;
- scientific validation and conformance datasets;
- BeerJSON adapter compatibility;
- FermentationJSON adapter/schema compatibility;
- cross-platform conformance-vector versions.

A consumer-application-only change should not imply that chemistry results were produced by a new engine model. Conversely, a change to stoichiometric data, representative-value policy, pH aggregation, or scoring semantics must be traceable even if the public Python API remains source-compatible.

## 30. Summary decision

The repository is now explicitly the open-source Water Chemistry Engine rather
than a combined engine-and-application project. Release 0.2 completes
deterministic source -> blend -> treatment -> result -> target/reference
calculations and establishes Python 3.11 as the compatibility baseline. Release
0.3 makes those capabilities easier and safer for external products to consume
through a deliberate supported API.

Consumer applications should normally depend on a released, pinned engine
distribution; release-candidate testing may use an exact commit or built
artifact. Their development is expected to pressure-test the engine and reveal
useful improvements, but the ownership boundary is strict: reusable water
chemistry, treatment mechanics, measurement semantics, validation,
optimization, calculation semantics, and scientific notices belong in the
engine. Domain-specific interpretation, prediction, recommendations,
presentation, persistence, authentication, workflow, and interaction state
belong in the consuming domain.

Version 1 will provide a reusable, explainable water-chemistry engine for supported beer, mead, and distilling workflows while keeping the underlying water core generic. It preserves real-world source-report semantics—including exact values, ranges, bounds, `ND`, qualified endpoints, named statistics, reporting bases, timing, water identity, sampling context, source-document metadata, and source-reported disinfectants such as chlorine/chloramine—while supporting multiple sources, exact and ranged targets/references, practical mineral additions, final-state comparison, automatic and ranked treatment plans, contribution data, source/reference attribution, and stable consumer contracts. Intended water use remains calculation/request context rather than part of source-water identity.

The engine deliberately distinguishes reported from derived chemistry. Linear ranges may use an on-demand midpoint only when no reported average exists, both endpoints are exact, and the caller explicitly enables midpoint resolution through `SourceResolutionPolicy`. Qualified ranges do not receive an automatic representative value. pH is explicitly excluded from generic linear averaging because it is logarithmic: range endpoints are preserved, reported averages are trusted only when actually reported, and any derived pH calculation uses an explicit scientifically documented aqueous model. A missing derived-pH model must not block otherwise valid forward treatment calculations.

Consumer applications may add well-sourced coffee, tea, bread, sourdough, or pizza target/reference data when the generic water machinery can represent it. This does not imply that the Engine contains either those product catalogs or a domain-specific predictive model. Regional, historical, practitioner, experimental, standard, and optimized profiles must retain distinct evidentiary classifications; consumer applications own their persistence, curation, licensing, distribution, selection, and domain-specific interpretation.

BeerJSON and FermentationJSON adapters are intentionally later engine milestones so they do not block the supported forward-calculation API. FermentationJSON remains the intended richer long-term interchange representation without constraining the internal engine model or diminishing BeerJSON compatibility. Product-owned AI/document extraction and review workflows remain outside the engine repository.
