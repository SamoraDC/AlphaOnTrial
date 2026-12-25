module

public import Common
public import CurrencyCarry

/-!
# Lustig, Roussanov and Verdelhan (2011) after the sample: a smaller gap, and less of it kept

The carry trade collects an interest gap, gives a part of it back through exchange rates and pays the difference between buying and selling prices.
The textbook rule says that everything is given back. In the model of the paper the part that is kept has a meaning: between two equally volatile
countries it is the investor's own exposure to the world shock, divided by the middle of the exposures of the two countries. If the variances of
all shocks fall by the same factor, the gap shrinks and this part does not. After publication both were smaller, so such a calm alone does not
explain it; but the change of the part kept is no larger than what luck would bring. Why less was kept is not proved.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset CurrencyCarry

namespace CurrencyCarryOutcome

variable {Ω Country : Type*} [MeasurableSpace Ω] [Fintype Country] [DecidableEq Country] {P : Measure Ω}

/-- Interest that the trader collects: the average rate of the currencies they lend less that of the currencies they borrow. -/
noncomputable def interestGap (E : Economy Country) (S : Shocks P Country) (high low : Finset Country) : ℝ :=
  average high (E.rate S) - average low (E.rate S)

/-- What the trader expects to earn before costs, in ordinary returns: the premium of the mechanism, `carry_premium`. -/
noncomputable def expectedReturn (E : Economy Country) (S : Shocks P Country) (home : Country) (high low : Finset Country) : ℝ :=
  average high (E.premium S home) - average low (E.premium S home)

/-- **What the part kept is, and when it is enough.** Borrow in `low`, lend in `high`. The two countries are equally volatile now, so that their
rates differ only because of their lasting loadings on world risk. Then the part of the gap that the investor keeps on average is their own
exposure to the world shock divided by the middle of the exposures of the two countries. Without exposure of their own they keep nothing, which is
the textbook rule. The trade pays on average exactly when this part exceeds the cost as a part of the gap. -/
theorem pays_iff_exposed_enough (E : Economy Country) (S : Shocks P Country) {home high low : Country} (foreign_high : high ≠ home)
    (foreign_low : low ≠ home) (same_state : E.z high = E.z low) (gap : E.rate S low < E.rate S high) (cost : ℝ) :
    let kept := E.worldRisk home / ((E.worldRisk low + E.worldRisk high) / 2)
    E.premium S home high - E.premium S home low = kept * (E.rate S high - E.rate S low)
      ∧ (0 < E.premium S home high - E.premium S home low - cost ↔ cost / (E.rate S high - E.rate S low) < kept) := by
  intro kept
  have gap_eq : E.rate S high - E.rate S low = (E.worldRisk low ^ 2 - E.worldRisk high ^ 2) / 2 := by
    rw [rate_eq, rate_eq, E.worldRisk_sq, E.worldRisk_sq, same_state]
    ring
  have positive := sub_pos.mpr gap
  have exposed : 0 < E.worldRisk low + E.worldRisk high := by
    have low_nonneg : 0 ≤ E.worldRisk low := Real.sqrt_nonneg _
    have high_nonneg : 0 ≤ E.worldRisk high := Real.sqrt_nonneg _
    rw [gap_eq] at positive
    nlinarith
  have equal : E.premium S home high - E.premium S home low = kept * (E.rate S high - E.rate S low) := by
    rw [premium_eq E S foreign_high, premium_eq E S foreign_low, gap_eq]
    simp only [kept]
    field_simp
    ring
  refine ⟨equal, ?_⟩
  rw [equal, div_lt_iff₀ positive, sub_pos]

/-- The same economy in another mood: every volatility state, `zʷ` and all `zⁱ`, is `factor` times what it was. The states enter the discount
factors under a root, so it is the variance of every shock that changes by `factor`, not its standard deviation. -/
noncomputable def mood (E : Economy Country) {factor : ℝ} (positive : 0 < factor) : Economy Country where
  alpha := E.alpha
  chi := E.chi
  gamma := E.gamma
  kappa := E.kappa
  delta := E.delta
  z i := factor * E.z i
  zWorld := factor * E.zWorld
  gamma_nonneg := E.gamma_nonneg
  kappa_nonneg := E.kappa_nonneg
  delta_nonneg := E.delta_nonneg
  z_nonneg i := mul_nonneg positive.le (E.z_nonneg i)
  zWorld_nonneg := mul_nonneg positive.le E.zWorld_nonneg

