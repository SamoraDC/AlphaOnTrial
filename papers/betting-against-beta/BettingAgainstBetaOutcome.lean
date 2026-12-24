module

public import Common

/-!
# Frazzini and Pedersen (2014) after the sample: everything hangs on the cost

The bet borrows to bring the low-beta side to the risk of the market. Borrowing multiplies the gain and the cost of trading
alike, so it cannot turn a bet whose cost is higher than its gain into a good one. The later gain lies between two
measured costs: that of all years since 1968 and that of the last ten of them.
-/

@[expose] public section

open Common

namespace BettingAgainstBetaOutcome

/-- With any amount of borrowed money the bet pays exactly when the cost per dollar traded is below the gain per dollar. -/
theorem borrowing_does_not_help {gain cost leverage : ℝ} (borrows : 0 < leverage) :
    0 < leverage * gain - leverage * cost ↔ cost < gain := by
  rw [← mul_sub, mul_pos_iff_of_pos_left borrows, sub_pos]

-- measured: factor.after_sample.estimate
/-- Gain before costs since April 2012, percent per month. -/
noncomputable def gain : ℝ := 0.498123
-- measured: factor.after_sample.net.estimate
/-- What is left at the average cost of 1968 to 2017. -/
noncomputable def leftAtOldCost : ℝ := -0.136119
-- measured: net_returns[Bet = As in the paper; Cost measured in = 2008 to 2017][After the sample %]
/-- What is left at the average cost of 2008 to 2017. -/
noncomputable def leftAtNewCost : ℝ := 0.203881

/-- The gain lies between the two costs, 0.29% and 0.63% a month: one makes the bet a loss, the other a gain. -/
theorem the_cost_decides : gain - leftAtNewCost < gain ∧ gain < gain - leftAtOldCost ∧ gain - leftAtOldCost < 0.64 ∧
    0.29 < gain - leftAtNewCost := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> norm_num [gain, leftAtOldCost, leftAtNewCost]

-- measured: factor.after_sample.n
/-- Months since April 2012. -/
noncomputable def months : ℝ := 175
-- measured: net_returns[Bet = As in the paper; Cost measured in = 2008 to 2017][After the sample t]
noncomputable def t : ℝ := 1.19263

/-- Even at the lower cost, a rest of this size and variation is expected to stand out (t-value of two) only after more than 490
months, 40 years. -/
theorem forty_years {mean σ m : ℝ} (positive : 0 < mean) (noise : 0 < σ) (time : 0 ≤ m) (seen : expectedT mean σ months = t)
    (clear : 2 ≤ expectedT mean σ m) : 490 < m := by
  have := (observations_needed (n := months) positive noise (by norm_num [months]) time (by norm_num : (0 : ℝ) < 2)).1 clear
  rw [seen] at this
  refine lt_of_lt_of_le ?_ this
  norm_num [months, t]

end BettingAgainstBetaOutcome
