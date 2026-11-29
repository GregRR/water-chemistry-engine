from decimal import Decimal

import pytest
from fermunits import Q_

from water_chemistry_engine.optimization import (
    OptimizerBlendPolicy,
    OptimizerFeasibilityStatus,
    OptimizerInputSupportStatus,
    OptimizerMaterialConstraint,
    OptimizerPracticalityStatus,
    OptimizerRequest,
    OptimizerSource,
    OptimizerTargetFitStatus,
)
from water_chemistry_engine.profiles import SourceWaterProfile
from water_chemistry_engine.reported_values import SourceResolutionPolicy
from water_chemistry_engine.source_document import SourceDocumentMetadata
from water_chemistry_engine.treatment_ingredients import (
    CALCIUM_CHLORIDE_ANHYDROUS,
    GYPSUM,
)
from water_chemistry_engine.treatment_materials import (
    ExactMassDosedTreatmentMaterial,
    ExactMassFractionTreatmentMaterial,
    ExactMassPerVolumeDosedSolutionTreatmentMaterial,
    ExactVolumeDosedSolutionTreatmentMaterial,
    RangedMassFractionTreatmentMaterial,
    TreatmentMaterialForm,
    TreatmentMaterialUseLimit,
    TreatmentMaterialUseLimitVolumeBasis,
)


def _source(name: str = "Source") -> OptimizerSource:
    return OptimizerSource(SourceWaterProfile(name, ()), Q_(1, "liter"), Q_(2, "liter"))


def _material_use_limit(
    *,
    material_key: str = "gypsum",
    maximum: object = Q_(0.2, "gram / liter"),
) -> TreatmentMaterialUseLimit:
    return TreatmentMaterialUseLimit(
        key="example.gypsum.finished-water.v1",
        version="1.0.0",
        material_key=material_key,
        description="Example upper operational dose for finished water.",
        applicability="Only for the process and water state described by the source.",
        volume_basis=(
            TreatmentMaterialUseLimitVolumeBasis.OPTIMIZER_TOTAL_WATER_VOLUME
        ),
        maximum_measured_mass_per_volume=maximum,  # type: ignore[arg-type]
        source_document=SourceDocumentMetadata(
            publisher="Example standards organization",
            title="Example material-use guidance",
        ),
    )


def test_optimizer_request_preserves_explicit_blend_authority() -> None:
    request = OptimizerRequest(
        total_volume=Q_(1, "liter"),
        sources=(_source(),),
        material_constraints=(),
        source_resolution_policy=SourceResolutionPolicy(
            allow_exact_range_midpoints=False
        ),
        blend_policy=OptimizerBlendPolicy.FIXED,
    )
    assert request.blend_policy is OptimizerBlendPolicy.FIXED


def test_optimizer_source_rejects_maximum_below_current() -> None:
    with pytest.raises(ValueError, match="below current"):
        OptimizerSource(
            SourceWaterProfile("Source", ()), Q_(2, "liter"), Q_(1, "liter")
        )


@pytest.mark.parametrize(
    "volume",
    [Q_(-1, "liter"), Q_(float("nan"), "liter"), Q_(float("inf"), "liter")],
)
def test_optimizer_source_rejects_invalid_current_volume(volume: object) -> None:
    with pytest.raises(ValueError, match="finite and nonnegative"):
        OptimizerSource(
            SourceWaterProfile("Source", ()),
            volume,  # type: ignore[arg-type]
            Q_(1, "liter"),
        )


def test_optimizer_source_accepts_zero_current_volume() -> None:
    source = OptimizerSource(
        SourceWaterProfile("Available source", ()), Q_(0, "liter"), Q_(1, "liter")
    )

    assert source.current_volume.magnitude == 0


def test_optimizer_source_rejects_wrong_volume_dimension() -> None:
    with pytest.raises(ValueError, match="convertible to volume"):
        OptimizerSource(SourceWaterProfile("Source", ()), Q_(1, "gram"), Q_(1, "liter"))