/-- **What calm does.** If the variance of every shock becomes `factor` times what it was, the interest gap and the expected return do too. The part
of the gap that is kept stays the same. This holds for groups of any size, for all parameters and whatever the states of the countries are. -/
theorem calm_leaves_the_part_kept (E : Economy Country) (S : Shocks P Country) {factor : ℝ} (positive : 0 < factor) {home : Country}
    {high low : Finset Country} (some_high : high.Nonempty) (some_low : low.Nonempty) (foreign_high : home ∉ high) (foreign_low : home ∉ low) :
    interestGap (mood E positive) S high low = factor * interestGap E S high low
      ∧ expectedReturn (mood E positive) S home high low = factor * expectedReturn E S home high low
      ∧ expectedReturn (mood E positive) S home high low / interestGap (mood E positive) S high low
        = expectedReturn E S home high low / interestGap E S high low := by
  have risk (i : Country) : (mood E positive).worldRisk i = √factor * E.worldRisk i := by
    rw [Economy.worldRisk, Economy.worldRisk, ← Real.sqrt_mul positive.le]
    congr 1
    simp only [mood]
    ring
  have risks (b : Finset Country) : average b (mood E positive).worldRisk = √factor * average b E.worldRisk := by
    simp only [CurrencyCarry.average, risk, ← mul_sum, mul_div_assoc]
  have rates {b : Finset Country} (some : b.Nonempty) :
      average b ((mood E positive).rate S) = factor * average b (E.rate S) + (1 - factor) * E.alpha := by
    have n : (#b : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr some.card_ne_zero
    have one (i : Country) : (mood E positive).rate S i = factor * E.rate S i + (1 - factor) * E.alpha := by
      rw [rate_eq, rate_eq]
      simp only [mood]
      ring
    simp only [CurrencyCarry.average, one, sum_add_distrib, ← mul_sum, sum_const, nsmul_eq_mul]
    field_simp
  have gap : interestGap (mood E positive) S high low = factor * interestGap E S high low := by
    rw [interestGap, interestGap, rates some_high, rates some_low]
    ring
  have earned : expectedReturn (mood E positive) S home high low = factor * expectedReturn E S home high low := by
    rw [expectedReturn, expectedReturn, carry_premium _ S some_high some_low foreign_high foreign_low,
      carry_premium _ S some_high some_low foreign_high foreign_low, risks, risks, risk]
    linear_combination E.worldRisk home * (average low E.worldRisk - average high E.worldRisk) * Real.mul_self_sqrt positive.le
  exact ⟨gap, earned, by rw [gap, earned, mul_div_mul_left _ _ positive.ne']⟩

-- measured: sources_of_return[Months = 1983-12 to 2009-12][Interest gap %]
noncomputable def gapBefore : ℝ := 11.9972
-- measured: sources_of_return[Months = 1983-12 to 2009-12][Before costs %]
noncomputable def returnBefore : ℝ := 9.03957
-- measured: sources_of_return[Months = 2011-12 to 2020-04][Interest gap %]
noncomputable def gapAfter : ℝ := 6.77981
-- measured: sources_of_return[Months = 2011-12 to 2020-04][Before costs %]
noncomputable def returnAfter : ℝ := 2.47946
-- measured: sources_of_return[Months = 2011-12 to 2020-04][Bid-ask spreads %]
noncomputable def costAfter : ℝ := 1.51387

/-- **Calm alone does not explain the fall.** From publication to April 2020 the trader kept less than 37% of the gap instead of more than 75%, and
their costs took more than 22%. Take any economy of the paper in which the gap and the expected return are the averages of the sample, and calm it
until the gap is the later one. The trade should then still earn more than 5.1% a year before costs. It earned 2.48%. -/
theorem less_was_kept :
    0.75 < returnBefore / gapBefore ∧ returnAfter / gapAfter < 0.37 ∧ 0.22 < costAfter / gapAfter
      ∧ ∀ (E : Economy Country) (S : Shocks P Country) {factor : ℝ} (positive : 0 < factor) {home : Country} {high low : Finset Country},
        high.Nonempty → low.Nonempty → home ∉ high → home ∉ low
        → interestGap E S high low = gapBefore → expectedReturn E S home high low = returnBefore
        → interestGap (mood E positive) S high low = gapAfter
        → 5.1 < expectedReturn (mood E positive) S home high low ∧ 2 * returnAfter < expectedReturn (mood E positive) S home high low := by
  refine ⟨by norm_num [returnBefore, gapBefore], by norm_num [returnAfter, gapAfter], by norm_num [costAfter, gapAfter], ?_⟩
  intro E S factor positive home high low some_high some_low foreign_high foreign_low gap earned later
  obtain ⟨gap', earned', -⟩ := calm_leaves_the_part_kept E S positive some_high some_low foreign_high foreign_low
  rw [later, gap] at gap'
  rw [earned', earned]
  norm_num [gapAfter, gapBefore, returnBefore, returnAfter] at gap' ⊢
  constructor <;> linarith

-- measured: interest_kept.in_sample.estimate
/-- The part of the gap that was kept, in percent and in logs as in Table I, and its standard error. -/
noncomputable def keptBefore : ℝ := 70.7511
-- measured: interest_kept.in_sample.std_error
noncomputable def errorBefore : ℝ := 14.9062
-- measured: interest_kept.after_publication.estimate
noncomputable def keptAfter : ℝ := 30.416
-- measured: interest_kept.after_publication.std_error
noncomputable def errorAfter : ℝ := 40.0494

/-- **Luck is enough.** Suppose that nothing changed: two independent estimates of the same part kept, with the standard errors that we
measured. Their squared distance is then on average larger than the one we found. So the fall of the part kept proves no change, and
it does not disprove one. -/
theorem luck_is_enough {before after : Ω → ℝ} (before_sq : MemLp before 2 P) (after_sq : MemLp after 2 P) [IsProbabilityMeasure P]
    (independent : IndepFun before after P) (nothing_changed : ∫ ω, before ω ∂P = ∫ ω, after ω ∂P)
    (noise_before : Var[before; P] = errorBefore ^ 2) (noise_after : Var[after; P] = errorAfter ^ 2) :
    (keptBefore - keptAfter) ^ 2 < ∫ ω, (before ω - after ω) ^ 2 ∂P := by
  have distance := variance_eq_sub (before_sq.sub after_sq)
  have mean : ∫ ω, (before - after) ω ∂P = 0 := by
    simp only [Pi.sub_apply]
    rw [integral_sub (before_sq.integrable one_le_two) (after_sq.integrable one_le_two), nothing_changed, sub_self]
  have square : ∫ ω, (before ω - after ω) ^ 2 ∂P = errorBefore ^ 2 + errorAfter ^ 2 := by
    rw [variance_sub before_sq after_sq, independent.covariance_eq_zero before_sq after_sq, noise_before, noise_after, mean] at distance
    simpa using distance.symm
  rw [square]
  norm_num [keptBefore, keptAfter, errorBefore, errorAfter]

/-- The assumptions of the first three theorems can hold together: for every gap above zero and every part of it, those of the sample
among them, there is an economy with two equally volatile countries in which just this part is kept. -/
example {gap kept : ℝ} (gap_pos : 0 < gap) (kept_nonneg : 0 ≤ kept) : ∃ E : Economy (Fin 3), E.z 2 = E.z 1
    ∧ interestGap E (someShocks _) {2} {1} = gap ∧ expectedReturn E (someShocks _) 0 {2} {1} = kept * gap := by
  refine ⟨⟨0, 0, 1, 0, ![kept ^ 2 * gap / 2, 2 * gap, 0], fun _ => 1, 1, by simp, by simp, ?_, by simp, by simp⟩, rfl, ?_, ?_⟩
  · intro i; fin_cases i <;> simp <;> positivity
  · simp only [interestGap, CurrencyCarry.average, sum_singleton, card_singleton, rate_eq]
    simp
  · rw [expectedReturn, carry_premium _ _ (by simp) (by simp) (by simp) (by simp)]
    simp only [CurrencyCarry.average, sum_singleton, card_singleton, Economy.worldRisk]
    simp only [Matrix.cons_val, mul_one, add_zero, Real.sqrt_zero, Nat.cast_one, div_one, sub_zero]
    rw [← Real.sqrt_mul (by positivity), show kept ^ 2 * gap / 2 * (2 * gap) = (kept * gap) ^ 2 by ring,
      Real.sqrt_sq (by positivity)]

end CurrencyCarryOutcome
