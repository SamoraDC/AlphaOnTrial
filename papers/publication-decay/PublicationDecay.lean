module

public import Common

/-!
# McLean and Pontiff (2016): two reasons for a fall after publication

Their regression separates the months between the end of a sample and its publication from the
months after publication. These theorems say what each part can and cannot measure.
-/

@[expose] public section

open MeasureTheory

namespace PublicationDecay

/-- The average return of the published signals in their own samples: true effect plus luck,
over the pairs whose sum passed the bar for publication. -/
noncomputable def averageInSample (effects noise : Measure ℝ) (bar : ℝ) : ℝ :=
  (∫ x in {x : ℝ × ℝ | bar < x.1 + x.2}, (x.1 + x.2) ∂(effects.prod noise))
    / (effects.prod noise).real {x : ℝ × ℝ | bar < x.1 + x.2}

/-- The average true effect of the same signals: what later data show if nothing changes. -/
noncomputable def averageLater (effects noise : Measure ℝ) (bar : ℝ) : ℝ :=
  (∫ x in {x : ℝ × ℝ | bar < x.1 + x.2}, x.1 ∂(effects.prod noise))
    / (effects.prod noise).real {x : ℝ × ℝ | bar < x.1 + x.2}

/-- Selection alone makes the average signal fall after its sample, with no trader involved. -/
theorem selection_alone_lowers_later_returns (effects noise : Measure ℝ) [IsProbabilityMeasure effects]
    [IsProbabilityMeasure noise] (effects_integrable : Integrable (fun t => t) effects)
    (noise_integrable : Integrable (fun e => e) noise) (centred : ∫ e, e ∂noise = 0) (bar : ℝ) :
    averageLater effects noise bar ≤ averageInSample effects noise bar :=
  div_le_div_of_nonneg_right
    (Common.published_estimates_overstate effects noise effects_integrable noise_integrable centred bar)
    measureReal_nonneg

/-- The paper's bound. In sample a signal earns `effect + luck`; before publication
`effect - early`, where `early ≥ 0` is what traders who knew the draft took away; after
publication `effect - early - learned`. If luck is not negative on average, the first fall is at
least the luck, so it bounds the statistical part from above, and the extra fall after
publication contains no luck at all: it is exactly what was learned from the paper. -/
theorem first_fall_bounds_the_bias (effect luck early learned : ℝ) (known : 0 ≤ early) :
    let inSample := effect + luck
    let beforePublication := effect - early
    let afterPublication := effect - early - learned
    luck ≤ inSample - beforePublication ∧ beforePublication - afterPublication = learned := by
  constructor
  · linarith
  · ring

end PublicationDecay
