module

public import Common

/-!
# Jegadeesh and Titman (1993) after the sample: a premium that lives on the rarity of crashes

Momentum earns a little in most months and loses very much in a few. Whether it earns anything on average depends on how
often those few months come. The four worst were picked after they were seen, so the numbers describe the past; they are not a forecast.
-/

@[expose] public section

namespace MomentumOutcome

/-- Average of a bet that earns `calm` in most months and loses `crash` in the share `p` of all months. -/
def average (calm crash p : ℝ) : ℝ := (1 - p) * calm - p * crash

/-- It earns something exactly when crashes are rarer than `calm / (calm + crash)`. -/
theorem pays_iff_crashes_are_rare {calm crash p : ℝ} (positive : 0 < calm + crash) :
    0 < average calm crash p ↔ p < calm / (calm + crash) := by
  rw [lt_div_iff₀ positive, average]
  constructor <;> intro h <;> linarith

-- measured: without_crashes[Months = Without January 2001 and March to May 2009][Winners minus losers %]
/-- Average of all months after the sample but four, in percent. -/
noncomputable def calmMonths : ℝ := 1.04304
-- measured: without_crashes[Months = All months after the sample][Winners minus losers %]
noncomputable def allMonths : ℝ := 0.700271
-- measured: without_crashes[Months = All months after the sample][Number]
noncomputable def months : ℝ := 442
/-- Average loss in the four months that were left out: what the two averages leave for them. -/
noncomputable def crash : ℝ := ((months - 4) * calmMonths - months * allMonths) / 4

/-- The measured averages are such a bet with four crashes of about 37% in 442 months. -/
theorem the_later_years_are_such_a_bet : average calmMonths crash (4 / months) = allMonths ∧ 36 < crash ∧ crash < 37 := by
  refine ⟨?_, ?_, ?_⟩ <;> norm_num [average, crash, calmMonths, allMonths, months]

/-- With thirteen such months instead of four nothing would be left, and that is before costs. -/
theorem thirteen_crashes_take_it_all : average calmMonths crash (13 / months) < 0 := by
  norm_num [average, crash, calmMonths, allMonths, months]

end MomentumOutcome
