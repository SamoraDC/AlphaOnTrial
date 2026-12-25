module

public import Common

/-!
# Avellaneda and Lee (2010) on futures on coins: a rule that trades more than it gains

Whatever the signal, a rule pays exactly when a dollar traded earns more than it costs to trade it. This file says so, says what happens
to a rule that trades several times as often without gaining more, and puts the averages of 2021 to 2026 on one side of the condition.

The measured numbers are averages with an error. That the true gain before costs is zero or less is not shown by the data, and that a faster
version gains no more than a slow one is an assumption of the second theorem, true of these averages and not a law.
-/

@[expose] public section

namespace ResidualArbitrageOutcome

/-- What is left after a year, in percent of the capital: the gain before costs less `price` for every unit of the capital that is
traded, `traded` units a year. -/
def left (gain price traded : ℝ) : ℝ := gain - price * traded

/-- **The condition.** A rule that trades pays exactly when it earns more per dollar traded than a dollar traded costs. -/
theorem pays_iff_a_traded_dollar_earns_its_cost {gain price traded : ℝ} (trades : 0 < traded) :
    0 < left gain price traded ↔ price < gain / traded := by
  rw [lt_div_iff₀ trades, left]
  constructor <;> intro <;> linarith

/-- **Trading `k` times as often.** If a faster version trades at least `k` times as much, at no lower price, and does not gain more in a year,
it ends the year behind the slow one by at least `k - 1` times what the slow one paid in costs. -/
theorem faster_without_more_gain_pays_more {gain price traded fastGain fastPrice fastTraded k : ℝ} (paid : 0 ≤ price) (trades : 0 ≤ traded)
    (faster : 1 ≤ k) (often : k * traded ≤ fastTraded) (dear : price ≤ fastPrice) (no_more : fastGain ≤ gain) :
    left fastGain fastPrice fastTraded ≤ left gain price traded - (k - 1) * (price * traded) := by
  have volume : 0 ≤ fastTraded := (mul_nonneg (by linarith) trades).trans often
  have bill : price * (k * traded) ≤ fastPrice * fastTraded :=
    (mul_le_mul_of_nonneg_left often paid).trans (mul_le_mul_of_nonneg_right dear volume)
  unfold left
  nlinarith

/-- Gain of the daily rule before costs, percent of the capital a year, 2021 to 2026. -/
-- measured: versions[Version = as designed][Before costs %]
noncomputable def daily : ℝ := -1.92105
-- measured: versions[Version = as designed][After ours %]
noncomputable def dailyLeft : ℝ := -6.01596
/-- Share of the capital that the daily rule trades in a day. -/
-- measured: versions[Version = as designed][Traded a day]
noncomputable def dailyTraded : ℝ := 0.15266
/-- The same rule in steps of four hours. -/
-- measured: versions[Version = every four hours][Before costs %]
noncomputable def fast : ℝ := -3.75847
-- measured: versions[Version = every four hours][After ours %]
noncomputable def fastLeft : ℝ := -26.6126
-- measured: versions[Version = every four hours][Traded a day]
noncomputable def fastTraded : ℝ := 0.841733

/-- What a dollar traded cost, in percent: the costs of a year over what was traded in it. -/
noncomputable def dailyPrice : ℝ := (daily - dailyLeft) / (365 * dailyTraded)
noncomputable def fastPrice : ℝ := (fast - fastLeft) / (365 * fastTraded)

/-- The daily rule paid between 0.073% and 0.074% for each dollar traded and earned less than nothing with it, so it stood on the losing side. -/
theorem the_daily_rule_did_not_earn_its_costs :
    0.073 < dailyPrice ∧ dailyPrice < 0.074 ∧ daily / (365 * dailyTraded) < 0 ∧ ¬ 0 < left daily dailyPrice (365 * dailyTraded) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · norm_num [dailyPrice, daily, dailyLeft, dailyTraded]
  · norm_num [dailyPrice, daily, dailyLeft, dailyTraded]
  · norm_num [daily, dailyTraded]
  · rw [pays_iff_a_traded_dollar_earns_its_cost (by norm_num [dailyTraded])]
    norm_num [dailyPrice, daily, dailyLeft, dailyTraded]

/-- Every four hours the rule traded five and a half times as much, at about the same price, and did not gain more. So it had to end each
year at least 18 percent of the capital behind the daily one. -/
theorem every_four_hours_the_bill_grew : left fast fastPrice (365 * fastTraded) ≤ left daily dailyPrice (365 * dailyTraded) - 18 := by
  have bill := faster_without_more_gain_pays_more (gain := daily) (price := dailyPrice) (traded := 365 * dailyTraded) (fastGain := fast)
    (fastPrice := fastPrice) (fastTraded := 365 * fastTraded) (k := 5.5) (by norm_num [dailyPrice, daily, dailyLeft, dailyTraded])
    (by norm_num [dailyTraded]) (by norm_num) (by norm_num [dailyTraded, fastTraded])
    (by norm_num [dailyPrice, fastPrice, daily, dailyLeft, dailyTraded, fast, fastLeft, fastTraded]) (by norm_num [daily, fast])
  have eighteen : (18 : ℝ) ≤ (5.5 - 1) * (dailyPrice * (365 * dailyTraded)) := by
    norm_num [dailyPrice, daily, dailyLeft, dailyTraded]
  linarith

end ResidualArbitrageOutcome
