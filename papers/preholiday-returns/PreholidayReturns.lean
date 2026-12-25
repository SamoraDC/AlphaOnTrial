module

public import Common
public import Mathlib.Probability.Moments.Covariance
public import Mathlib.Algebra.Order.Chebyshev

/-!
# Ariel (1990): what does it mean that eight days a year earn a third of the gain?

A year is a list of trading days, known in advance. Every day has its own expected gain above bills and its own risk, with any
distribution. The paper shows that a few days carry a large part of the gain and a small part of the risk. Three things follow.

* Holding stocks on these days only has the higher Sharpe ratio exactly when their share of the gain, after costs, is above the
  *square root* of their share of the risk.
* No calendar of any kind has a higher Sharpe ratio than holding always, if and only if every day is paid the same price for its risk. So such days
  cannot be explained by a reward for risk that is the same on all days.
* How surely the premium can be measured depends on the number of holidays. Thousands of other days do not help.

The common assumption is that the gains of different days are not correlated with each other.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset

namespace PreholidayReturns

variable {Ω Day : Type*} [MeasurableSpace Ω] [Fintype Day] [DecidableEq Day]

/-- Gains of the market above bills on every trading day. Each day may have its own distribution; `unrelated` is the one strong assumption: the gains
of two different days are not correlated. -/
structure Year (P : Measure Ω) (Day : Type*) where
  gain : Day → Ω → ℝ
  square : ∀ t, MemLp (gain t) 2 P
  unrelated : ∀ s t, s ≠ t → cov[gain s, gain t; P] = 0
  moves : ∀ t, 0 < Var[gain t; P]

/-- Expected gain per unit of risk, for anything whose gain is `x`. -/
noncomputable def sharpe (P : Measure Ω) (x : Ω → ℝ) : ℝ := (∫ ω, x ω ∂P) / √Var[x; P]

namespace Year

variable {P : Measure Ω} (Y : Year P Day)

/-- Expected gain of a day. -/
noncomputable def mean (t : Day) : ℝ := ∫ ω, Y.gain t ω ∂P

/-- Risk of a day: the variance of its gain. -/
noncomputable def risk (t : Day) : ℝ := Var[Y.gain t; P]

/-- Gain over the year of somebody who holds the amount `a t` of the market on day `t`. The amounts are fixed before the year begins. -/
def calendar (a : Day → ℝ) (ω : Ω) : ℝ := ∑ t, a t * Y.gain t ω

/-- Gain of somebody who holds the market always. -/
def always : Ω → ℝ := Y.calendar fun _ => 1

/-- Gain of somebody who holds the market on the days in `H` only and pays `cost` for the round trip of each of them. -/
def only (H : Finset Day) (cost : ℝ) (ω : Ω) : ℝ := Y.calendar (fun t => if t ∈ H then 1 else 0) ω - cost * #H

