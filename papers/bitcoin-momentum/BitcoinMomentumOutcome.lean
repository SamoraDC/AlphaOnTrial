module

public import Common

/-!
# Liu and Tsyvinski (2021) after the sample: calmer prices pay less for the same trades

Somebody holds more Bitcoin the better the past week was. The gain grows with the square of the weekly swings, the money
that he moves only with the swings themselves. So the same rule with the same slope pays less and less as prices calm down,
and below some swing it pays nothing.
-/

@[expose] public section

namespace BitcoinMomentumOutcome

/-- `size` is the position per unit of last week's return, `swing` the standard deviation of a week, `trades` the money moved per
week and unit of `size * swing`, `cost` the price of moving a dollar. The rule pays exactly when prices swing by more than
`cost * trades / slope`. -/
theorem pays_iff_prices_swing_enough {size slope cost trades swing : ℝ} (holds : 0 < size) (momentum : 0 < slope) (moves : 0 < swing) :
    0 < size * slope * swing ^ 2 - cost * (size * trades * swing) ↔ cost * trades / slope < swing := by
  have : size * slope * swing ^ 2 - cost * (size * trades * swing) = size * swing * (slope * swing - cost * trades) := by ring
  rw [this, mul_pos_iff_of_pos_left (mul_pos holds moves), sub_pos, div_lt_iff₀' momentum]

/-- The highest cost per dollar moved that the rule can bear. -/
noncomputable def bearable (slope trades swing : ℝ) : ℝ := slope * swing / trades

-- measured: weekly_slope.in_sample.estimate
noncomputable def slopeBefore : ℝ := 0.19334
-- measured: weekly_slope.after_sample.estimate
noncomputable def slopeAfter : ℝ := 0.117391
-- measured: weekly_slope.in_sample.details.break_even_cost_pct
/-- Cost per dollar moved, in percent, at which nothing was left in the sample. -/
noncomputable def bearableBefore : ℝ := 3.8538
-- measured: weekly_slope.after_sample.details.break_even_cost_pct
noncomputable def bearableAfter : ℝ := 0.972446

/-- The rule can bear a quarter of the old cost. Calmer prices took more than the smaller slope: with the old slope and the
later swings and trades it could still bear less than half. -/
theorem calmer_prices_did_more {tradesBefore tradesAfter swingBefore swingAfter : ℝ}
    (before : bearable slopeBefore tradesBefore swingBefore = bearableBefore)
    (after : bearable slopeAfter tradesAfter swingAfter = bearableAfter) :
    bearableAfter < 0.26 * bearableBefore ∧ bearable slopeBefore tradesAfter swingAfter < 0.42 * bearableBefore ∧
      0.60 * bearableBefore < bearable slopeAfter tradesBefore swingBefore := by
  have old : swingBefore / tradesBefore = bearableBefore / slopeBefore := by
    rw [← before, bearable, mul_div_assoc, mul_div_cancel_left₀ _ (by norm_num [slopeBefore])]
  have new : swingAfter / tradesAfter = bearableAfter / slopeAfter := by
    rw [← after, bearable, mul_div_assoc, mul_div_cancel_left₀ _ (by norm_num [slopeAfter])]
  refine ⟨by norm_num [bearableBefore, bearableAfter], ?_, ?_⟩
  · rw [bearable, mul_div_assoc, new]; norm_num [bearableBefore, bearableAfter, slopeBefore, slopeAfter]
  · rw [bearable, mul_div_assoc, old]; norm_num [bearableBefore, slopeBefore, slopeAfter]

end BitcoinMomentumOutcome
