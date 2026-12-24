module

public import Common

/-!
# Fama and French (1993) after the sample: 35 years are too few

The premium of cheap companies swings so much that its average is known only roughly. The theorems turn this into years.
-/

@[expose] public section

open Common

namespace ValueAndSizeOutcome

-- measured: value.after_sample.n
/-- Months since the end of the sample. -/
noncomputable def months : ℝ := 418
-- measured: value.after_sample.t
noncomputable def t : ℝ := 1.04303
-- measured: value.after_sample.std_error
/-- Standard error of the later average, percent per month. -/
noncomputable def error : ℝ := 0.223655
-- measured: value.in_sample.estimate
/-- The premium of the sample, percent per month. -/
noncomputable def premium : ℝ := 0.377222

/-- If the premium is what the later months show, and swings as they do, it takes more than 1530 months, 127 years, until it is
expected to reach a t-value of two. -/
theorem more_than_a_century {mean σ m : ℝ} (positive : 0 < mean) (noise : 0 < σ) (time : 0 ≤ m)
    (seen : expectedT mean σ months = t) (clear : 2 ≤ expectedT mean σ m) : 1530 < m := by
  have := (observations_needed (n := months) positive noise (by norm_num [months]) time (by norm_num : (0 : ℝ) < 2)).1 clear
  rw [seen] at this
  refine lt_of_lt_of_le ?_ this
  norm_num [months, t]

/-- Even if nothing had been lost, the later months would not be expected to show it: the whole premium of the sample would
come to a t-value of 1.7. -/
theorem the_whole_premium_would_not_show {σ : ℝ} (noise : σ / √months = error) : expectedT premium σ months < 1.7 := by
  rw [expectedT, noise]
  norm_num [premium, error]

end ValueAndSizeOutcome