@pytest.mark.parametrize(
    "volume",
    [
        Q_(0, "liter"),
        Q_(-1, "liter"),
        Q_(float("nan"), "liter"),
        Q_(float("inf"), "liter"),
    ],
)
def test_optimizer_source_rejects_invalid_maximum_volume(volume: object) -> None:
    with pytest.raises(ValueError):
        OptimizerSource(
            SourceWaterProfile("Source", ()),
            Q_(0, "liter"),
            volume,  # type: ignore[arg-type]
        )


def test_optimizer_source_rejects_wrong_maximum_volume_dimension() -> None:
    with pytest.raises(ValueError, match="convertible to volume"):
        OptimizerSource(SourceWaterProfile("Source", ()), Q_(0, "liter"), Q_(1, "gram"))


def test_optimizer_request_rejects_duplicate_material_keys() -> None:
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, Q_(0.1, "gram")
    )
    constraint = OptimizerMaterialConstraint(material, Q_(10, "gram"))
    with pytest.raises(ValueError, match="duplicate material keys"):
        OptimizerRequest(
            Q_(1, "liter"),
            (_source(),),
            (constraint, constraint),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )


def test_optimizer_request_allows_sources_with_the_same_display_name() -> None:
    request = OptimizerRequest(
        Q_(2, "liter"),
        (_source("Well"), _source("Well")),
        (),
        SourceResolutionPolicy(False),
        OptimizerBlendPolicy.FIXED,
    )

    assert len(request.sources) == 2


def test_optimizer_request_rejects_no_sources() -> None:
    with pytest.raises(ValueError, match="at least one source"):
        OptimizerRequest(
            Q_(1, "liter"),
            (),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )


@pytest.mark.parametrize(
    "volume",
    [
        Q_(0, "liter"),
        Q_(-1, "liter"),
        Q_(float("nan"), "liter"),
        Q_(float("inf"), "liter"),
    ],
)
def test_optimizer_request_rejects_invalid_total_volume(volume: object) -> None:
    with pytest.raises(ValueError):
        OptimizerRequest(
            volume,  # type: ignore[arg-type]
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )


def test_optimizer_request_rejects_wrong_total_volume_dimension() -> None:
    with pytest.raises(ValueError, match="convertible to volume"):
        OptimizerRequest(
            Q_(1, "gram"),
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )


def test_fixed_blend_requires_current_volumes_to_sum_to_total() -> None:
    with pytest.raises(ValueError, match="must sum"):
        OptimizerRequest(
            Q_(100, "liter"),
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )


def test_fixed_blend_accepts_cross_unit_equivalent_volume_sum() -> None:
    request = OptimizerRequest(
        Q_(1000, "milliliter"),
        (_source(),),
        (),
        SourceResolutionPolicy(False),
        OptimizerBlendPolicy.FIXED,
    )

    assert request.total_volume == Q_(1000, "milliliter")


@pytest.mark.parametrize("supplied_liters", [0, 1e-15, 1.5e-12])
def test_fixed_blend_rejects_mismatched_small_volumes(supplied_liters: float) -> None:
    source = OptimizerSource(
        SourceWaterProfile("Source", ()), Q_(supplied_liters, "L"), Q_(2e-12, "L")
    )
    with pytest.raises(ValueError, match="must sum"):
        OptimizerRequest(
            Q_(1e-12, "L"),
            (source,),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )


def test_fixed_blend_compares_declared_total_before_float_rounding() -> None:
    with pytest.raises(ValueError, match="must sum"):
        OptimizerRequest(
            Q_(Decimal("1.00000000000000000001"), "L"),
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )


def test_fixed_blend_accepts_small_mixed_unit_volume_sum() -> None:
    profile = SourceWaterProfile("Source", ())
    sources = (
        OptimizerSource(profile, Q_(0.3, "pL"), Q_(1, "pL")),
        OptimizerSource(profile, Q_(700, "fL"), Q_(1, "pL")),
    )
    request = OptimizerRequest(
        Q_(1e-12, "L"),
        sources,
        (),
        SourceResolutionPolicy(False),
        OptimizerBlendPolicy.FIXED,
    )
    assert request.sources == sources


