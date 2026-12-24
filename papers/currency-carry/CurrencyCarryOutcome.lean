module

public import Common

/-!
# Lustig, Roussanov and Verdelhan (2011) after the sample: a smaller gap, and less of it kept

The carry trade collects an interest gap, gives a part of it back through exchange rates and pays the difference between
buying and selling prices. The textbook rule says that everything is given back.
-/

@[expose] public section

namespace CurrencyCarryOutcome

/-- A trader who keeps the part `kept` of the gap earns money exactly when this part exceeds the cost as a part of the gap.
Under uncovered interest parity `kept` is zero, and he loses the cost. -/
theorem pays_iff_enough_is_kept {gap kept cost : ℝ} (positive : 0 < gap) : 0 < kept * gap - cost ↔ cost / gap < kept := by
  rw [div_lt_iff₀ positive]
  constructor <;> intro h <;> linarith

/-- A fall of the return before costs is the smaller gap at the old part kept, plus the smaller part of the new gap. -/
theorem fall_has_two_parts (gap₀ gap₁ kept₀ kept₁ : ℝ) :
    kept₀ * gap₀ - kept₁ * gap₁ = kept₀ * (gap₀ - gap₁) + (kept₀ - kept₁) * gap₁ := by ring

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
/-- The part of the gap that was left before costs. -/
noncomputable def keptBefore : ℝ := returnBefore / gapBefore
noncomputable def keptAfter : ℝ := returnAfter / gapAfter

/-- From publication to April 2020 the trader kept 37% of the gap instead of 75%. He needed 22% to pay his costs. -/
theorem less_was_kept : 0.75 < keptBefore ∧ keptAfter < 0.37 ∧ costAfter / gapAfter < 0.23 ∧ costAfter / gapAfter < keptAfter := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> norm_num [keptBefore, keptAfter, returnBefore, returnAfter, gapBefore, gapAfter, costAfter]

/-- About six tenths of the fall came from the smaller interest gap and four tenths from exchange rates that took back more of it. -/
theorem the_smaller_gap_did_more :
    let fall := keptBefore * gapBefore - keptAfter * gapAfter
    0.59 * fall < keptBefore * (gapBefore - gapAfter) ∧ 0.40 * fall < (keptBefore - keptAfter) * gapAfter := by
  constructor <;> norm_num [keptBefore, keptAfter, returnBefore, returnAfter, gapBefore, gapAfter]

end CurrencyCarryOutcome
