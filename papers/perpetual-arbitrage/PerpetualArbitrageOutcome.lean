module

public import Common
public import Mathlib.Algebra.Order.Archimedean.Basic
public import Mathlib.Algebra.Order.BigOperators.Group.Finset
public import Mathlib.Data.Finset.Prod

/-!
# He, Manela, Ross and von Wachter after the sample: when gaps shrink and fees do not

After the sample the gaps were less than half as wide. The gain without costs fell by as much, the gain after costs by far more. The theorems say why
this must be so even for somebody who picks the best moments, on every path of the prices and for any number of contracts.

`step i t` is what the open trade in contract `i` (coin bought, perpetual sold) brings in hour `t`: price moves, funding and interest. It may
have any sign and any pattern. A round trip in contract `i` costs `cost i`. The market of later years is taken to be the old one with every
step multiplied by `k`. That is an assumption: real gaps also became rarer or changed their shape.
-/

@[expose] public section

open Finset

namespace PerpetualArbitrageOutcome

variable {Contract : Type*}

/-- What a round trip `(contract, hour of opening, hour of closing)` brings before costs. -/
def worth (step : Contract → ℕ → ℝ) (trip : Contract × ℕ × ℕ) : ℝ := ∑ t ∈ Ico trip.2.1 trip.2.2, step trip.1 t

/-- Result of a plan, that is of a set of round trips, after costs. -/
def net (step : Contract → ℕ → ℝ) (cost : Contract → ℝ) (plan : Finset (Contract × ℕ × ℕ)) : ℝ :=
  ∑ trip ∈ plan, (worth step trip - cost trip.1)

/-- The gain or loss of every hour is multiplied by `k`. -/
def shrunk (k : ℝ) (step : Contract → ℕ → ℝ) : Contract → ℕ → ℝ := fun i t => k * step i t

theorem worth_shrunk (k : ℝ) (step : Contract → ℕ → ℝ) (trip : Contract × ℕ × ℕ) :
    worth (shrunk k step) trip = k * worth step trip := by simp only [worth, shrunk, mul_sum]

variable [Fintype Contract]

/-- All round trips within `N` hours. -/
def trips (Contract : Type*) [Fintype Contract] (N : ℕ) : Finset (Contract × ℕ × ℕ) := univ ×ˢ range (N + 1) ×ˢ range (N + 1)

open Classical in
/-- All plans that hold at most one position in a contract at a time. The rule of the paper chooses one of them. -/
noncomputable def plans (Contract : Type*) [Fintype Contract] (N : ℕ) : Finset (Finset (Contract × ℕ × ℕ)) :=
  (trips Contract N).powerset.filter fun plan =>
    ∀ p ∈ plan, ∀ q ∈ plan, p ≠ q → p.1 = q.1 → p.2.2 ≤ q.2.1 ∨ q.2.2 ≤ p.2.1

theorem nothing_mem (N : ℕ) : ∅ ∈ plans Contract N := by simp [plans]

/-- The most that anybody can earn within `N` hours, even one who knows all prices in advance. -/
noncomputable def best (step : Contract → ℕ → ℝ) (cost : Contract → ℝ) (N : ℕ) : ℝ :=
  (plans Contract N).sup' ⟨∅, nothing_mem N⟩ (net step cost)

theorem net_le_best {step : Contract → ℕ → ℝ} {cost : Contract → ℝ} {N : ℕ} {plan : Finset (Contract × ℕ × ℕ)}
    (h : plan ∈ plans Contract N) : net step cost plan ≤ best step cost N := le_sup' (net step cost) h

theorem best_nonneg (step : Contract → ℕ → ℝ) (cost : Contract → ℝ) (N : ℕ) : 0 ≤ best step cost N := by
  simpa [net] using net_le_best (step := step) (cost := cost) (nothing_mem N)

