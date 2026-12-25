module

public import Common
public import Mathlib.MeasureTheory.Integral.Average
public import Mathlib.MeasureTheory.Function.ConditionalExpectation.Real

/-!
# Zawadowski, Andor and Kertész (2006) after the sample: how much of a crash has to come back, and what a better choice could do

The first theorem says how much of a fall must come back to pay for two trades; the article found that a quarter of it came back on Nasdaq. Buying the
average crash lost money. Could somebody who chooses among the crashes still win? The second theorem says exactly when: if there is a kind of crash,
recognisable at the moment of the purchase, in which the expected rise exceeds the expected cost. The third says that waiting for larger falls is no
such choice when nothing comes back. The fourth inserts our averages.

`P` picks one crash. That the expected rise is the same part of every fall is an assumption of `no_filter_helps`, not something that the data show:
the price rose in the most traded contracts and fell in the others. The measured numbers are averages with an error; before costs the late buyer's
loss may be chance, and so may be the gain in the most traded contracts.
-/

@[expose] public section

open MeasureTheory

namespace IntradayCrashOutcome

variable {Ω : Type*} {everything : MeasurableSpace Ω} {P : Measure Ω}

/-- **The part that is needed.** Buying pays on average exactly when the part of the average fall that comes back is larger than the average cost
divided by the average fall. The part may differ from crash to crash, and larger falls may cost more. -/
theorem pays_iff_enough_comes_back [IsProbabilityMeasure P] {fall later cost : Ω → ℝ} (hl : Integrable later P) (hc : Integrable cost P)
    (falls : 0 < ∫ ω, fall ω ∂P) :
    0 < ∫ ω, (later ω - cost ω) ∂P ↔ (∫ ω, cost ω ∂P) / ∫ ω, fall ω ∂P < (∫ ω, later ω ∂P) / ∫ ω, fall ω ∂P := by
  rw [integral_sub hl hc, div_lt_div_iff_of_pos_right falls, sub_pos]

/-- Over the crashes that a filter picks, the average is the integral divided by the frequency of these crashes, so both have the same sign. -/
theorem average_pos_iff [IsProbabilityMeasure P] {filter : Set Ω} (happens : P filter ≠ 0) (gain : Ω → ℝ) :
    0 < ⨍ ω in filter, gain ω ∂P ↔ 0 < ∫ ω in filter, gain ω ∂P := by
  rw [setAverage_eq, smul_eq_mul]
  exact mul_pos_iff_of_pos_left (inv_pos.2 (ENNReal.toReal_pos happens (measure_ne_top P filter)))

