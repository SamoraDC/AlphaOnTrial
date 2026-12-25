module

public import Common
public import TurnOfTheMonth
public import Mathlib.Probability.Moments.Variance

/-!
# Lakonishok and Smidt (1988) after the sample: when four days are enough

A rule that holds the market only on a few days gives up a part of the premium and avoids a part of the swings. Which part is larger decides
everything. The first two theorems say this for any distribution of returns and any choice of days, if the market and the rule earn more than bills on
average: when the rule beats holding always, and when the other days are worth holding at all. The next two say what can be concluded when a pattern
moves inside the month: how much of the pressure on the price left a fixed window, and when "the four days minus four average days" measures this
pressure. The last puts the measured months on the two sides.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset Filter Topology

namespace TurnOfTheMonthOutcome

section Sharpe

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω}

/-- Average return above bills over its standard deviation. -/
noncomputable def sharpe (μ : Measure Ω) (X : Ω → ℝ) : ℝ := (∫ ω, X ω ∂μ) / √(Var[X; μ])

/-- The rule keeps a larger share of the premium than of the swings. `swing` and `mean` belong to the rule, `swingAll` and `meanAll` to
the market held always; `cost` is what the rule pays for its trades. -/
def KeepsMoreThanItSwings (swing swingAll mean cost meanAll : ℝ) : Prop := swing / swingAll < (mean - cost) / meanAll

/-- **When a calendar rule beats holding always.** `all` is the return of the market over a month and `chosen` its return on the days of the rule, in
any relation to each other and with any distribution; the market earns more than bills on average (`premium`). After costs the rule has the higher
Sharpe ratio exactly when it keeps a larger share of the premium than of the swings. -/
theorem rule_wins_iff [IsProbabilityMeasure μ] {chosen all : Ω → ℝ} (cost : ℝ) (hc : MemLp chosen 2 μ) (premium : 0 < ∫ ω, all ω ∂μ)
    (swings : 0 < Var[chosen; μ]) (swings_all : 0 < Var[all; μ]) :
    sharpe μ all < sharpe μ (fun ω => chosen ω - cost) ↔
      KeepsMoreThanItSwings √(Var[chosen; μ]) √(Var[all; μ]) (∫ ω, chosen ω ∂μ) cost (∫ ω, all ω ∂μ) := by
  have mean : ∫ ω, (chosen ω - cost) ∂μ = (∫ ω, chosen ω ∂μ) - cost := by
    rw [integral_sub (hc.integrable one_le_two) (integrable_const _)]; simp
  rw [sharpe, sharpe, mean, variance_sub_const hc.aestronglyMeasurable, KeepsMoreThanItSwings,
    div_lt_div_iff₀ (Real.sqrt_pos.2 swings_all) (Real.sqrt_pos.2 swings), div_lt_div_iff₀ (Real.sqrt_pos.2 swings_all) premium, mul_comm]