/-- **Smaller gaps act like higher fees.** With gains `k` times as large, the best plan earns `k` times what it would have earned in the old
market at a cost of `cost / k`. So after costs at most the share `k` is left, and without costs exactly that share. -/
theorem smaller_gaps_are_higher_fees (step : Contract → ℕ → ℝ) {cost : Contract → ℝ} (N : ℕ) {k : ℝ} (some_left : 0 < k)
    (smaller : k ≤ 1) (fees : ∀ i, 0 ≤ cost i) :
    best (shrunk k step) cost N = k * best step (fun i => cost i / k) N ∧ best (shrunk k step) cost N ≤ k * best step cost N ∧
      best (shrunk k step) (fun _ => 0) N = k * best step (fun _ => 0) N := by
  have same (c : Contract → ℝ) : best (shrunk k step) c N = k * best step (fun i => c i / k) N := by
    have each plan : net (shrunk k step) c plan = k * net step (fun i => c i / k) plan := by
      simp only [net, worth_shrunk, mul_sum]
      exact sum_congr rfl fun p _ => by field_simp
    apply le_antisymm
    · refine sup'_le _ _ fun plan h => ?_
      rw [each]
      exact mul_le_mul_of_nonneg_left (net_le_best h) some_left.le
    · rw [← le_div_iff₀' some_left]
      refine sup'_le _ _ fun plan h => ?_
      rw [le_div_iff₀' some_left, ← each]
      exact net_le_best h
  refine ⟨same cost, ?_, by simpa using same fun _ => 0⟩
  rw [same]
  refine mul_le_mul_of_nonneg_left (sup'_le _ _ fun plan h => ?_) some_left.le
  refine le_trans (sum_le_sum fun p _ => ?_) (net_le_best h)
  have : cost p.1 ≤ cost p.1 / k := le_div_self (fees p.1) some_left smaller
  linarith

open Classical in
/-- The round trips that still bring more than they cost when every gain is multiplied by `k`. -/
noncomputable def occasions (step : Contract → ℕ → ℝ) (cost : Contract → ℝ) (N : ℕ) (k : ℝ) : Finset (Contract × ℕ × ℕ) :=
  (trips Contract N).filter fun trip => cost trip.1 < k * worth step trip

/-- **The condition between gain and loss.** Something is left for somebody exactly when a single round trip of the old market, shrunk to the share
`k`, still brings more than it costs. If none does, no rule, no patience and no foresight helps. And while gaps shrink, opportunities can only
disappear: no trade that was too small before becomes worth its cost. -/
theorem something_left_iff (step : Contract → ℕ → ℝ) (cost : Contract → ℝ) (N : ℕ) (k : ℝ) :
    (0 < best (shrunk k step) cost N ↔ (occasions step cost N k).Nonempty) ∧
      ((∀ i, 0 ≤ cost i) → ∀ less, 0 ≤ less → less ≤ k → occasions step cost N less ⊆ occasions step cost N k) := by
  classical
  refine ⟨⟨fun h => ?_, ?_⟩, fun fees less hless smaller p hp => ?_⟩
  · by_contra none
    rw [not_nonempty_iff_eq_empty, occasions, filter_eq_empty_iff] at none
    refine absurd h (not_lt.2 (sup'_le _ _ fun plan inside => sum_nonpos fun p hp => ?_))
    have := none (mem_powerset.1 (mem_filter.1 inside).1 hp)
    rw [worth_shrunk]
    linarith
  · rintro ⟨p, h⟩
    obtain ⟨hp, pays⟩ := mem_filter.1 h
    have single : {p} ∈ plans Contract N := by
      simp only [plans, mem_filter, mem_powerset, singleton_subset_iff, mem_singleton]
      exact ⟨hp, fun a ha b hb different _ => absurd (ha.trans hb.symm) different⟩
    refine lt_of_lt_of_le ?_ (net_le_best single)
    simp only [net, sum_singleton, worth_shrunk]
    linarith
  · obtain ⟨hp, pays⟩ := mem_filter.1 hp
    refine mem_filter.2 ⟨hp, pays.trans_le (mul_le_mul_of_nonneg_right smaller ?_)⟩
    by_contra negative
    linarith [fees p.1, mul_nonpos_of_nonneg_of_nonpos hless (not_le.1 negative).le]

/-- A price that jumps up and down by `c`, hour by hour: from any hour to any later one it gains at most `c`. -/
theorem noise_brings_at_most (c : ℝ) (hc : 0 ≤ c) (a b : ℕ) : ∑ t ∈ Ico a b, (if Even t then c else -c) ≤ c := by
  have total (n : ℕ) : ∑ t ∈ range n, (if Even t then c else -c) = if Even n then 0 else c := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [sum_range_succ, ih]
      by_cases h : Even n <;> simp [h, Nat.even_add_one]
  rcases le_total a b with h | h
  · rw [sum_Ico_eq_sub _ h, total, total]
    split_ifs <;> linarith
  · rw [Ico_eq_empty_of_le h]
    simpa using hc

/-- **A gain without costs proves nothing.** Whatever the fees, there is a market in which a backtest without costs earns more than any sum
you name, and in which nobody can earn anything after them: many small gaps, none wider than its fee. -/
theorem noise_alone [Nonempty Contract] {cost : Contract → ℝ} (fees : ∀ i, 0 < cost i) (sum : ℝ) :
    ∃ (N : ℕ) (step : Contract → ℕ → ℝ), sum ≤ best step (fun _ => 0) N ∧ best step cost N = 0 := by
  classical
  obtain ⟨i⟩ := ‹Nonempty Contract›
  obtain ⟨n, hn⟩ := exists_nat_ge (sum / cost i)
  let step : Contract → ℕ → ℝ := fun j t => if Even t then cost j else -cost j
  refine ⟨2 * n, step, ?_, le_antisymm (sup'_le _ _ fun plan _ => sum_nonpos fun p _ => ?_) (best_nonneg _ _ _)⟩
  · let trip : ℕ → Contract × ℕ × ℕ := fun j => (i, 2 * j, 2 * j + 1)
    have inj : Function.Injective trip := fun a b h => by
      have : 2 * a = 2 * b := congrArg (fun p : Contract × ℕ × ℕ => p.2.1) h
      omega
    have inside : (range n).image trip ∈ plans Contract (2 * n) := by
      simp only [plans, mem_filter, mem_powerset]
      constructor
      · intro p hp
        obtain ⟨j, hj, rfl⟩ := mem_image.1 hp
        have := mem_range.1 hj
        simp only [trips, trip, mem_product, mem_univ, mem_range, true_and]
        omega
      · intro p hp q hq different _
        obtain ⟨a, _, rfl⟩ := mem_image.1 hp
        obtain ⟨b, _, rfl⟩ := mem_image.1 hq
        have : a ≠ b := fun h => different (h ▸ rfl)
        simp only [trip]
        omega
    refine le_trans ?_ (net_le_best inside)
    rw [net, sum_image fun a _ b _ h => inj h]
    have each j : worth step (trip j) - 0 = cost i := by simp [worth, trip, step]
    simp only [each, sum_const, card_range, nsmul_eq_mul]
    exact (div_le_iff₀ (fees i)).1 hn
  · have := noise_brings_at_most (cost p.1) (fees p.1).le p.2.1 p.2.2
    exact sub_nonpos.2 this

/-! ### What was measured, in percent a year unless another unit is named -/

-- measured: gap.in_sample.estimate
noncomputable def gapBefore : ℝ := 82.7596
-- measured: gap.after_sample.estimate
noncomputable def gapLater : ℝ := 36.5956
-- measured: delay[Days = in sample; Minutes waited = 0][Without costs %]
noncomputable def freeBefore : ℝ := 111.514
-- measured: delay[Days = later; Minutes waited = 0][Without costs %]
noncomputable def freeLater : ℝ := 52.446
-- measured: delay[Days = in sample; Minutes waited = 0][Maker fees %]
noncomputable def makerBefore : ℝ := 25.941
-- measured: delay[Days = later; Minutes waited = 0][Maker fees %]
noncomputable def makerLater : ℝ := 1.82806
-- measured: taker.in_sample.net.estimate
noncomputable def takerBefore : ℝ := 8.64555
-- measured: taker.after_sample.net.estimate
noncomputable def takerLater : ℝ := 0.231046

-- measured: clients[Days = in sample; Client = maker, fees of the paper, every order filled][Trades per year]
/-- Openings per year in all five coins together, at maker fees. -/
noncomputable def openingsBefore : ℝ := 296.787
-- measured: clients[Days = later; Client = maker, fees of the paper, every order filled][Trades per year]
noncomputable def openingsLater : ℝ := 16.8913
-- measured: horizon[Days = in sample; Hours held = 168][Together bp]
/-- What an opening brought when it was held for one week, in basis points before costs. -/
noncomputable def weekBefore : ℝ := 56.7868
-- measured: horizon[Days = later; Hours held = 168][Together bp]
noncomputable def weekLater : ℝ := 42.9814
-- measured: calendar[Year = 2026][Bitcoin without costs]
noncomputable def freeBitcoin : ℝ := 41.8178
-- measured: calendar[Year = 2026][Bitcoin with maker fees]
noncomputable def makerBitcoin : ℝ := 0

/-- The share of the gap that was left. -/
noncomputable def kept : ℝ := gapLater / gapBefore

/-- **The fall has the shape that the theorems predict.** 44% of the gap was left. Without costs the rule kept nearly the same share. With maker
fees it kept less than a sixth of that share, and at market prices, where a round trip costs more, less than a sixteenth. -/
theorem the_fall_has_this_shape : 0.44 < kept ∧ kept < 0.45 ∧ |freeLater / freeBefore - kept| < 0.03 ∧
    makerLater < kept * makerBefore / 6 ∧ takerLater < kept * takerBefore / 16 := by
  refine ⟨?_, ?_, abs_lt.2 ⟨?_, ?_⟩, ?_, ?_⟩ <;>
    norm_num [kept, gapBefore, gapLater, freeBefore, freeLater, makerBefore, makerLater, takerBefore, takerLater]

/-- **The opportunities went.** The rule opened less than a seventeenth as often, while an opening held for a week still brought more than three
quarters of what it had brought before. In 2026 Bitcoin looked like the market of `noise_alone`: over 40% without costs, and not one trade after
them. -/
theorem the_occasions_went : openingsLater < openingsBefore / 17 ∧ 3 / 4 * weekBefore < weekLater ∧
    40 < freeBitcoin ∧ makerBitcoin = 0 := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> norm_num [openingsBefore, openingsLater, weekBefore, weekLater, freeBitcoin, makerBitcoin]

end PerpetualArbitrageOutcome