@pytest.mark.parametrize("invalid_policy", ["fixed", "totally_made_up_policy"])
def test_optimizer_request_rejects_non_enum_blend_policy(
    invalid_policy: object,
) -> None:
    with pytest.raises(TypeError, match="must be OptimizerBlendPolicy"):
        OptimizerRequest(
            Q_(1, "liter"),
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            invalid_policy,  # type: ignore[arg-type]
        )


def test_optimizer_request_rejects_non_policy_resolution_value() -> None:
    with pytest.raises(TypeError, match="must be SourceResolutionPolicy"):
        OptimizerRequest(
            Q_(1, "liter"),
            (_source(),),
            (),
            "midpoints",  # type: ignore[arg-type]
            OptimizerBlendPolicy.FIXED,
        )


def test_proportional_dilution_requires_explicit_zero_volume_diluent() -> None:
    with pytest.raises(ValueError, match="requires an explicit diluent"):
        OptimizerRequest(
            Q_(2, "liter"),
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.PROPORTIONAL_DILUTION,
        )

    diluent = OptimizerSource(
        SourceWaterProfile("Characterized RO", ()), Q_(0, "liter"), Q_(2, "liter")
    )
    request = OptimizerRequest(
        Q_(2, "liter"),
        (_source(),),
        (),
        SourceResolutionPolicy(False),
        OptimizerBlendPolicy.PROPORTIONAL_DILUTION,
        diluent_source=diluent,
    )

    assert request.diluent_source is diluent


def test_proportional_dilution_rejects_nonzero_current_diluent() -> None:
    with pytest.raises(ValueError, match="zero current volume"):
        OptimizerRequest(
            Q_(2, "liter"),
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.PROPORTIONAL_DILUTION,
            diluent_source=_source("RO"),
        )


def test_proportional_dilution_rejects_diluent_repeated_as_source() -> None:
    diluent = OptimizerSource(
        SourceWaterProfile("RO", ()), Q_(0, "liter"), Q_(2, "liter")
    )
    with pytest.raises(ValueError, match="cannot also be an ordinary source"):
        OptimizerRequest(
            Q_(2, "liter"),
            (_source(), diluent),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.PROPORTIONAL_DILUTION,
            diluent_source=diluent,
        )


def test_source_volume_policy_rejects_separate_diluent() -> None:
    diluent = OptimizerSource(
        SourceWaterProfile("RO", ()), Q_(0, "liter"), Q_(2, "liter")
    )
    with pytest.raises(ValueError, match="among ordinary sources"):
        OptimizerRequest(
            Q_(2, "liter"),
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.SOURCE_VOLUMES,
            diluent_source=diluent,
        )


@pytest.mark.parametrize(
    "blend_policy, message",
    [
        (OptimizerBlendPolicy.FIXED, "already a no-dilution request"),
        (OptimizerBlendPolicy.SOURCE_VOLUMES, "no separately identified diluent"),
    ],
)
def test_no_dilution_plan_request_requires_proportional_dilution_policy(
    blend_policy: OptimizerBlendPolicy,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        OptimizerRequest(
            Q_(1, "liter"),
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            blend_policy,
            request_no_dilution_plan=True,
        )


def test_optimizer_request_rejects_wrong_boundary_types() -> None:
    with pytest.raises(TypeError, match="target_profile"):
        OptimizerRequest(
            Q_(1, "liter"),
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
            target_profile="target",  # type: ignore[arg-type]
        )
    with pytest.raises(TypeError, match="no_dilution_plan"):
        OptimizerRequest(
            Q_(1, "liter"),
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
            request_no_dilution_plan=1,  # type: ignore[arg-type]
        )


def test_optimizer_request_rejects_wrong_collection_member_types() -> None:
    with pytest.raises(TypeError, match="only OptimizerSource"):
        OptimizerRequest(
            Q_(1, "liter"),
            ("source",),  # type: ignore[arg-type]
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )
    with pytest.raises(TypeError, match="only OptimizerMaterialConstraint"):
        OptimizerRequest(
            Q_(1, "liter"),
            (_source(),),
            ("gypsum",),  # type: ignore[arg-type]
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )


@pytest.mark.parametrize(
    "maximum",
    [
        Q_(0, "gram"),
        Q_(-1, "gram"),
        Q_(float("nan"), "gram"),
        Q_(float("inf"), "gram"),
    ],
)
def test_optimizer_material_constraint_requires_positive_finite_maximum(
    maximum: object,
) -> None:
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, Q_(0.1, "gram")
    )
    with pytest.raises(ValueError, match="finite and greater than zero"):
        OptimizerMaterialConstraint(
            material,
            maximum,  # type: ignore[arg-type]
        )