/-- **The yardstick when all days are alike.** If every trading day swings by the same amount and the days are unrelated to each other, the rule keeps
the square root of its share of the days as its share of the swings: 4 of 21 days carry 44 percent, so they must earn more than 44 percent of the
month after costs. -/
theorem days_alike {Day : Type*} [DecidableEq Day] [IsProbabilityMeasure μ] {day : Day → Ω → ℝ} {month rule : Finset Day} (inside : rule ⊆ month)
    (h : ∀ d ∈ month, MemLp (day d) 2 μ) {v : ℝ} (moves : 0 < v) (alike : ∀ d ∈ month, Var[day d; μ] = v)
    (apart : ∀ d ∈ month, ∀ e ∈ month, d ≠ e → cov[day d, day e; μ] = 0) :
    √(Var[∑ d ∈ rule, day d; μ]) / √(Var[∑ d ∈ month, day d; μ]) = √((#rule : ℝ) / #month) := by
  have sum (s : Finset Day) (hs : s ⊆ month) : Var[∑ d ∈ s, day d; μ] = #s * v := by
    rw [variance_sum' fun d hd => h d (hs hd), ← nsmul_eq_mul, ← Finset.sum_const]
    refine Finset.sum_congr rfl fun d hd => ?_
    rw [Finset.sum_eq_single_of_mem d hd fun e he other => apart d (hs hd) e (hs he) other.symm,
      covariance_self (h d (hs hd)).aemeasurable, alike d (hs hd)]
  rw [sum rule inside, sum month subset_rfl, ← Real.sqrt_div (by positivity), mul_div_mul_right _ _ moves.ne']

/-- The other days earn more than the hurdle set by their covariance with the chosen days. `mean` and `variance` belong to the chosen days, `other` is
the average return of the other days and `joint` the covariance of the two. -/
def OtherDaysPay (mean variance other joint : ℝ) : Prop := joint * mean < other * variance

/-- **When the other days are worth holding.** Some amount of money on the other days raises the Sharpe ratio of a rule that earns something exactly
when they earn more than the hurdle set by their covariance with the chosen days. If the two parts of the month are unrelated, this means: as soon as
they earn anything. -/
theorem other_days_worth_holding_iff [IsProbabilityMeasure μ] {chosen others : Ω → ℝ} (hc : MemLp chosen 2 μ) (ho : MemLp others 2 μ)
    (gain : 0 < ∫ ω, chosen ω ∂μ) (swings : 0 < Var[chosen; μ]) :
    (∃ size > (0 : ℝ), sharpe μ chosen < sharpe μ (chosen + size • others)) ↔
      OtherDaysPay (∫ ω, chosen ω ∂μ) (Var[chosen; μ]) (∫ ω, others ω ∂μ) (cov[chosen, others; μ]) := by
  have mean (c : ℝ) : ∫ ω, (chosen + c • others) ω ∂μ = (∫ ω, chosen ω ∂μ) + c * ∫ ω, others ω ∂μ := by
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    rw [integral_add (hc.integrable one_le_two) ((ho.integrable one_le_two).const_mul c), integral_const_mul]
  have var (c : ℝ) : Var[chosen + c • others; μ] = Var[chosen; μ] + 2 * (c * cov[chosen, others; μ]) + c ^ 2 * Var[others; μ] := by
    rw [variance_add hc (ho.const_smul c), covariance_smul_right, variance_smul]
  -- the variance of a mix of the two is never below zero, which bounds their covariance
  have bound : cov[chosen, others; μ] ^ 2 ≤ Var[chosen; μ] * Var[others; μ] := by
    have square := var (-(cov[chosen, others; μ] / Var[others; μ]))
    have other := variance_nonneg others μ
    rcases other.eq_or_lt with none | some
    · by_contra far
      have line := var (-((Var[chosen; μ] + 1) / (2 * cov[chosen, others; μ])))
      have nonzero : cov[chosen, others; μ] ≠ 0 := fun zero => far (by rw [zero, ← none]; simp)
      have still := variance_nonneg (chosen + (-((Var[chosen; μ] + 1) / (2 * cov[chosen, others; μ]))) • others) μ
      rw [line, ← none] at still
      have cancel : 2 * (-((Var[chosen; μ] + 1) / (2 * cov[chosen, others; μ])) * cov[chosen, others; μ]) = -(Var[chosen; μ] + 1) := by
        field_simp
      rw [cancel] at still
      linarith
    · have still := variance_nonneg (chosen + (-(cov[chosen, others; μ] / Var[others; μ])) • others) μ
      rw [square] at still
      have simple : Var[chosen; μ] + 2 * (-(cov[chosen, others; μ] / Var[others; μ]) * cov[chosen, others; μ])
          + (-(cov[chosen, others; μ] / Var[others; μ])) ^ 2 * Var[others; μ]
          = (Var[chosen; μ] * Var[others; μ] - cov[chosen, others; μ] ^ 2) / Var[others; μ] := by field_simp; ring
      rw [simple] at still
      have := (div_nonneg_iff.mp still).resolve_right fun h => absurd h.2 (not_le.mpr some)
      linarith [this.1]
  unfold OtherDaysPay
  simp only [sharpe, mean, var]
  generalize (∫ ω, chosen ω ∂μ) = m at *
  generalize (∫ ω, others ω ∂μ) = v at *
  generalize Var[chosen; μ] = a at *
  generalize Var[others; μ] = b at *
  generalize cov[chosen, others; μ] = k at *
  constructor
  · rintro ⟨c, positive, better⟩
    by_contra poor
    rw [not_lt] at poor
    have base : 0 < m / √a := div_pos gain (Real.sqrt_pos.2 swings)
    have up := base.trans better
    have var_pos : 0 < a + 2 * (c * k) + c ^ 2 * b := by
      by_contra none
      rw [Real.sqrt_eq_zero_of_nonpos (not_lt.mp none), div_zero] at up
      exact lt_irrefl 0 up
    have mean_pos : 0 < m + c * v := (div_pos_iff_of_pos_right (Real.sqrt_pos.2 var_pos)).mp up
    rw [div_lt_div_iff₀ (Real.sqrt_pos.2 swings) (Real.sqrt_pos.2 var_pos),
      ← pow_lt_pow_iff_left₀ (by positivity) (by positivity) two_ne_zero, mul_pow, mul_pow,
        Real.sq_sqrt var_pos.le, Real.sq_sqrt swings.le] at better
    -- a times the variance of the mix is at least (a + c k) squared, and a + c k is at least a times the mean of the mix over m
    have large : (a + c * k) ^ 2 ≤ a * (a + 2 * (c * k) + c ^ 2 * b) := by nlinarith [mul_le_mul_of_nonneg_left bound (sq_nonneg c)]
    have more : a * (m + c * v) ≤ m * (a + c * k) := by nlinarith
    have low : (a * (m + c * v)) ^ 2 ≤ (m * (a + c * k)) ^ 2 := pow_le_pow_left₀ (by positivity) more 2
    have : a * ((m + c * v) ^ 2 * a) ≤ a * (m ^ 2 * (a + 2 * (c * k) + c ^ 2 * b)) := by
      calc a * ((m + c * v) ^ 2 * a) = (a * (m + c * v)) ^ 2 := by ring
        _ ≤ (m * (a + c * k)) ^ 2 := low
        _ = m ^ 2 * (a + c * k) ^ 2 := by ring
        _ ≤ m ^ 2 * (a * (a + 2 * (c * k) + c ^ 2 * b)) := mul_le_mul_of_nonneg_left large (sq_nonneg m)
        _ = a * (m ^ 2 * (a + 2 * (c * k) + c ^ 2 * b)) := by ring
    exact absurd (le_of_mul_le_mul_left this swings) (not_le.mpr better)
  · intro rich
    have near (f : ℝ → ℝ) (hf : Continuous f) (h0 : 0 < f 0) : ∀ᶠ c in 𝓝[>] (0 : ℝ), 0 < f c :=
      (hf.continuousAt.eventually (lt_mem_nhds h0)).filter_mono nhdsWithin_le_nhds
    have e1 := near (fun c => a + 2 * (c * k) + c ^ 2 * b) (by fun_prop) (by simpa using swings)
    have e2 := near (fun c => m + c * v) (by fun_prop) (by simpa using gain)
    have e3 := near (fun c => 2 * m * (v * a - k * m) + c * (v ^ 2 * a - m ^ 2 * b)) (by fun_prop) (by simp; nlinarith)
    obtain ⟨c, ⟨⟨var_pos, mean_pos⟩, step⟩, positive⟩ := (((e1.and e2).and e3).and self_mem_nhdsWithin).exists
    have positive : 0 < c := positive
    refine ⟨c, positive, ?_⟩
    rw [div_lt_div_iff₀ (Real.sqrt_pos.2 swings) (Real.sqrt_pos.2 var_pos),
      ← pow_lt_pow_iff_left₀ (by positivity) (by positivity) two_ne_zero, mul_pow, mul_pow, Real.sq_sqrt var_pos.le, Real.sq_sqrt swings.le]
    nlinarith [mul_pos positive step]

/-- Both sides of the condition occur: a rule that swings, next to other days with a sure gain (worth holding) or without any (not worth
holding). -/
example : ∃ (chosen : ℝ → ℝ), MemLp chosen 2 (gaussianReal 1 1) ∧ 0 < ∫ x, chosen x ∂(gaussianReal 1 1) ∧ 0 < Var[chosen; gaussianReal 1 1] ∧
    OtherDaysPay (∫ x, chosen x ∂(gaussianReal 1 1)) (Var[chosen; gaussianReal 1 1]) (∫ _, (1 : ℝ) ∂(gaussianReal 1 1))
      (cov[chosen, fun _ => (1 : ℝ); gaussianReal 1 1]) ∧
    ¬ OtherDaysPay (∫ x, chosen x ∂(gaussianReal 1 1)) (Var[chosen; gaussianReal 1 1]) (∫ _, (0 : ℝ) ∂(gaussianReal 1 1))
      (cov[chosen, fun _ => (0 : ℝ); gaussianReal 1 1]) := by
  refine ⟨fun x => x, memLp_id_gaussianReal 2, ?_, ?_, ?_, ?_⟩ <;>
    simp [OtherDaysPay, integral_id_gaussianReal, variance_fun_id_gaussianReal, covariance_const_right]

end Sharpe

section Shift

open TurnOfTheMonth

/-- **What a window loses to other days, the other days gain.** `C` and `E` are two months of the same length in which people with fixed payment
dates, and those who trade ahead of them, press on the price in any two ways. The other days of the month improve by what the chosen days lose, plus
the extra rise of the market's value over the whole month. So a mere move of the trades leaves the month as it was. -/
theorem rest_gains_what_the_window_loses (C E : PaymentCycle) (length : E.days = C.days) {window : Finset ℕ} (inside : window ⊆ range C.days) :
    E.gain (range C.days \ window) - C.gain (range C.days \ window) =
      (C.gain window - E.gain window) + ((E.value C.days - E.value 0) - (C.value C.days - C.value 0)) := by
  have month (D : PaymentCycle) : D.gain (range D.days) = D.value D.days - D.value 0 := by
    rw [PaymentCycle.gain, Finset.sum_range_sub, PaymentCycle.price, PaymentCycle.price, D.closes]; ring
  have parts (D : PaymentCycle) : D.gain (range C.days \ window) + D.gain window = D.gain (range C.days) := Finset.sum_sdiff inside
  have later := month E
  rw [length] at later
  linarith [parts C, parts E, month C]

/-- What the trades of the people with fixed dates, and of those who come before them, add to the price on the chosen days. -/
def push (C : PaymentCycle) (chosen : Finset ℕ) : ℝ := ∑ t ∈ chosen, (C.pressure (C.holding (t + 1)) - C.pressure (C.holding t))

/-- How much the value of the market rises on the chosen days. -/
def rise (C : PaymentCycle) (chosen : Finset ℕ) : ℝ := ∑ t ∈ chosen, (C.value (t + 1) - C.value t)

theorem gain_eq (C : PaymentCycle) (chosen : Finset ℕ) : C.gain chosen = rise C chosen + push C chosen := by
  rw [PaymentCycle.gain, rise, push, ← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun t _ => by simp only [PaymentCycle.price]; ring

/-- Over the whole month the trades cancel: whatever they push up they let fall again. -/
theorem push_month (C : PaymentCycle) : push C (range C.days) = 0 := by
  rw [push, Finset.sum_range_sub fun t => C.pressure (C.holding t), C.closes, sub_self]

/-- **How much moved.** The other days get back in full the pressure that left the window, whether it moved there or only became smaller. It is what
the window lost plus the extra rise of value on its days: when the market rises faster than before, the loss of the window alone shows too little of
the move. -/
theorem what_moved (C E : PaymentCycle) (length : E.days = C.days) {window : Finset ℕ} (inside : window ⊆ range C.days) :
    push E (range C.days \ window) - push C (range C.days \ window) = push C window - push E window ∧
      push C window - push E window = (C.gain window - E.gain window) + (rise E window - rise C window) := by
  have parts (D : PaymentCycle) : push D (range C.days \ window) + push D window = push D (range C.days) := Finset.sum_sdiff inside
  have later := push_month E
  rw [length] at later
  constructor
  · linarith [parts C, parts E, push_month C]
  · rw [gain_eq, gain_eq]; ring

/-- **What the main measure sees.** If value rises by the same amount on every day of the month, the gain of the chosen days minus that of the same
number of average days is exactly the pressure on them. -/
theorem excess_is_pressure (C : PaymentCycle) {window : Finset ℕ} (inside : window ⊆ range C.days) (some_day : 0 < C.days) {v : ℝ}
    (even : ∀ t ∈ range C.days, C.value (t + 1) - C.value t = v) :
    C.gain window - #window / C.days * C.gain (range C.days) = push C window := by
  have same (s : Finset ℕ) (hs : s ⊆ range C.days) : rise C s = #s * v := by
    rw [rise, Finset.sum_congr rfl fun t ht => even t (hs ht), Finset.sum_const, nsmul_eq_mul]
  have days : (C.days : ℝ) ≠ 0 := by positivity
  rw [gain_eq, gain_eq, push_month, same window inside, same _ subset_rfl, Finset.card_range]
  field_simp
  ring

/-- Two such months exist: value stands still, and the same share is bought a day earlier. The window on the second day loses 1 and the rest
gains 1. -/
example : ∃ C E : PaymentCycle, E.days = C.days ∧ C.gain {1} = 1 ∧ E.gain {1} = 0 ∧
    C.gain (range C.days \ {1}) = -1 ∧ E.gain (range C.days \ {1}) = 0 := by
  refine ⟨⟨3, fun t => if t = 2 then 1 else 0, fun _ => 0, id, monotone_id, by simp⟩,
    ⟨3, fun t => if t = 1 then 1 else if t = 2 then 1 else 0, fun _ => 0, id, monotone_id, by simp⟩, rfl, ?_, ?_, ?_, ?_⟩ <;>
  · have rest : range 3 \ {1} = {0, 2} := by decide
    simp [PaymentCycle.gain, PaymentCycle.price, rest]

end Shift

section Measured

/-! The US market with dividends, in percent a year above bills, and the Dow, in percent a month. -/

-- measured: strategies[Window = Sample; Strategy = Always in the market][Above bills % per year]
noncomputable def allBefore : ℝ := 7.47171
-- measured: strategies[Window = Sample; Strategy = Always in the market][Volatility % per year]
noncomputable def swingAllBefore : ℝ := 19.6562
-- measured: strategies[Window = Sample; Strategy = Four days, bills otherwise][Above bills % per year]
noncomputable def fourBefore : ℝ := 7.17346
-- measured: strategies[Window = Sample; Strategy = Four days, bills otherwise][Volatility % per year]
noncomputable def swingFourBefore : ℝ := 7.00524
-- measured: strategies[Window = Sample; Strategy = Other days, bills otherwise][Above bills % per year]
noncomputable def othersBefore : ℝ := 0.298248
-- measured: strategies[Window = Sample; Strategy = Other days, bills otherwise][Volatility % per year]
noncomputable def swingOthersBefore : ℝ := 17.8097
-- measured: strategies[Window = After the sample; Strategy = Always in the market][Above bills % per year]
noncomputable def allAfter : ℝ := 9.14182
-- measured: strategies[Window = After the sample; Strategy = Always in the market][Volatility % per year]
noncomputable def swingAllAfter : ℝ := 15.3398
-- measured: strategies[Window = After the sample; Strategy = Four days, bills otherwise][Above bills % per year]
noncomputable def fourAfter : ℝ := 4.55975
-- measured: strategies[Window = After the sample; Strategy = Four days, bills otherwise][Volatility % per year]
noncomputable def swingFourAfter : ℝ := 7.33412
-- measured: strategies[Window = After the sample; Strategy = Other days, bills otherwise][Above bills % per year]
noncomputable def othersAfter : ℝ := 4.58207
-- measured: strategies[Window = After the sample; Strategy = Other days, bills otherwise][Volatility % per year]
noncomputable def swingOthersAfter : ℝ := 14.3646
-- measured: sums[Measure = Plain changes; Window = Sample][Four days %]
noncomputable def windowBefore : ℝ := 0.497323
-- measured: sums[Measure = Plain changes; Window = After the sample][Four days %]
noncomputable def windowAfter : ℝ := 0.343849
-- measured: sums[Measure = Plain changes; Window = Sample][Other days %]
noncomputable def restBefore : ℝ := 0.0223221
-- measured: sums[Measure = Plain changes; Window = After the sample][Other days %]
noncomputable def restAfter : ℝ := 0.469028
-- measured: turn_excess.in_sample.estimate
noncomputable def excessBefore : ℝ := 0.409329
-- measured: turn_excess.after_sample.estimate
noncomputable def excessAfter : ℝ := 0.189765

/-- The assumed cost of the rule in percent a year: twelve round trips of 0.10 percent. -/
noncomputable def costs : ℝ := 12 * 0.10

/-- The covariance of two parts of the month, from their volatilities and that of the whole. -/
noncomputable def jointly (part other whole : ℝ) : ℝ := (whole ^ 2 - part ^ 2 - other ^ 2) / 2

theorem covariance_from_volatilities {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsFiniteMeasure μ] {X Y : Ω → ℝ}
    (hX : MemLp X 2 μ) (hY : MemLp Y 2 μ) : jointly √(Var[X; μ]) √(Var[Y; μ]) √(Var[X + Y; μ]) = cov[X, Y; μ] := by
  rw [jointly, Real.sq_sqrt (variance_nonneg _ _), Real.sq_sqrt (variance_nonneg _ _), Real.sq_sqrt (variance_nonneg _ _), variance_add hX hY]
  ring

/-- **What went wrong.** With the measured averages and volatilities taken as the true ones: after costs the rule kept more of the premium
than of the swings in the sample and no longer does; the other days were not worth holding then and are now. What the four days of
the Dow lost is a little more than a third of what the other days gained; the pressure that left them, if value rises evenly over the month
(`excess_is_pressure`), is a little less than half of it. -/
theorem the_other_days_pay_again :
    (KeepsMoreThanItSwings swingFourBefore swingAllBefore fourBefore costs allBefore ∧
      ¬ KeepsMoreThanItSwings swingFourAfter swingAllAfter fourAfter costs allAfter) ∧
    (¬ OtherDaysPay fourBefore (swingFourBefore ^ 2) othersBefore (jointly swingFourBefore swingOthersBefore swingAllBefore) ∧
      OtherDaysPay fourAfter (swingFourAfter ^ 2) othersAfter (jointly swingFourAfter swingOthersAfter swingAllAfter)) ∧
    (restAfter - restBefore) / 3 < windowBefore - windowAfter ∧ excessBefore - excessAfter < (restAfter - restBefore) / 2 := by
  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, ?_, ?_⟩ <;>
    norm_num [KeepsMoreThanItSwings, OtherDaysPay, jointly, costs, allBefore, swingAllBefore, fourBefore, swingFourBefore, othersBefore, swingOthersBefore,
      allAfter, swingAllAfter, fourAfter, swingFourAfter, othersAfter, swingOthersAfter, windowBefore, windowAfter, restBefore, restAfter,
      excessBefore, excessAfter]

end Measured

end TurnOfTheMonthOutcome
