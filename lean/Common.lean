module

public import Mathlib.MeasureTheory.Integral.Bochner.Set
public import Mathlib.MeasureTheory.Integral.Prod
public import Mathlib.Algebra.BigOperators.Field
public import Mathlib.Analysis.SpecificLimits.Basic
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Positivity

/-!
# Facts used by several studies

* `active_returns_sum_to_zero`, `gain_is_paid_by_the_others`: whoever beats the market is
  paid by the other holders, to the cent (Sharpe, 1991, "The Arithmetic of Active Management").
* `noise_above_threshold_nonneg`, `published_estimates_overstate`: among estimates that pass a
  threshold the errors are positive on average, so later data look worse even if nothing changed.
* `filled_orders_earn_less`: when orders are filled less often just before the price moves in their favour, the
  filled ones earn less than all of them. A test that fills every order is too good.
* `equilibrium`, `gap_left`, `competition_leaves_the_cost`: traders who compete for the same gap close it down to
  their cost and no further. An effect can stay visible before costs and pay nothing after them.
-/

@[expose] public section

open MeasureTheory

namespace Common

section Accounting

variable {Investor Asset : Type*} [Fintype Investor] [Fintype Asset]

/-- Return of a portfolio with weights `h` when the assets return `r`. -/
def portfolioReturn (h r : Asset → ℝ) : ℝ := ∑ a, h a * r a