/-- **When a better choice of crashes would pay.** `known` is what the buyer knows when they buy, and a filter is any choice made from it. Some filter
earns more than it costs on average exactly when, with a probability above zero, the buyer can recognise a crash whose expected rise exceeds the
expected cost. Nothing is assumed about falls, rises and costs except that their means are finite. So a loss over all crashes does not close the case
(example below). The theorem does not say how to find such crashes, nor whether a group that did well by chance is one. -/
theorem some_filter_pays_iff [IsProbabilityMeasure P] {known : MeasurableSpace Ω} (earlier : known ≤ everything) {later cost : Ω → ℝ}
    (hl : Integrable later P) (hc : Integrable cost P) :
    (∃ filter, MeasurableSet[known] filter ∧ P filter ≠ 0 ∧ 0 < ⨍ ω in filter, (later ω - cost ω) ∂P)
      ↔ 0 < P {ω | P[cost | known] ω < P[later | known] ω} := by
  have seen : ∀ filter, MeasurableSet[known] filter →
      ∫ ω in filter, (later ω - cost ω) ∂P = ∫ ω in filter, (P[later | known] ω - P[cost | known] ω) ∂P := fun filter chosen => by
    rw [integral_sub hl.integrableOn hc.integrableOn, integral_sub integrable_condExp.integrableOn integrable_condExp.integrableOn,
      setIntegral_condExp earlier hl chosen, setIntegral_condExp earlier hc chosen]
  constructor
  · rintro ⟨filter, chosen, happens, pays⟩
    rw [average_pos_iff happens, seen filter chosen] at pays
    by_contra never
    have never : ∀ᵐ ω ∂P, P[later | known] ω ≤ P[cost | known] ω := by
      rw [ae_iff]; simpa using never
    refine pays.not_ge (integral_nonpos_of_ae (ae_restrict_of_ae ?_))
    filter_upwards [never] with ω h
    exact sub_nonpos.2 h
  · intro happens
    have chosen : MeasurableSet[known] {ω | P[cost | known] ω < P[later | known] ω} :=
      stronglyMeasurable_condExp.measurableSet_lt stronglyMeasurable_condExp
    refine ⟨_, chosen, happens.ne', ?_⟩
    rw [average_pos_iff happens.ne', seen _ chosen, setIntegral_pos_iff_support_of_nonneg_ae
      ((ae_restrict_iff' (earlier _ chosen)).2 (ae_of_all _ fun ω h => (sub_pos.2 h).le))
      (integrable_condExp.sub integrable_condExp).integrableOn]
    refine happens.trans_le (measure_mono fun ω h => ⟨(sub_pos.2 h).ne', h⟩)

/-- All crashes together can lose while a choice among them pays: two kinds of crash are equally frequent and the buyer can tell them apart. After
the first the price rises by 2, after the second it falls by 4, and trading costs 1. Buying both loses 2 on average, buying the first gains 1. -/
example : ∃ (P : Measure Bool) (later cost : Bool → ℝ), IsProbabilityMeasure P ∧ Integrable later P ∧ Integrable cost P ∧
    ∫ kind, (later kind - cost kind) ∂P < 0 ∧ P {true} ≠ 0 ∧ 0 < ⨍ kind in {true}, (later kind - cost kind) ∂P := by
  let P : Measure Bool := (2 : ENNReal)⁻¹ • Measure.dirac true + (2 : ENNReal)⁻¹ • Measure.dirac false
  have whole : IsProbabilityMeasure P := ⟨by simp [P, ENNReal.inv_two_add_inv_two]⟩
  have half : P {true} = 2⁻¹ := by simp [P]
  have other : P {false} = 2⁻¹ := by simp [P]
  refine ⟨P, fun kind => if kind then 2 else -4, fun _ => 1, whole, .of_finite, .of_finite, ?_, by simp [half], ?_⟩
  · rw [integral_fintype .of_finite]
    norm_num [Measure.real, half, other]
  · rw [average_pos_iff (by simp [half]), integral_singleton]
    norm_num [Measure.real, half]

/-- **No filter helps when nothing comes back.** If the rise expected at the moment of the purchase is a fixed part of the fall and that part is not
above zero, every choice of falls from what is known then loses on average, however large the falls it waits for, provided trading them costs
anything. And a choice with a larger average fall and an average cost that is not lower keeps no more than one with a smaller fall. The example in
`IntradayCrash.lean` satisfies the assumptions with any part. -/
theorem no_filter_helps [IsProbabilityMeasure P] {known : MeasurableSpace Ω} (earlier : known ≤ everything) {fall later cost : Ω → ℝ}
    {share : ℝ} (hl : Integrable later P) (hc : Integrable cost P)
    (linear : P[later | known] =ᵐ[P] fun ω => share * fall ω) (nothing : share ≤ 0) :
    (∀ filter, MeasurableSet[known] filter → (∀ ω ∈ filter, 0 ≤ fall ω) → 0 < ⨍ ω in filter, cost ω ∂P →
        ⨍ ω in filter, (later ω - cost ω) ∂P < 0)
      ∧ ∀ small large, MeasurableSet[known] small → MeasurableSet[known] large →
        ⨍ ω in small, fall ω ∂P ≤ ⨍ ω in large, fall ω ∂P → ⨍ ω in small, cost ω ∂P ≤ ⨍ ω in large, cost ω ∂P →
        ⨍ ω in large, (later ω - cost ω) ∂P ≤ ⨍ ω in small, (later ω - cost ω) ∂P := by
  have kept : ∀ filter, MeasurableSet[known] filter →
      ⨍ ω in filter, (later ω - cost ω) ∂P = share * ⨍ ω in filter, fall ω ∂P - ⨍ ω in filter, cost ω ∂P := fun filter chosen => by
    have total : ∫ ω in filter, later ω ∂P = share * ∫ ω in filter, fall ω ∂P := by
      rw [← setIntegral_condExp earlier hl chosen, ← integral_const_mul]
      exact integral_congr_ae (ae_restrict_of_ae linear)
    rw [setAverage_eq, setAverage_eq, setAverage_eq, integral_sub hl.integrableOn hc.integrableOn, total]
    simp only [smul_eq_mul]
    ring
  refine ⟨fun filter chosen falls costly => ?_, fun small large hs hg larger dearer => ?_⟩
  · have fell : 0 ≤ ⨍ ω in filter, fall ω ∂P := by
      rw [setAverage_eq]
      exact smul_nonneg (inv_nonneg.2 measureReal_nonneg) (setIntegral_nonneg (earlier _ chosen) falls)
    rw [kept filter chosen]
    linarith [mul_nonpos_of_nonpos_of_nonneg nothing fell]
  · rw [kept small hs, kept large hg]
    linarith [mul_le_mul_of_nonpos_left larger nothing]

/-- Average fall of the crashes from 2021 to November 2026, in percent. It is an average over crashes, while what came back and what was left are
averages over days, so the parts below are approximate. -/
-- measured: together[Events that count = an hour apart, as in the paper][Fall %]
noncomputable def averageFall : ℝ := 8.01862
/-- What the price gave back to a buyer who came within five minutes, an hour later. -/
-- measured: late_buyer.after_sample.estimate
noncomputable def cameBack : ℝ := -0.0695443
/-- What this buyer kept after the costs of both trades; the difference to `cameBack` is the cost. -/
-- measured: late_buyer.after_sample.net.estimate
noncomputable def left : ℝ := -0.379131
/-- The same three numbers for contracts traded for more than 250 million dollars a day in the 60 days before the crash, which a buyer knows. -/
-- measured: liquidity[Traded a day, dollars = above 250 million][Fall %]
noncomputable def topFall : ℝ := 7.62977
-- measured: liquidity[Traded a day, dollars = above 250 million][Late buyer %]
noncomputable def topCameBack : ℝ := 0.449259
-- measured: liquidity[Traded a day, dollars = above 250 million][After costs %]
noncomputable def topLeft : ℝ := 0.265082

/-- **On which side we stood.** If the averages of all crashes are the measured ones, a rebound of about a twenty-fifth of the fall would have paid
for both trades, and less than nothing came back. If those of the most traded contracts are the measured ones, less than a fortieth was needed and
more than a twentieth came back: then this group is a filter that pays. But its gain has a t-value of 1.2 and it is the best of three groups, so the
condition of the second theorem is not shown to hold. -/
theorem a_twenty_fifth_was_needed [IsProbabilityMeasure P] {fall later cost : Ω → ℝ} (hl : Integrable later P) (hc : Integrable cost P) :
    (∫ ω, fall ω ∂P = averageFall → ∫ ω, later ω ∂P = cameBack → ∫ ω, (later ω - cost ω) ∂P = left →
        0.038 < (∫ ω, cost ω ∂P) / ∫ ω, fall ω ∂P ∧ (∫ ω, cost ω ∂P) / ∫ ω, fall ω ∂P < 0.039
          ∧ (∫ ω, later ω ∂P) / ∫ ω, fall ω ∂P < 0)
      ∧ (∫ ω, fall ω ∂P = topFall → ∫ ω, later ω ∂P = topCameBack → ∫ ω, (later ω - cost ω) ∂P = topLeft →
        (∫ ω, cost ω ∂P) / ∫ ω, fall ω ∂P < 1 / 40 ∧ 1 / 20 < (∫ ω, later ω ∂P) / ∫ ω, fall ω ∂P) := by
  rw [integral_sub hl hc]
  constructor <;> intro fell back kept <;> rw [back] at kept
  · have paid : ∫ ω, cost ω ∂P = cameBack - left := by linarith
    rw [paid, fell, back]
    refine ⟨?_, ?_, ?_⟩ <;> norm_num [cameBack, left, averageFall]
  · have paid : ∫ ω, cost ω ∂P = topCameBack - topLeft := by linarith
    rw [paid, fell, back]
    refine ⟨?_, ?_⟩ <;> norm_num [topCameBack, topLeft, topFall]

end IntradayCrashOutcome
