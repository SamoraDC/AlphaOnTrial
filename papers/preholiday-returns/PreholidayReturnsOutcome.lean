module

public import PreholidayReturns

/-!
# Ariel (1990) after the sample: why holding stocks only before holidays stopped paying

The year is that of `PreholidayReturns`: any number of trading days known in advance, each with its own expected gain above bills, its own
risk and any distribution; the gains of different days are not correlated.

* To *replace* holding always, a chosen day must earn more than a bar: the cost of its round trip, plus the *root* of the days' share of
  the risk times what the whole year earns per chosen day. The bar rises when the other days begin to pay.
* To deserve *more money* on top of holding always, it needs much less: the share of the risk itself instead of its root.
* Closing prices hide the spread. If shares close nearer to the asking price before a holiday, the gain on paper is higher than what anybody who buys
  and sells at the quoted prices can get, by at least the whole spread.

The last theorem puts the measured numbers on the two sides of the bar.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset PreholidayReturns

namespace PreholidayReturnsOutcome

/-- What a chosen day must earn for the days to replace holding always. `root` is the root of their share of the risk, `perDay` the gain
of the whole year divided by the number of chosen days. -/
def bar (cost root perDay : ℝ) : ℝ := cost + root * perDay

section Rule

variable {Ω Day : Type*} [MeasurableSpace Ω] [Fintype Day] [DecidableEq Day] {P : Measure Ω} (Y : Year P Day)

/-- Average expected gain of the days in `H`. -/
noncomputable def average (H : Finset Day) : ℝ := (∑ t ∈ H, Y.mean t) / #H

/-- Expected gain of the whole year, divided by the number of days in `H`. -/
noncomputable def yearPerDay (H : Finset Day) : ℝ := (∑ t, Y.mean t) / #H

/-- Gain of somebody who holds the market always and `extra` times as much again on the days in `H`, at `cost` for each round trip of a
whole unit. -/
def tilted (H : Finset Day) (extra cost : ℝ) (ω : Ω) : ℝ := Y.always ω + extra * Y.only H cost ω

variable [IsProbabilityMeasure P]