/-- If the investors together hold the market, the wealth-weighted sum of their returns above
the market is zero, whatever the assets return. `w i` is the share of all wealth owned by `i`. -/
theorem active_returns_sum_to_zero (w : Investor → ℝ) (h : Investor → Asset → ℝ) (m r : Asset → ℝ)
    (total : ∑ i, w i = 1) (clearing : ∀ a, ∑ i, w i * h i a = m a) :
    ∑ i, w i * (portfolioReturn (h i) r - portfolioReturn m r) = 0 := by
  have swap : ∑ i, w i * portfolioReturn (h i) r = portfolioReturn m r := by
    simp only [portfolioReturn, Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [← clearing a, Finset.sum_mul]
    exact Finset.sum_congr rfl fun i _ => by ring
  simp only [mul_sub, Finset.sum_sub_distrib, swap, ← Finset.sum_mul, total, one_mul, sub_self]

/-- What one investor earns above the market equals what all the others earn below it. -/
theorem gain_is_paid_by_the_others [DecidableEq Investor] (w : Investor → ℝ) (h : Investor → Asset → ℝ)
    (m r : Asset → ℝ) (total : ∑ i, w i = 1) (clearing : ∀ a, ∑ i, w i * h i a = m a) (winner : Investor) :
    w winner * (portfolioReturn (h winner) r - portfolioReturn m r)
      = ∑ i ∈ Finset.univ.erase winner, w i * (portfolioReturn m r - portfolioReturn (h i) r) := by
  have zero := active_returns_sum_to_zero w h m r total clearing
  rw [← Finset.add_sum_erase _ _ (Finset.mem_univ winner)] at zero
  have flip : ∑ i ∈ Finset.univ.erase winner, w i * (portfolioReturn m r - portfolioReturn (h i) r)
      = -∑ i ∈ Finset.univ.erase winner, w i * (portfolioReturn (h i) r - portfolioReturn m r) := by
    rw [← Finset.sum_neg_distrib]
    exact Finset.sum_congr rfl fun i _ => by ring
  rw [flip]
  linarith

end Accounting

section Selection

/-- Noise with mean zero, looked at only when it exceeds a threshold, has a nonnegative mean. -/
theorem noise_above_threshold_nonneg (noise : Measure ℝ) [IsProbabilityMeasure noise]
    (integrable : Integrable (fun e => e) noise) (centred : ∫ e, e ∂noise = 0) (threshold : ℝ) :
    0 ≤ ∫ e in Set.Ioi threshold, e ∂noise := by
  rcases le_or_gt 0 threshold with h | h
  · exact setIntegral_nonneg measurableSet_Ioi fun e he => (h.trans_lt he).le
  · have split := integral_add_compl (measurableSet_Ioi (a := threshold)) integrable
    have below : ∫ e in (Set.Ioi threshold)ᶜ, e ∂noise ≤ 0 :=
      setIntegral_nonpos measurableSet_Ioi.compl fun e he => by
        simp only [Set.mem_compl_iff, Set.mem_Ioi, not_lt] at he
        exact he.trans h.le
    linarith

/-- True effects `t` and errors `e` are independent and a study is published when its estimate
`t + e` exceeds a threshold. Then published estimates are, on average, at least the true effects
behind them: a later, unselected sample shows less although no effect has changed. -/
theorem published_estimates_overstate (effects noise : Measure ℝ) [IsProbabilityMeasure effects]
    [IsProbabilityMeasure noise] (effects_integrable : Integrable (fun t => t) effects)
    (noise_integrable : Integrable (fun e => e) noise) (centred : ∫ e, e ∂noise = 0) (threshold : ℝ) :
    ∫ x in {x : ℝ × ℝ | threshold < x.1 + x.2}, x.1 ∂(effects.prod noise)
      ≤ ∫ x in {x : ℝ × ℝ | threshold < x.1 + x.2}, (x.1 + x.2) ∂(effects.prod noise) := by
  have measurable : MeasurableSet {x : ℝ × ℝ | threshold < x.1 + x.2} :=
    measurableSet_lt measurable_const (measurable_fst.add measurable_snd)
  have first : Integrable (fun x : ℝ × ℝ => x.1) (effects.prod noise) := effects_integrable.comp_fst noise
  have second : Integrable (fun x : ℝ × ℝ => x.2) (effects.prod noise) := noise_integrable.comp_snd effects
  rw [integral_add first.integrableOn second.integrableOn]
  refine le_add_of_nonneg_right ?_
  rw [← integral_indicator measurable, integral_prod _ (second.indicator measurable)]
  refine integral_nonneg fun t => ?_
  have slice : (fun e => Set.indicator {x : ℝ × ℝ | threshold < x.1 + x.2} (fun x => x.2) (t, e))
      = Set.indicator (Set.Ioi (threshold - t)) (fun e => e) := by
    funext e
    simp only [Set.indicator, Set.mem_ofPred_eq, Set.mem_Ioi, sub_lt_iff_lt_add']
  simp only [slice, integral_indicator measurableSet_Ioi]
  exact noise_above_threshold_nonneg noise noise_integrable centred _

end Selection

section Fills

/-- Two functions of the same random price move, one rising and one falling, are negatively related. -/
theorem falling_against_rising (move : Measure ℝ) [IsProbabilityMeasure move] {gain fill : ℝ → ℝ}
    (rising : Monotone gain) (falling : Antitone fill) (gain_int : Integrable gain move)
    (fill_int : Integrable fill move) (both_int : Integrable (fun r => gain r * fill r) move) :
    ∫ r, gain r * fill r ∂move ≤ (∫ r, gain r ∂move) * ∫ r, fill r ∂move := by
  have sign : ∀ x : ℝ × ℝ, (gain x.1 - gain x.2) * (fill x.1 - fill x.2) ≤ 0 := fun x => by
    rcases le_total x.1 x.2 with h | h
    · exact mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.2 (rising h)) (sub_nonneg.2 (falling h))
    · exact mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.2 (rising h)) (sub_nonpos.2 (falling h))
  have a : Integrable (fun x : ℝ × ℝ => gain x.1 * fill x.1) (move.prod move) := both_int.comp_fst move
  have b : Integrable (fun x : ℝ × ℝ => gain x.2 * fill x.2) (move.prod move) := both_int.comp_snd move
  have c : Integrable (fun x : ℝ × ℝ => gain x.1 * fill x.2) (move.prod move) := gain_int.mul_prod fill_int
  have d : Integrable (fun x : ℝ × ℝ => fill x.1 * gain x.2) (move.prod move) := fill_int.mul_prod gain_int
  have total : ∫ x : ℝ × ℝ, (gain x.1 - gain x.2) * (fill x.1 - fill x.2) ∂(move.prod move)
      = 2 * ((∫ r, gain r * fill r ∂move) - (∫ r, gain r ∂move) * ∫ r, fill r ∂move) := by
    have expand : (fun x : ℝ × ℝ => (gain x.1 - gain x.2) * (fill x.1 - fill x.2))
        = ((fun x : ℝ × ℝ => gain x.1 * fill x.1) + fun x : ℝ × ℝ => gain x.2 * fill x.2)
          - ((fun x : ℝ × ℝ => gain x.1 * fill x.2) + fun x : ℝ × ℝ => fill x.1 * gain x.2) := by
      funext x
      simp only [Pi.sub_apply, Pi.add_apply]
      ring
    rw [expand, integral_sub' (a.add b) (c.add d), integral_add' a b, integral_add' c d,
      integral_fun_fst (fun r => gain r * fill r), integral_fun_snd (fun r => gain r * fill r),
      integral_prod_mul gain fill, integral_prod_mul fill gain]
    simp only [probReal_univ, one_smul]
    ring
  have := integral_nonpos (μ := move.prod move) (f := fun x : ℝ × ℝ => (gain x.1 - gain x.2) * (fill x.1 - fill x.2)) sign
  rw [total] at this
  linarith