/-- Part of the gain of the year that is left, after costs, from the days in `H`. -/
noncomputable def shareOfGain (H : Finset Day) (cost : ℝ) : ℝ := (∑ t ∈ H, Y.mean t - cost * #H) / ∑ t, Y.mean t

/-- Part of the risk of the year that falls on the days in `H`. -/
noncomputable def shareOfRisk (H : Finset Day) : ℝ := (∑ t ∈ H, Y.risk t) / ∑ t, Y.risk t

omit [Fintype Day] [DecidableEq Day] in
theorem part_square (a : Day → ℝ) (t : Day) : MemLp (fun ω => a t * Y.gain t ω) 2 P := (Y.square t).const_mul (a t)

omit [DecidableEq Day] in
theorem calendar_square (a : Day → ℝ) : MemLp (Y.calendar a) 2 P := memLp_finsetSum _ fun t _ => Y.part_square a t

variable [IsProbabilityMeasure P]

omit [DecidableEq Day] in
/-- The expected gain of a calendar adds up over its days. -/
theorem calendar_mean (a : Day → ℝ) : ∫ ω, Y.calendar a ω ∂P = ∑ t, a t * Y.mean t := by
  simp only [calendar]
  rw [integral_finsetSum _ fun t _ => (Y.part_square a t).integrable one_le_two]
  simp only [integral_const_mul, mean]

omit [DecidableEq Day] in
/-- The risk of a calendar adds up over its days, with the squares of the amounts held. -/
theorem calendar_risk (a : Day → ℝ) : Var[Y.calendar a; P] = ∑ t, a t ^ 2 * Y.risk t := by
  have shape : Y.calendar a = ∑ t, fun ω => a t * Y.gain t ω := by funext ω; simp [calendar]
  rw [shape, variance_sum fun t => Y.part_square a t]
  refine Finset.sum_congr rfl fun t _ => ?_
  rw [Finset.sum_eq_single_of_mem t (mem_univ t) fun s _ other => ?_]
  · rw [covariance_self (Y.part_square a t).aemeasurable, variance_const_mul, risk]
  · rw [covariance_const_mul_left, covariance_const_mul_right, Y.unrelated t s other.symm, mul_zero, mul_zero]

omit [DecidableEq Day] in
theorem sharpe_calendar (a : Day → ℝ) : sharpe P (Y.calendar a) = (∑ t, a t * Y.mean t) / √(∑ t, a t ^ 2 * Y.risk t) := by
  rw [sharpe, Y.calendar_mean, Y.calendar_risk]

omit [DecidableEq Day] in
theorem sharpe_always : sharpe P Y.always = (∑ t, Y.mean t) / √(∑ t, Y.risk t) := by
  simp [always, sharpe_calendar]

theorem sharpe_only (H : Finset Day) (cost : ℝ) :
    sharpe P (Y.only H cost) = (∑ t ∈ H, Y.mean t - cost * #H) / √(∑ t ∈ H, Y.risk t) := by
  have finite := (Y.calendar_square fun t => if t ∈ H then 1 else 0)
  have shape : Y.only H cost = fun ω => Y.calendar (fun t => if t ∈ H then 1 else 0) ω - cost * #H := rfl
  rw [sharpe, shape, integral_sub (finite.integrable one_le_two) (integrable_const _), Y.calendar_mean,
    variance_sub_const finite.aestronglyMeasurable, Y.calendar_risk]
  simp [Finset.sum_ite_mem]

/-- **When a few days beat the whole year.** Holding the market only on the days in `H` has a higher Sharpe ratio than holding it always exactly when
their share of the gain, after the cost of a round trip for each, is above the square root of their share of the risk. Any days, any distributions,
any cost, as long as stocks earn more than bills over the year. -/
theorem rule_beats_holding_iff {H : Finset Day} (some_day : H.Nonempty) (cost : ℝ) (stocks_pay : 0 < ∑ t, Y.mean t) :
    sharpe P Y.always < sharpe P (Y.only H cost) ↔ √(Y.shareOfRisk H) < Y.shareOfGain H cost := by
  have part : 0 < ∑ t ∈ H, Y.risk t := Finset.sum_pos (fun t _ => Y.moves t) some_day
  have whole : 0 < ∑ t, Y.risk t := part.trans_le
    (Finset.sum_le_sum_of_subset_of_nonneg (subset_univ H) fun t _ _ => (Y.moves t).le)
  rw [Y.sharpe_always, Y.sharpe_only, shareOfRisk, shareOfGain, Real.sqrt_div part.le,
    div_lt_div_iff₀ (Real.sqrt_pos.2 whole) (Real.sqrt_pos.2 part), div_lt_div_iff₀ (Real.sqrt_pos.2 whole) stocks_pay]
  constructor <;> intro h <;> linarith

omit [IsProbabilityMeasure P] in
/-- The paper's ratio and its "one third" are the same fact: if a part `q` of the days earns `k` times as much a day as the others, its share
of the gain is `q k / (q k + 1 - q)`. -/
theorem share_from_ratio [Nonempty Day] {H : Finset Day} {ordinary k q : ℝ} (pays : ordinary ≠ 0) (part : q = #H / Fintype.card Day)
    (before : ∀ t ∈ H, Y.mean t = k * ordinary) (other : ∀ t ∉ H, Y.mean t = ordinary) :
    Y.shareOfGain H 0 = q * k / (q * k + 1 - q) := by
  have days : (Fintype.card Day : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  have rest : (#Hᶜ : ℝ) = Fintype.card Day - #H := by rw [card_compl, Nat.cast_sub (card_le_univ H)]
  have holidays : ∑ t ∈ H, Y.mean t = #H * (k * ordinary) := by rw [Finset.sum_congr rfl before]; simp
  have others : ∑ t ∈ Hᶜ, Y.mean t = (Fintype.card Day - #H) * ordinary := by
    rw [Finset.sum_congr rfl fun t h => other t (mem_compl.mp h), ← rest]; simp
  rw [shareOfGain, ← Finset.sum_add_sum_compl H, holidays, others, part]
  have top : (#H : ℝ) * (k * ordinary) - 0 * #H = Fintype.card Day * ordinary * (#H / Fintype.card Day * k) := by field_simp; ring
  have bottom : (#H : ℝ) * (k * ordinary) + (Fintype.card Day - #H) * ordinary
      = Fintype.card Day * ordinary * (#H / Fintype.card Day * k + 1 - #H / Fintype.card Day) := by field_simp; ring
  rw [top, bottom, mul_div_mul_left _ _ (mul_ne_zero days pays)]

omit [DecidableEq Day] in
/-- **What a reward for risk allows.** If stocks pay at all, no calendar fixed in advance, with any amounts, long or short, has a
higher Sharpe ratio than holding always *if and only if* every day pays the same price for a unit of risk. A calendar that beats
holding, such as the days before holidays, therefore proves that days are paid differently for the same risk. -/
theorem no_calendar_beats_holding_iff (stocks_pay : 0 < ∑ t, Y.mean t) :
    (∀ a : Day → ℝ, sharpe P (Y.calendar a) ≤ sharpe P Y.always) ↔ ∃ price : ℝ, ∀ t, Y.mean t = price * Y.risk t := by
  obtain ⟨day, _, _⟩ := Finset.exists_ne_zero_of_sum_ne_zero stocks_pay.ne'
  have positive (t : Day) : 0 < Y.risk t := Y.moves t
  have whole : 0 < ∑ t, Y.risk t := Finset.sum_pos (fun t _ => positive t) ⟨day, mem_univ day⟩
  constructor
  · intro best
    -- the calendar that holds each day in proportion to its pay per unit of risk
    have tilt := best fun t => Y.mean t / Y.risk t
    rw [Y.sharpe_calendar, Y.sharpe_always] at tilt
    have top : ∑ t, Y.mean t / Y.risk t * Y.mean t = ∑ t, Y.mean t ^ 2 / Y.risk t :=
      Finset.sum_congr rfl fun t _ => by ring
    have bottom : ∑ t, (Y.mean t / Y.risk t) ^ 2 * Y.risk t = ∑ t, Y.mean t ^ 2 / Y.risk t :=
      Finset.sum_congr rfl fun t _ => by have := (positive t).ne'; field_simp
    rw [top, bottom, Real.div_sqrt] at tilt
    have small : ∑ t, Y.mean t ^ 2 / Y.risk t ≤ (∑ t, Y.mean t) ^ 2 / ∑ t, Y.risk t := by
      have := (Real.sqrt_le_left (by positivity)).mp tilt
      rwa [div_pow, Real.sq_sqrt whole.le] at this
    refine ⟨(∑ t, Y.mean t) / ∑ t, Y.risk t, ?_⟩
    set price := (∑ t, Y.mean t) / ∑ t, Y.risk t with definition
    have gaps : ∑ t, (Y.mean t - price * Y.risk t) ^ 2 / Y.risk t
        = ∑ t, Y.mean t ^ 2 / Y.risk t - (∑ t, Y.mean t) ^ 2 / ∑ t, Y.risk t := by
      have each (t : Day) : (Y.mean t - price * Y.risk t) ^ 2 / Y.risk t
          = Y.mean t ^ 2 / Y.risk t - 2 * price * Y.mean t + price ^ 2 * Y.risk t := by
        have := (positive t).ne'
        field_simp
        ring
      simp only [each, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum]
      rw [definition]
      field_simp
      ring
    have nonneg (t : Day) (_ : t ∈ univ) : 0 ≤ (Y.mean t - price * Y.risk t) ^ 2 / Y.risk t := div_nonneg (sq_nonneg _) (positive t).le
    have none : ∑ t, (Y.mean t - price * Y.risk t) ^ 2 / Y.risk t = 0 :=
      le_antisymm (by rw [gaps]; linarith) (Finset.sum_nonneg nonneg)
    intro t
    have zero := (Finset.sum_eq_zero_iff_of_nonneg nonneg).mp none t (mem_univ t)
    rcases div_eq_zero_iff.mp zero with h | h
    · linarith [pow_eq_zero_iff (two_ne_zero) |>.mp h]
    · exact absurd h (positive t).ne'
  · rintro ⟨price, fair⟩ a
    have pays : 0 < price := by
      simp only [fair, ← Finset.mul_sum] at stocks_pay
      exact pos_of_mul_pos_left stocks_pay whole.le
    have schwarz : (∑ t, a t * Y.risk t) ^ 2 ≤ (∑ t, a t ^ 2 * Y.risk t) * ∑ t, Y.risk t :=
      Finset.sum_sq_le_sum_mul_sum_of_sq_le_mul _ (fun t _ => mul_nonneg (sq_nonneg _) (positive t).le) (fun t _ => (positive t).le)
        fun t _ => le_of_eq (by ring)
    have amounts : ∑ t, a t * Y.mean t = price * ∑ t, a t * Y.risk t := by
      rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun t _ => by rw [fair]; ring
    have holding : ∑ t, Y.mean t = price * ∑ t, Y.risk t := by simp only [fair, Finset.mul_sum]
    rw [Y.sharpe_calendar, Y.sharpe_always, amounts, holding, mul_div_assoc, mul_div_assoc, Real.div_sqrt]
    refine mul_le_mul_of_nonneg_left (div_le_of_le_mul₀ (Real.sqrt_nonneg _) (Real.sqrt_nonneg _) ?_) pays.le
    rw [mul_comm, ← Real.sqrt_mul (Finset.sum_nonneg fun t _ => mul_nonneg (sq_nonneg _) (positive t).le)]
    exact Real.le_sqrt_of_sq_le schwarz

/-- **Only holidays count.** Weight the days of the data in any way that measures the premium right on average, whatever a day before a holiday (`h`)
and another day (`o`) earn. If no day before a holiday has less risk than `σ ^ 2`, the variance of this estimate is above `σ ^ 2` divided by the
number of holidays, however many other days there are and however calm they may be. -/
theorem only_holidays_count {H : Finset Day} {w : Day → ℝ} {σ : ℝ}
    (least : ∀ t ∈ H, σ ^ 2 ≤ Y.risk t) (right : ∀ h o : ℝ, ∑ t ∈ H, w t * h + ∑ t ∈ Hᶜ, w t * o = h - o) :
    σ ^ 2 / #H < Var[Y.calendar w; P] := by
  have one : ∑ t ∈ H, w t = 1 := by simpa using right 1 0
  have minus : ∑ t ∈ Hᶜ, w t = -1 := by simpa using right 0 1
  have some : 0 < (#H : ℝ) := by
    rcases H.eq_empty_or_nonempty with h | h
    · simp [h] at one
    · exact_mod_cast h.card_pos
  have holidays : σ ^ 2 / #H ≤ ∑ t ∈ H, w t ^ 2 * Y.risk t := by
    have schwarz := sq_sum_le_card_mul_sum_sq (s := H) (f := w)
    rw [one, one_pow] at schwarz
    refine le_trans ?_ (Finset.sum_le_sum fun t h => mul_le_mul_of_nonneg_left (least t h) (sq_nonneg (w t)))
    rw [← Finset.sum_mul, div_le_iff₀ some]
    nlinarith [sq_nonneg σ]
  have rest : 0 < ∑ t ∈ Hᶜ, w t ^ 2 * Y.risk t := by
    obtain ⟨t, inside, used⟩ := Finset.exists_ne_zero_of_sum_ne_zero (by rw [minus]; norm_num : ∑ t ∈ Hᶜ, w t ≠ 0)
    exact Finset.sum_pos' (fun s _ => mul_nonneg (sq_nonneg _) (Y.moves s).le) ⟨t, inside, mul_pos (by positivity) (Y.moves t)⟩
  rw [Y.calendar_risk, ← Finset.sum_add_sum_compl H]
  linarith

/-- **How many holidays are needed.** If a premium `d` is to give a t-value of `z` on average, by whatever weighting of the days, the data must
hold more than `(z σ / d) ^ 2` holidays, where no day before a holiday has less risk than `σ ^ 2`. More years are the only way to be surer; finer data on other days are not. -/
theorem holidays_needed {H : Finset Day} {w : Day → ℝ} {σ d z : ℝ}
    (least : ∀ t ∈ H, σ ^ 2 ≤ Y.risk t) (right : ∀ h o : ℝ, ∑ t ∈ H, w t * h + ∑ t ∈ Hᶜ, w t * o = h - o)
    (premium : 0 < d) (goal : 0 < z) (reached : z ≤ d / √Var[Y.calendar w; P]) : (z * σ / d) ^ 2 < #H := by
  have noise := Y.only_holidays_count least right
  have some : 0 < (#H : ℝ) := by
    rcases H.eq_empty_or_nonempty with h | h
    · simpa [h] using right 1 0
    · exact_mod_cast h.card_pos
  have positive : 0 < Var[Y.calendar w; P] := lt_of_le_of_lt (by positivity) noise
  rw [le_div_iff₀ (Real.sqrt_pos.2 positive)] at reached
  have squared : z ^ 2 * Var[Y.calendar w; P] ≤ d ^ 2 := by
    have := pow_le_pow_left₀ (by positivity) reached 2
    rwa [mul_pow, Real.sq_sqrt positive.le] at this
  rw [div_lt_iff₀ some] at noise
  rw [div_pow, mul_pow, div_lt_iff₀ (by positivity)]
  nlinarith [mul_lt_mul_of_pos_left noise (pow_pos goal 2), mul_le_mul_of_nonneg_right squared some.le]

end Year

section Example

/-- Two coins, each showing its two sides equally often. -/
noncomputable def coins : Measure (Bool × Bool) := (4 : ENNReal)⁻¹ • Measure.count

theorem coins_mean (f : Bool × Bool → ℝ) :
    ∫ ω, f ω ∂coins = (f (true, true) + f (true, false) + f (false, true) + f (false, false)) / 4 := by
  simp [coins, integral_smul_measure, integral_count, Fintype.sum_prod_type]
  ring

instance : IsProbabilityMeasure coins := ⟨by simp [coins, ENNReal.inv_mul_cancel]⟩

/-- A day that earns `m` plus or minus one. -/
def day (m : Bool → ℝ) (t : Bool) (ω : Bool × Bool) : ℝ := m t + if (if t then ω.1 else ω.2) then 1 else -1

theorem day_mean (m : Bool → ℝ) (t : Bool) : ∫ ω, day m t ω ∂coins = m t := by
  rw [coins_mean]; cases t <;> simp [day] <;> ring

theorem day_risk (m : Bool → ℝ) (t : Bool) : Var[day m t; coins] = 1 := by
  rw [variance_eq_integral (measurable_of_finite _).aemeasurable, day_mean, coins_mean]
  cases t <;> simp [day] <;> norm_num

/-- A year of two days with the expected gains `m`: the first coin decides the day before a holiday, the second the other day. -/
noncomputable def twoDays (m : Bool → ℝ) : Year coins Bool where
  gain := day m
  square _ := MemLp.of_discrete
  unrelated s t other := by
    rw [covariance, day_mean, day_mean, coins_mean]
    cases s <;> cases t <;> simp_all [day]
  moves t := by rw [day_risk]; norm_num

/-- The hypotheses can hold together, on both sides of the theorems: a day before a holiday that earns three times as much as the other,
at the same risk, beats holding always; two equal days are paid alike, and then no calendar beats holding. -/
example : (∃ Y : Year coins Bool, 0 < ∑ t, Y.mean t ∧ sharpe coins Y.always < sharpe coins (Y.only {true} 0))
    ∧ ∃ Y : Year coins Bool, 0 < ∑ t, Y.mean t ∧ ∀ a, sharpe coins (Y.calendar a) ≤ sharpe coins Y.always := by
  constructor
  · have pays : 0 < ∑ t, (twoDays fun t => if t then 3 else 1).mean t := by
      simp [Year.mean, twoDays, day_mean]; norm_num
    refine ⟨_, pays, (Year.rule_beats_holding_iff _ (singleton_nonempty true) 0 pays).mpr ?_⟩
    simp only [Year.shareOfRisk, Year.shareOfGain, Year.mean, Year.risk, twoDays, day_mean, day_risk]
    rw [Real.sqrt_lt' (by simp; norm_num)]
    simp
    norm_num
  · have pays : 0 < ∑ t, (twoDays fun _ => 1).mean t := by simp [Year.mean, twoDays, day_mean]
    exact ⟨_, pays, (Year.no_calendar_beats_holding_iff _ pays).mpr ⟨1, fun t => by simp [Year.mean, Year.risk, twoDays, day_mean, day_risk]⟩⟩

/-- So can those of the last two: the day before the holiday minus the other day is right on average. -/
example : ((1 : ℝ) / 2 * 1 / 1) ^ 2 < #({true} : Finset Bool) := by
  have weights : ∀ h o : ℝ, ∑ t ∈ ({true} : Finset Bool), (if t then (1 : ℝ) else -1) * h
      + ∑ t ∈ ({true} : Finset Bool)ᶜ, (if t then (1 : ℝ) else -1) * o = h - o := fun h o => by
    have rest : ({true} : Finset Bool)ᶜ = {false} := by decide
    simp [rest]; ring
  refine (twoDays fun _ => 0).holidays_needed (fun t _ => ?_) weights one_pos (by norm_num) ?_
  · simp [Year.risk, twoDays, day_risk]
  · rw [Year.calendar_risk]
    simp only [Year.risk, twoDays, day_risk]
    have two : √(2 : ℝ) ≤ 2 := by rw [Real.sqrt_le_left (by norm_num)]; norm_num
    simp only [Fintype.sum_bool]
    norm_num
    rw [← one_div, div_le_div_iff_of_pos_left] <;> first | exact two | positivity

end Example

end PreholidayReturns
