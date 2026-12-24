module

public import Har

/-!
# Corsi (2009) after the sample: the memory did not change

The sum of the three weights says how much of today's distance from the mean the forecast still sees tomorrow. The weights
moved from the month to the day after 2007, but their sum stayed the same, so the forecast forgets as slowly as before.
-/

@[expose] public section

open MeasureTheory Finset

namespace HarOutcome

-- measured: series[Volatility from = Fund, five-minute returns; Numbers = Ours, in sample][Weight of the day]
noncomputable def dayBefore : ℝ := 0.389717
-- measured: series[Volatility from = Fund, five-minute returns; Numbers = Ours, in sample][Weight of the week]
noncomputable def weekBefore : ℝ := 0.28925
-- measured: series[Volatility from = Fund, five-minute returns; Numbers = Ours, in sample][Weight of the month]
noncomputable def monthBefore : ℝ := 0.256514
-- measured: series[Volatility from = Fund, five-minute returns; Numbers = After the sample][Weight of the day]
noncomputable def dayAfter : ℝ := 0.502356
-- measured: series[Volatility from = Fund, five-minute returns; Numbers = After the sample][Weight of the week]
noncomputable def weekAfter : ℝ := 0.341534
-- measured: series[Volatility from = Fund, five-minute returns; Numbers = After the sample][Weight of the month]
noncomputable def monthAfter : ℝ := 0.0922789

/-- The single weights moved by up to 0.17, their sum by less than 0.001. -/
theorem the_sum_stayed : |(dayAfter + weekAfter + monthAfter) - (dayBefore + weekBefore + monthBefore)| < 0.001 := by
  rw [abs_lt]
  constructor <;> norm_num [dayBefore, weekBefore, monthBefore, dayAfter, weekAfter, monthAfter]

variable {Ω : Type*} [m0 : MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P] {M : Har.Market Ω}

/-- In a market of the model with the later weights: if volatility was at least `near` above its mean on each of the last 22
days, the forecast for two weeks (ten trading days) ahead is still more than half of that above it. -/
theorem half_is_left_after_two_weeks (h : Har.Cascade P M) (day : M.βD = dayAfter) (week : M.βW = weekAfter)
    (month : M.βM = monthAfter) (t : ℤ) :
    ∀ᵐ ω ∂P, ∀ near : ℝ, 0 ≤ near → (∀ i : ℕ, i < 22 → near ≤ M.rv (t - i) ω - M.mean) →
      near / 2 ≤ M.forecast P t (t + (10 : ℕ)) ω - M.mean := by
  have total : M.total = 0.9361689 := by
    rw [Har.Market.total, day, week, month]; norm_num [dayAfter, weekAfter, monthAfter]
  have nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM := by
    rw [day, week, month]; norm_num [dayAfter, weekAfter, monthAfter]
  filter_upwards [Har.memory_between_two_bounds h nonneg (by rw [total]; norm_num) t] with ω bounds near pos start
  have far : ∀ i : ℕ, i < 22 → M.rv (t - i) ω - M.mean ≤ ∑ j ∈ range 22, |M.rv (t - j) ω - M.mean| := fun i hi =>
    (le_abs_self _).trans (single_le_sum (f := fun j : ℕ => |M.rv (t - j) ω - M.mean|) (fun _ _ => abs_nonneg _) (mem_range.2 hi))
  have := (bounds near _ pos (fun i hi => ⟨start i hi, far i hi⟩) 10).1
  rw [total] at this
  have half : (1 / 2 : ℝ) < 0.9361689 ^ 10 := by norm_num
  nlinarith

end HarOutcome