/-- An order is filled with a chance that falls when the price is about to move in its favour, because others
are faster or because a waiting order is reached only by a move against it. Then the average gain of the
filled orders is at most the average gain of all orders: a test that fills every order is too good. -/
theorem filled_orders_earn_less (move : Measure ℝ) [IsProbabilityMeasure move] {fill : ℝ → ℝ}
    (falling : Antitone fill) (move_int : Integrable (fun r => r) move) (fill_int : Integrable fill move)
    (both_int : Integrable (fun r => r * fill r) move) (some_fills : 0 < ∫ r, fill r ∂move) :
    (∫ r, r * fill r ∂move) / ∫ r, fill r ∂move ≤ ∫ r, r ∂move :=
  (div_le_iff₀ some_fills).2 (falling_against_rising move (gain := fun r => r) monotone_id falling move_int fill_int both_int)

end Fills

section Crowding

/-- Profit of a trader who closes `mine` units of a gap while the others close `others` units. Every unit moves the
price by `impact` and costs `cost`: spread, fee or the price of being fast. -/
def arbitrageProfit (gap cost impact others mine : ℝ) : ℝ := mine * (gap - impact * (others + mine) - cost)

/-- What each of `n` equal traders does in equilibrium. -/
noncomputable def equilibriumTrade (gap cost impact : ℝ) (n : ℕ) : ℝ := (gap - cost) / ((n + 1) * impact)

/-- The part of the gap that they leave. -/
noncomputable def gapLeft (gap cost impact : ℝ) (n : ℕ) : ℝ := gap - impact * (n * equilibriumTrade gap cost impact n)

/-- It is an equilibrium: when the other `n - 1` trade the equilibrium amount, nobody gains by trading another amount. -/
theorem equilibrium (gap cost impact : ℝ) (n : ℕ) (hn : 1 ≤ n) (positive : 0 < impact) (other : ℝ) :
    arbitrageProfit gap cost impact ((n - 1) * equilibriumTrade gap cost impact n) other
      ≤ arbitrageProfit gap cost impact ((n - 1) * equilibriumTrade gap cost impact n) (equilibriumTrade gap cost impact n) := by
  set q := equilibriumTrade gap cost impact n with hq
  have key : gap - cost = (n + 1) * impact * q := by
    rw [hq, equilibriumTrade]; field_simp
  have : arbitrageProfit gap cost impact ((n - 1) * q) q - arbitrageProfit gap cost impact ((n - 1) * q) other
      = impact * (other - q) ^ 2 := by
    unfold arbitrageProfit
    linear_combination (q - other) * key
  nlinarith [mul_nonneg positive.le (sq_nonneg (other - q))]

/-- With `n` traders the gap that is left is the cost plus the rest divided by `n + 1`. -/
theorem gap_left (gap cost impact : ℝ) (n : ℕ) (positive : 0 < impact) :
    gapLeft gap cost impact n = cost + (gap - cost) / (n + 1) := by
  unfold gapLeft equilibriumTrade
  field_simp
  ring

/-- More traders leave less, and the gap falls towards the cost and not towards zero: an effect that is well known
can stay visible for ever before costs and pay nothing after them. -/
theorem competition_leaves_the_cost (gap cost impact : ℝ) (positive : 0 < impact) :
    Filter.Tendsto (gapLeft gap cost impact) Filter.atTop (nhds cost) := by
  have : gapLeft gap cost impact = fun n : ℕ => cost + (gap - cost) / ((n : ℝ) + 1) := by
    funext n; exact gap_left gap cost impact n positive
  rw [this]
  simpa using (tendsto_const_nhds (x := cost)).add
    ((tendsto_const_nhds (x := gap - cost)).div_atTop
      (Filter.tendsto_atTop_add_const_right _ (1 : ℝ) tendsto_natCast_atTop_atTop))

end Crowding

end Common
