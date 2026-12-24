module

public import Common

/-!
# DeMiguel, Garlappi and Uppal (2009): how many years their question needs

The lead of equal weights over optimised ones was small against its own variation from month to month. If lead and variation
are what the paper's months show, the theorem says how many months it takes until the lead stands out.
-/

@[expose] public section

open Common

namespace NaiveDiversificationOutcome

-- measured: equal_minus_mean_variance.in_sample.n
/-- Months in the sample of the paper. -/
noncomputable def months : ℝ := 377
-- measured: equal_minus_mean_variance.in_sample.t
noncomputable def t : ℝ := 0.939531

/-- An effect with the lead and the variation of the paper's sample is expected to reach a t-value of two after more than
1700 months, that is 141 years. The sample has 31 years. -/
theorem more_than_a_century {lead σ m : ℝ} (ahead : 0 < lead) (noise : 0 < σ) (time : 0 ≤ m) (seen : expectedT lead σ months = t)
    (clear : 2 ≤ expectedT lead σ m) : 1700 < m := by
  have := (observations_needed (n := months) ahead noise (by norm_num [months]) time (by norm_num : (0 : ℝ) < 2)).1 clear
  rw [seen] at this
  refine lt_of_lt_of_le ?_ this
  norm_num [months, t]

end NaiveDiversificationOutcome