/-- **The bar for leaving the market.** Holding stocks only on the days in `H` has a higher Sharpe ratio than holding them always exactly when these
days earn, on average, more than the bar, if stocks earn more than bills over the year. So the rule can fail for three reasons: the days earn less,
trading is expensive, or the rest of the year earns more. -/
theorem rule_wins_iff {H : Finset Day} (some_day : H.Nonempty) (cost : ℝ) (stocks_pay : 0 < ∑ t, Y.mean t) :
    sharpe P Y.always < sharpe P (Y.only H cost) ↔ bar cost √(Y.shareOfRisk H) (yearPerDay Y H) < average Y H := by
  have some : (0 : ℝ) < #H := by exact_mod_cast some_day.card_pos
  rw [Y.rule_beats_holding_iff some_day cost stocks_pay, Year.shareOfGain, bar, yearPerDay, average, lt_div_iff₀ stocks_pay,
    lt_div_iff₀ some, add_mul, mul_assoc, div_mul_cancel₀ _ some.ne']
  constructor <;> intro h <;> linarith

/-- The condition for more money on the chosen days: after costs they earn more than their share `share` of the risk would give them. -/
def TiltPays (gain cost share perDay : ℝ) : Prop := bar cost share perDay < gain

/-- **The bar for adding to it.** Somebody who stays in the market all year gains from *some* extra amount on the days in `H`, if stocks earn more
than bills over the year, exactly when these days earn more than a lower bar, with their share of the risk in place of its root. For a few calm days
the root is many times the share, so days that are far too weak to replace the market can still deserve more money. -/
theorem tilt_helps_iff {H : Finset Day} (some_day : H.Nonempty) (cost : ℝ) (stocks_pay : 0 < ∑ t, Y.mean t) :
    (∃ extra > 0, sharpe P Y.always < sharpe P (tilted Y H extra cost)) ↔
      TiltPays (average Y H) cost (Y.shareOfRisk H) (yearPerDay Y H) := by
  have some : (0 : ℝ) < #H := by exact_mod_cast some_day.card_pos
  have part : 0 < ∑ t ∈ H, Y.risk t := Finset.sum_pos (fun t _ => Y.moves t) some_day
  have less : ∑ t ∈ H, Y.risk t ≤ ∑ t, Y.risk t :=
    Finset.sum_le_sum_of_subset_of_nonneg (subset_univ H) fun t _ _ => (Y.moves t).le
  have whole : 0 < ∑ t, Y.risk t := part.trans_le less
  -- the tilted year is again a calendar, less a fixed cost
  have ratio (e : ℝ) : sharpe P (tilted Y H e cost)
      = (∑ t, Y.mean t + e * (∑ t ∈ H, Y.mean t - cost * #H)) / √(∑ t, Y.risk t + (2 * e + e ^ 2) * ∑ t ∈ H, Y.risk t) := by
    have shape : tilted Y H e cost = fun ω => Y.calendar (fun t => 1 + e * if t ∈ H then 1 else 0) ω - e * (cost * #H) := by
      funext ω
      simp only [tilted, Year.always, Year.only, Year.calendar, mul_sub, Finset.mul_sum, add_mul, Finset.sum_add_distrib, mul_assoc]
      ring
    have finite := Y.calendar_square fun t => 1 + e * if t ∈ H then 1 else 0
    have top : ∑ t, (1 + e * if t ∈ H then 1 else 0) * Y.mean t = ∑ t, Y.mean t + e * ∑ t ∈ H, Y.mean t := by
      simp [add_mul, Finset.sum_add_distrib, Finset.mul_sum, Finset.sum_ite_mem]
    have bottom : ∑ t, (1 + e * if t ∈ H then 1 else 0) ^ 2 * Y.risk t = ∑ t, Y.risk t + (2 * e + e ^ 2) * ∑ t ∈ H, Y.risk t := by
      have each (t : Day) : (1 + e * if t ∈ H then 1 else 0) ^ 2 * Y.risk t
          = Y.risk t + (2 * e + e ^ 2) * if t ∈ H then Y.risk t else 0 := by split_ifs <;> ring
      simp only [each, Finset.sum_add_distrib, ← Finset.mul_sum]
      simp [Finset.sum_ite_mem]
    rw [sharpe, shape, integral_sub (finite.integrable one_le_two) (integrable_const _), Y.calendar_mean,
      variance_sub_const finite.aestronglyMeasurable, Y.calendar_risk, top, bottom]
    simp only [integral_const, probReal_univ, one_smul]
    congr 1
    ring
  have condition : TiltPays (average Y H) cost (Y.shareOfRisk H) (yearPerDay Y H) ↔
      (∑ t ∈ H, Y.risk t) * ∑ t, Y.mean t < (∑ t ∈ H, Y.mean t - cost * #H) * ∑ t, Y.risk t := by
    rw [TiltPays, bar, average, yearPerDay, Year.shareOfRisk, lt_div_iff₀ some, add_mul, mul_assoc, div_mul_cancel₀ _ some.ne',
      ← lt_sub_iff_add_lt', div_mul_eq_mul_div, div_lt_iff₀ whole]
  rw [condition]
  simp only [ratio, Y.sharpe_always]
  generalize (∑ t, Y.mean t) = M at *
  generalize (∑ t, Y.risk t) = V at *
  generalize (∑ t ∈ H, Y.risk t) = v at *
  generalize (∑ t ∈ H, Y.mean t - cost * #H) = m at *
  constructor
  · rintro ⟨e, positive, better⟩
    have more : 0 < V + (2 * e + e ^ 2) * v := by positivity
    have up : 0 < M + e * m := (div_pos_iff_of_pos_right (Real.sqrt_pos.2 more)).mp
      ((div_pos stocks_pay (Real.sqrt_pos.2 whole)).trans better)
    rw [div_lt_div_iff₀ (Real.sqrt_pos.2 whole) (Real.sqrt_pos.2 more), ← pow_lt_pow_iff_left₀ (by positivity) (by positivity) two_ne_zero,
      mul_pow, mul_pow, Real.sq_sqrt more.le, Real.sq_sqrt whole.le] at better
    by_contra poor
    rw [not_lt] at poor
    rcases le_or_gt m 0 with loss | gain
    · have : (M + e * m) ^ 2 ≤ M ^ 2 := pow_le_pow_left₀ up.le (by nlinarith) 2
      nlinarith [mul_le_mul_of_nonneg_right this whole.le, mul_pos (pow_pos stocks_pay 2) (mul_pos (by positivity : 0 < 2 * e + e ^ 2) part)]
    · -- the square of the gain is bounded too, because the days carry at most the whole risk
      have small : m ^ 2 * V ≤ v * M ^ 2 := by
        have h := pow_le_pow_left₀ (by positivity) poor 2
        have : m ^ 2 * V * V ≤ v * M ^ 2 * V := by
          calc m ^ 2 * V * V = (m * V) ^ 2 := by ring
            _ ≤ (v * M) ^ 2 := h
            _ = v * M ^ 2 * v := by ring
            _ ≤ v * M ^ 2 * V := mul_le_mul_of_nonneg_left less (by positivity)
        exact le_of_mul_le_mul_right this whole
      nlinarith [mul_le_mul_of_nonneg_left small (sq_nonneg e), mul_le_mul_of_nonneg_left poor (by positivity : 0 ≤ 2 * e * M)]
  · intro rich
    have gain : 0 < m := by
      by_contra loss
      nlinarith [mul_pos part stocks_pay, mul_nonneg (sub_nonneg.2 (not_lt.mp loss)) whole.le]
    set d := m * V - v * M with definition
    have room : 0 < d := by rw [definition]; linarith
    refine ⟨d / (v * M), by positivity, ?_⟩
    set e := d / (v * M) with size
    have positive : 0 < e := by positivity
    have exact : e * (v * M) = d := by rw [size]; field_simp
    have more : 0 < V + (2 * e + e ^ 2) * v := by positivity
    rw [div_lt_div_iff₀ (Real.sqrt_pos.2 whole) (Real.sqrt_pos.2 more), ← pow_lt_pow_iff_left₀ (by positivity) (by positivity) two_ne_zero,
      mul_pow, mul_pow, Real.sq_sqrt more.le, Real.sq_sqrt whole.le]
    have short : M * (e ^ 2 * v * M) = M * e * d := by rw [← exact]; ring
    nlinarith [mul_pos (mul_pos positive stocks_pay) room, mul_pos (mul_pos positive positive) (mul_pos (pow_pos gain 2) whole)]

/-- Both sides occur, and the assumptions can hold together: without costs, a day that earns three times as much as the other at the same risk
deserves extra money, and a day that earns the same does not. -/
example : (∃ Y : Year coins Bool, 0 < ∑ t, Y.mean t ∧ ∃ extra > 0, sharpe coins Y.always < sharpe coins (tilted Y {true} extra 0))
    ∧ ∃ Y : Year coins Bool, 0 < ∑ t, Y.mean t ∧ ¬ ∃ extra > 0, sharpe coins Y.always < sharpe coins (tilted Y {true} extra 0) := by
  constructor
  · have pays : 0 < ∑ t, (twoDays fun t => if t then 3 else 1).mean t := by
      simp [Year.mean, twoDays, day_mean]; norm_num
    refine ⟨_, pays, (tilt_helps_iff _ (singleton_nonempty true) 0 pays).mpr ?_⟩
    simp [TiltPays, bar, average, yearPerDay, Year.shareOfRisk, Year.mean, Year.risk, twoDays, day_mean, day_risk]
    norm_num
  · have pays : 0 < ∑ t, (twoDays fun _ => 1).mean t := by simp [Year.mean, twoDays, day_mean]
    refine ⟨_, pays, (tilt_helps_iff _ (singleton_nonempty true) 0 pays).not.mpr ?_⟩
    simp [TiltPays, bar, average, yearPerDay, Year.shareOfRisk, Year.mean, Year.risk, twoDays, day_mean, day_risk]

end Rule

section Closing

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P]

/-- **What closing prices hide.** A share is worth `v₀` at one close and `v₁` at the next. Its last trade lies at the asking price (side 1),
at the bid (side -1) or between them, half a spread `half` away at most. `paper` is the average gain from close to close.

1. Anybody who buys at the asking price and sells at the bid gets less: a whole spread less, and half a spread more for each step of the average close
   towards the asking price.
2. So such a trader never has more than the paper shows.
3. If the second close lies as near to the asking price as the first or nearer, the trader gets less by at least the whole spread; a gain on paper
   that is no larger than the spread is then no gain at all.

Values and closes may depend on each other in any way. -/
theorem closing_prices_hide_the_spread {v₀ v₁ side₀ side₁ : Ω → ℝ} {half paper : ℝ} (hv₀ : Integrable v₀ P) (hv₁ : Integrable v₁ P)
    (hs₀ : Integrable side₀ P) (hs₁ : Integrable side₁ P) (positive : 0 ≤ half) (ask : ∀ ω, side₀ ω ≤ 1) (bid : ∀ ω, -1 ≤ side₁ ω)
    (closes : paper = ∫ ω, ((v₁ ω + half * side₁ ω) - (v₀ ω + half * side₀ ω)) ∂P) :
    ∫ ω, ((v₁ ω - half) - (v₀ ω + half)) ∂P = paper - 2 * half - half * (∫ ω, side₁ ω ∂P - ∫ ω, side₀ ω ∂P)
      ∧ ∫ ω, ((v₁ ω - half) - (v₀ ω + half)) ∂P ≤ paper
      ∧ (∫ ω, side₀ ω ∂P ≤ ∫ ω, side₁ ω ∂P → ∫ ω, ((v₁ ω - half) - (v₀ ω + half)) ∂P ≤ paper - 2 * half
          ∧ (paper ≤ 2 * half → ∫ ω, ((v₁ ω - half) - (v₀ ω + half)) ∂P ≤ 0)) := by
  have quoted₁ : Integrable (fun ω => v₁ ω - half) P := hv₁.sub (integrable_const _)
  have quoted₀ : Integrable (fun ω => v₀ ω + half) P := hv₀.add (integrable_const _)
  have closed₁ : Integrable (fun ω => v₁ ω + half * side₁ ω) P := hv₁.add (hs₁.const_mul _)
  have closed₀ : Integrable (fun ω => v₀ ω + half * side₀ ω) P := hv₀.add (hs₀.const_mul _)
  have taker : ∫ ω, ((v₁ ω - half) - (v₀ ω + half)) ∂P = ∫ ω, v₁ ω ∂P - ∫ ω, v₀ ω ∂P - 2 * half := by
    rw [integral_sub quoted₁ quoted₀, integral_sub hv₁ (integrable_const _), integral_add hv₀ (integrable_const _)]
    simp only [integral_const, probReal_univ, one_smul]
    ring
  have seen : paper = ∫ ω, v₁ ω ∂P - ∫ ω, v₀ ω ∂P + half * (∫ ω, side₁ ω ∂P - ∫ ω, side₀ ω ∂P) := by
    rw [closes, integral_sub closed₁ closed₀, integral_add hv₁ (hs₁.const_mul _), integral_add hv₀ (hs₀.const_mul _),
      integral_const_mul, integral_const_mul]
    ring
  have low : ∫ ω, side₀ ω ∂P ≤ 1 := by simpa using integral_mono hs₀ (integrable_const (1 : ℝ)) ask
  have high : -1 ≤ ∫ ω, side₁ ω ∂P := by simpa using integral_mono (integrable_const (-1 : ℝ)) hs₁ bid
  refine ⟨by rw [taker, seen]; ring, by rw [taker, seen]; nlinarith, fun nearer => ?_⟩
  have less : ∫ ω, ((v₁ ω - half) - (v₀ ω + half)) ∂P ≤ paper - 2 * half := by
    rw [taker, seen]; nlinarith [mul_nonneg positive (sub_nonneg.2 nearer)]
  exact ⟨less, fun small => by linarith⟩

/-- Such closes exist: the value stands still, the first close is at the bid and the second at the asking price. The paper shows a gain of a whole
spread and the trader loses one. -/
example : (2 : ℝ) = ∫ _, ((((0 : ℝ) + 1 * 1) - (0 + 1 * -1))) ∂coins ∧ ∫ _, (((0 : ℝ) - 1) - (0 + 1)) ∂coins = -2 := by
  constructor <;> simp <;> norm_num

end Closing

section Measured

/-! The US market with dividends above bills, in percent. -/

-- measured: hold_before_holidays.in_sample.estimate
/-- Average gain on the day before a holiday, 1963 to 1982. -/
noncomputable def gainBefore : ℝ := 0.340062
-- measured: hold_before_holidays.after_sample.estimate
noncomputable def gainAfter : ℝ := 0.130458
-- measured: strategies[Window = Sample; Strategy = Days before holidays, bills otherwise][Share of the gain %]
noncomputable def shareBefore : ℝ := 93.778
-- measured: strategies[Window = After the sample; Strategy = Days before holidays, bills otherwise][Share of the gain %]
noncomputable def shareAfter : ℝ := 11.0496
-- measured: strategies[Window = Sample; Strategy = Days before holidays, bills otherwise][Share needed %]
/-- Swings of the rule over those of the market: the root of the share of the risk, with the switching counted as risk, which changes little. -/
noncomputable def rootBefore : ℝ := 15.889
-- measured: strategies[Window = After the sample; Strategy = Days before holidays, bills otherwise][Share needed %]
noncomputable def rootAfter : ℝ := 13.4856

/-- The assumed cost of a round trip, in percent. -/
noncomputable def cost : ℝ := 0.10

/-- What the whole market earned above bills in a window, per holiday: the gain of the days over their share of it. -/
noncomputable def yearBefore : ℝ := gainBefore / (shareBefore / 100)
noncomputable def yearAfter : ℝ := gainAfter / (shareAfter / 100)

/-- **What went wrong.** With the measured averages and swings taken as the true ones:

1. the bar for replacing the market lay between 0.157% and 0.158% in the sample and lies between 0.259% and 0.260% since, or 0.159% and 0.160% with
   free trades; the days were above it in the sample, later below it, and below it even with free trades;
2. with the cost of 0.10%, the smaller gain was enough for that: it misses the old bar too, while the old gain would have cleared the new one;
3. the bar itself rose by more than half, because the rest of the year paid more;
4. the bar for a little extra money, between 0.121% and 0.122%, is still passed, but by less than a hundredth of a percent. -/
theorem after_the_sample :
    ((0.157 < bar cost (rootBefore / 100) yearBefore ∧ bar cost (rootBefore / 100) yearBefore < 0.158)
        ∧ (0.259 < bar cost (rootAfter / 100) yearAfter ∧ bar cost (rootAfter / 100) yearAfter < 0.260)
        ∧ (0.159 < bar 0 (rootAfter / 100) yearAfter ∧ bar 0 (rootAfter / 100) yearAfter < 0.160)
        ∧ 0.121 < bar cost ((rootAfter / 100) ^ 2) yearAfter ∧ bar cost ((rootAfter / 100) ^ 2) yearAfter < 0.122)
      ∧ (bar cost (rootBefore / 100) yearBefore < gainBefore ∧ gainAfter < bar cost (rootAfter / 100) yearAfter
        ∧ gainAfter < bar 0 (rootAfter / 100) yearAfter)
      ∧ (gainAfter < bar cost (rootBefore / 100) yearBefore ∧ bar cost (rootAfter / 100) yearAfter < gainBefore)
      ∧ 3 / 2 * bar cost (rootBefore / 100) yearBefore < bar cost (rootAfter / 100) yearAfter
      ∧ TiltPays gainAfter cost ((rootAfter / 100) ^ 2) yearAfter ∧ ¬ TiltPays gainAfter (cost + 0.01) ((rootAfter / 100) ^ 2) yearAfter := by
  refine ⟨⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, ⟨?_, ?_⟩, ?_, ?_⟩, ⟨?_, ?_, ?_⟩, ⟨?_, ?_⟩, ?_, ?_, ?_⟩ <;>
    norm_num [TiltPays, bar, cost, yearBefore, yearAfter, gainBefore, gainAfter, shareBefore, shareAfter, rootBefore, rootAfter]

end Measured

end PreholidayReturnsOutcome