def test_optimizer_material_constraint_rejects_wrong_dimension() -> None:
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, Q_(0.1, "gram")
    )
    with pytest.raises(ValueError, match="convertible to mass"):
        OptimizerMaterialConstraint(material, Q_(1, "liter"))


def test_optimizer_material_constraint_requires_one_usable_increment() -> None:
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, Q_(0.1, "gram")
    )
    with pytest.raises(ValueError, match="at least one dose increment"):
        OptimizerMaterialConstraint(material, Q_(0.09, "gram"))


def test_optimizer_material_constraint_accepts_exact_mass_fraction() -> None:
    material = ExactMassFractionTreatmentMaterial(
        key="gypsum_80_percent",
        name="80 percent gypsum material",
        ingredient=GYPSUM,
        form=TreatmentMaterialForm.SOLID,
        active_mass_fraction=Q_(80, "percent"),
        dose_increment=Q_(0.1, "gram"),
    )

    constraint = OptimizerMaterialConstraint(material, Q_(1, "gram"))

    assert constraint.material is material


def test_optimizer_material_constraint_rejects_mass_dosed_solution() -> None:
    solution = ExactMassFractionTreatmentMaterial(
        key="calcium_chloride_stock",
        name="Calcium chloride stock",
        ingredient=CALCIUM_CHLORIDE_ANHYDROUS,
        form=TreatmentMaterialForm.AQUEOUS_SOLUTION,
        active_mass_fraction=Q_(33, "percent"),
        dose_increment=Q_(1, "gram"),
    )

    with pytest.raises(ValueError, match="calcium_chloride_stock.*solid"):
        OptimizerMaterialConstraint(solution, Q_(110, "gram"))


def test_optimizer_material_constraint_retains_sourced_use_limit() -> None:
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, Q_(0.1, "gram")
    )
    use_limit = _material_use_limit()

    constraint = OptimizerMaterialConstraint(
        material,
        Q_(0.2, "gram"),
        use_limit=use_limit,
    )

    assert constraint.use_limit is use_limit


def test_optimizer_material_constraint_rejects_wrong_use_limit_type() -> None:
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, Q_(0.1, "gram")
    )

    with pytest.raises(TypeError, match="TreatmentMaterialUseLimit"):
        OptimizerMaterialConstraint(
            material,
            Q_(0.2, "gram"),
            use_limit="limit",  # type: ignore[arg-type]
        )


def test_optimizer_material_constraint_rejects_limit_for_another_material() -> None:
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, Q_(0.1, "gram")
    )

    with pytest.raises(ValueError, match="constrained material key"):
        OptimizerMaterialConstraint(
            material,
            Q_(0.2, "gram"),
            use_limit=_material_use_limit(material_key="calcium_chloride"),
        )


def test_optimizer_request_accepts_maximum_at_sourced_use_limit() -> None:
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, Q_(0.1, "gram")
    )
    constraint = OptimizerMaterialConstraint(
        material,
        Q_(1000, "milligram"),
        use_limit=_material_use_limit(maximum=Q_(200, "milligram / liter")),
    )
    source = OptimizerSource(
        SourceWaterProfile("Source", ()),
        Q_(5, "liter"),
        Q_(5, "liter"),
    )

    request = OptimizerRequest(
        Q_(5, "liter"),
        (source,),
        (constraint,),
        SourceResolutionPolicy(False),
        OptimizerBlendPolicy.FIXED,
    )

    assert request.material_constraints[0].use_limit is constraint.use_limit


