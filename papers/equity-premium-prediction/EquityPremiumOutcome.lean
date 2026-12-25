module

public import Common

/-!
# Welch and Goyal (2008) after the sample: what a market timer must earn back

A timer holds the share `w` of their money in stocks, high when they expect much and low when they expect little. A patient investor always holds the
same share. Stocks earn a reward on average, so a timer who holds fewer of them gives up a part of it. Only a covariance between the timer's share and
the return that follows can earn it back.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory

namespace EquityPremiumOutcome

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P]

/-- What the timer earns above the patient investor: their skill, less the reward for the stocks that they did not hold. -/
theorem timer_against_patient {w r : Ω → ℝ} (hw : MemLp w 2 P) (hr : MemLp r 2 P) (steady : ℝ) :
    ∫ ω, (w ω - steady) * r ω ∂P = cov[w, r; P] - (steady - ∫ ω, w ω ∂P) * ∫ ω, r ω ∂P := by
  have both : Integrable (fun ω => w ω * r ω) P := hw.integrable_mul hr
  have one : Integrable r P := hr.integrable (by norm_num)
  have split : ∫ ω, (w ω - steady) * r ω ∂P = ∫ ω, w ω * r ω ∂P - steady * ∫ ω, r ω ∂P := by
    rw [← integral_const_mul, ← integral_sub both (one.const_mul steady)]
    exact integral_congr_ae (.of_forall fun ω => by ring)
  rw [split, covariance_eq_sub hw hr]
  simp only [Pi.mul_apply]
  ring

/-- The timer earns more exactly when their skill exceeds the reward that they gave up. -/
theorem timing_pays_iff {w r : Ω → ℝ} (hw : MemLp w 2 P) (hr : MemLp r 2 P) (steady : ℝ) :
    0 < ∫ ω, (w ω - steady) * r ω ∂P ↔ (steady - ∫ ω, w ω ∂P) * ∫ ω, r ω ∂P < cov[w, r; P] := by
  rw [timer_against_patient hw hr, sub_pos]

-- measured: timer_loss.after_sample.details.return_given_up
/-- Return per month that the timer of the dividend-price ratio gave up since 2006, with their skill already counted, in percent. -/
noncomputable def givenUp : ℝ := 0.505289
-- measured: timer_loss.after_sample.details.worth_of_lower_risk
/-- What the timer's lower risk was worth to an investor like the one of the paper, in percent per month. -/
noncomputable def lowerRisk : ℝ := 0.284531

/-- The timer's skill fell short of the reward given up by half a percent a month, and their lower risk made up for little more than half of that. -/
theorem lower_risk_did_not_make_it_good : lowerRisk < 0.57 * givenUp ∧ 0.22 < givenUp - lowerRisk := by
  constructor <;> norm_num [givenUp, lowerRisk]

end EquityPremiumOutcome
