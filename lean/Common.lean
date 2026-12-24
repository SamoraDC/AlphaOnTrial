module

public import Mathlib.MeasureTheory.Integral.Bochner.Set
public import Mathlib.MeasureTheory.Integral.Prod
public import Mathlib.Algebra.BigOperators.Field

/-!
# Facts used by several studies

* `active_returns_sum_to_zero`, `gain_is_paid_by_the_others`: whoever beats the market is
  paid by the other holders, to the cent (Sharpe, 1991, "The Arithmetic of Active Management").
* `noise_above_threshold_nonneg`, `published_estimates_overstate`: among estimates that pass a
  threshold the errors are positive on average, so later data look worse even if nothing changed.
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

end Common