def test_use_limit_rejects_overflow_when_scaling_to_batch_volume() -> None:
    limit = _material_use_limit(maximum=Q_(1e300, "g/L"))
    volume = Q_(1e10, "L")
    source = OptimizerSource(SourceWaterProfile("Source", ()), volume, volume)
    material = ExactMassDosedTreatmentMaterial("gypsum", "Gypsum", GYPSUM, Q_(1, "g"))
    constraint = OptimizerMaterialConstraint(material, Q_(1, "g"), use_limit=limit)

    with pytest.raises(ValueError, match="scaled.*finite"):
        limit.maximum_measured_mass_for(volume)
    with pytest.raises(ValueError, match="scaled.*finite"):
        OptimizerRequest(
            volume,
            (source,),
            (constraint,),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )


def test_optimizer_request_accepts_maximum_below_sourced_use_limit() -> None:
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, Q_(0.1, "gram")
    )
    constraint = OptimizerMaterialConstraint(
        material,
        Q_(0.3, "gram"),
        use_limit=_material_use_limit(maximum=Q_(1.0, "gram / liter")),
    )

    request = OptimizerRequest(
        Q_(1, "liter"),
        (_source(),),
        (constraint,),
        SourceResolutionPolicy(False),
        OptimizerBlendPolicy.FIXED,
    )

    assert request.material_constraints[0].maximum_mass == Q_(0.3, "gram")
    assert request.material_constraints[0].use_limit is constraint.use_limit


@pytest.mark.parametrize("unit", ["g", "fg"])
@pytest.mark.parametrize("relative_excess", [0.0, 1e-13, 1e-9])
@pytest.mark.parametrize("increment_at_maximum", [False, True])
def test_optimizer_material_use_limit_boundary_tolerance(
    unit: str, relative_excess: float, increment_at_maximum: bool
) -> None:
    maximum = Q_(1 + relative_excess, unit)
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, maximum if increment_at_maximum else Q_(0.1, unit)
    )
    constraint = OptimizerMaterialConstraint(
        material, maximum, use_limit=_material_use_limit(maximum=Q_(1, f"{unit}/L"))
    )
    if relative_excess == 1e-9:
        message = (
            "permits no whole dose increment"
            if increment_at_maximum
            else "exceeds the selected practical use limit"
        )
        with pytest.raises(ValueError, match=message):
            OptimizerRequest(
                Q_(1, "L"),
                (_source(),),
                (constraint,),
                SourceResolutionPolicy(False),
                OptimizerBlendPolicy.FIXED,
            )
    else:
        request = OptimizerRequest(
            Q_(1, "L"),
            (_source(),),
            (constraint,),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )
        assert request.material_constraints == (constraint,)


@pytest.mark.parametrize(
    "blend_policy",
    (
        OptimizerBlendPolicy.FIXED,
        OptimizerBlendPolicy.PROPORTIONAL_DILUTION,
        OptimizerBlendPolicy.SOURCE_VOLUMES,
    ),
)
def test_optimizer_request_rejects_maximum_above_sourced_use_limit(
    blend_policy: OptimizerBlendPolicy,
) -> None:
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, Q_(0.1, "gram")
    )
    constraint = OptimizerMaterialConstraint(
        material,
        Q_(0.2, "gram"),
        use_limit=_material_use_limit(maximum=Q_(0.1, "gram / liter")),
    )
    diluent = None
    if blend_policy is OptimizerBlendPolicy.PROPORTIONAL_DILUTION:
        diluent = OptimizerSource(
            SourceWaterProfile("Diluent", ()),
            Q_(0, "liter"),
            Q_(1, "liter"),
        )

    with pytest.raises(ValueError, match="exceeds the selected practical use limit"):
        OptimizerRequest(
            Q_(1, "liter"),
            (_source(),),
            (constraint,),
            SourceResolutionPolicy(False),
            blend_policy,
            diluent_source=diluent,
        )


@pytest.mark.parametrize(
    ("increment", "rate", "unit"), [(0.1, 0.05, "g"), (1.0, 0.001, "pg")]
)
def test_optimizer_request_rejects_use_limit_below_one_dose_increment(
    increment: float, rate: float, unit: str
) -> None:
    material = ExactMassDosedTreatmentMaterial(
        "gypsum", "Gypsum", GYPSUM, Q_(increment, unit)
    )
    constraint = OptimizerMaterialConstraint(
        material,
        Q_(increment, unit),
        use_limit=_material_use_limit(maximum=Q_(rate, f"{unit}/L")),
    )

    with pytest.raises(ValueError, match="permits no whole dose increment"):
        OptimizerRequest(
            Q_(1, "liter"),
            (_source(),),
            (constraint,),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.FIXED,
        )


def test_optimizer_material_constraint_rejects_ranged_mass_fraction() -> None:
    material = RangedMassFractionTreatmentMaterial(
        key="ranged_gypsum",
        name="Ranged gypsum material",
        ingredient=GYPSUM,
        form=TreatmentMaterialForm.SOLID,
        minimum_active_mass_fraction=Q_(77, "percent"),
        maximum_active_mass_fraction=Q_(80, "percent"),
        dose_increment=Q_(0.1, "gram"),
    )

    with pytest.raises(TypeError, match="exact-composition mass-dosed material"):
        OptimizerMaterialConstraint(
            material,  # type: ignore[arg-type]
            Q_(1, "gram"),
        )


def test_optimizer_material_constraint_rejects_volume_dosed_solution() -> None:
    material = ExactVolumeDosedSolutionTreatmentMaterial(
        key="calcium_chloride_solution",
        name="Exact calcium chloride solution",
        ingredient=CALCIUM_CHLORIDE_ANHYDROUS,
        active_mass_fraction=Q_(32.5, "percent"),
        density=Q_(1.2, "gram / milliliter"),
        density_reference_temperature=Q_(20, "degree_Celsius"),
        dose_increment=Q_(1, "milliliter"),
    )

    with pytest.raises(TypeError, match="exact-composition mass-dosed material"):
        OptimizerMaterialConstraint(
            material,  # type: ignore[arg-type]
            Q_(10, "gram"),
        )


def test_optimizer_constraint_rejects_mass_per_volume_solution() -> None:
    material = ExactMassPerVolumeDosedSolutionTreatmentMaterial(
        key="calcium_chloride_mass_per_volume_solution",
        name="100 g/L calcium chloride solution",
        ingredient=CALCIUM_CHLORIDE_ANHYDROUS,
        active_mass_concentration=Q_(100, "gram / liter"),
        concentration_reference_temperature=Q_(20, "degree_Celsius"),
        dose_increment=Q_(1, "milliliter"),
    )

    with pytest.raises(TypeError, match="exact-composition mass-dosed material"):
        OptimizerMaterialConstraint(
            material,  # type: ignore[arg-type]
            Q_(10, "gram"),
        )


def test_optimizer_request_rejects_wrong_diluent_type() -> None:
    with pytest.raises(TypeError, match="diluent_source"):
        OptimizerRequest(
            Q_(2, "liter"),
            (_source(),),
            (),
            SourceResolutionPolicy(False),
            OptimizerBlendPolicy.PROPORTIONAL_DILUTION,
            diluent_source="RO",  # type: ignore[arg-type]
        )


def test_optimizer_outcome_dimensions_remain_separate() -> None:
    assert OptimizerInputSupportStatus.UNSUPPORTED.value == "unsupported"
    assert OptimizerFeasibilityStatus.INFEASIBLE.value == "infeasible"
    assert OptimizerTargetFitStatus.OUTSIDE_TARGET.value == "outside_target"
    assert OptimizerPracticalityStatus.IMPRACTICAL.value == "impractical"
