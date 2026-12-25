module

public import Common

/-!
# Avellaneda and Lee (2010) on futures on coins: a return that was not there, and a bill that grew

A bet on a return holds a larger position, the further the price is from its middle. The first theorem says what such a bet earns, for every single
path and without any probability: it gains when the steps cancel each other and loses when they add up to a long move in one direction. The second
gives the size below which no path helps: the distance at the first bet or a step between two decisions must be larger than the cost of a round trip.
The third is about faster trading, and the fourth shows that the averages of 2021 to 2026 are on the losing side.

There are three limits. In the first two theorems the position is in proportion to the distance; the article opens and closes a position of one fixed
size at thresholds. Our tables do not contain the squared steps of the residuals, so these two theorems explain what must be true and are not a
measurement. The measured numbers are averages with an error: it is not shown that the true gain before costs is zero or less. The third theorem
assumes that a faster version gains no more than a slow one; this is true of these averages, but it is not a law.
-/

@[expose] public section

open Finset

namespace ResidualArbitrageOutcome

/-- What is left after `T + 1` steps of the price `X` to somebody who holds `hold n` units during the step from `X n` to `X (n + 1)`, when every unit
traded costs `cost`: they open the first position, change it before each later step and close the last one. -/
noncomputable def afterCosts (X hold : ℕ → ℝ) (cost : ℝ) (T : ℕ) : ℝ :=
  ∑ n ∈ range (T + 1), hold n * (X (n + 1) - X n)
    - cost * (|hold 0| + ∑ n ∈ range T, |hold (n + 1) - hold n| + |hold T|)

/-- Before costs: the identity behind `a_bet_on_a_return_pays_iff`. -/
theorem half_the_squares (X : ℕ → ℝ) (m : ℝ) (T : ℕ) :
    ∑ n ∈ range T, (m - X n) * (X (n + 1) - X n)
      = (∑ n ∈ range T, (X (n + 1) - X n) ^ 2 + (X 0 - m) ^ 2 - (X T - m) ^ 2) / 2 := by
  induction T with
  | zero => simp
  | succ n ih => rw [sum_range_succ, sum_range_succ, ih]; ring

/-- **Where the gain of a bet on a return comes from.** `m` is the middle to which the price is expected to come back; it can be any number, right or
wrong. Whoever holds one unit against each unit of distance from it earns half of this sum: the squared steps plus the squared distance at the start,
less the squared distance at the end. After costs this pays exactly when the squared steps and the start outweigh the end and the costs. With `m = X
0` the distance at the start is zero, and the comparison is between the squares of the steps and the square of the whole move. Before costs a path
that swings pays and a path that moves away for good loses, whatever the score said. Nothing is assumed about the path. What a market can break is the
hope that the steps cancel. -/
theorem a_bet_on_a_return_pays_iff (X : ℕ → ℝ) (m cost : ℝ) (T : ℕ) :
    ∑ n ∈ range (T + 1), (m - X n) * (X (n + 1) - X n)
        = (∑ n ∈ range (T + 1), (X (n + 1) - X n) ^ 2 + (X 0 - m) ^ 2 - (X (T + 1) - m) ^ 2) / 2
      ∧ (0 < afterCosts X (fun n => m - X n) cost T
        ↔ (X (T + 1) - m) ^ 2 + 2 * cost * (|X 0 - m| + ∑ n ∈ range T, |X (n + 1) - X n| + |X T - m|)
          < ∑ n ∈ range (T + 1), (X (n + 1) - X n) ^ 2 + (X 0 - m) ^ 2) := by
  refine ⟨half_the_squares X m (T + 1), ?_⟩
  have turn (n : ℕ) : |m - X (n + 1) - (m - X n)| = |X (n + 1) - X n| := by
    rw [← abs_neg]; congr 1; ring
  simp only [afterCosts, half_the_squares, turn, abs_sub_comm m]
  constructor <;> intro h <;> linarith

/-- By how much half the square of a move falls short of the cost of a trade whose size is in proportion to the move. -/
noncomputable def shortfall (cost x : ℝ) : ℝ := cost * |x| - x ^ 2 / 2

theorem shortfall_nonneg {cost x : ℝ} (small : |x| ≤ 2 * cost) : 0 ≤ shortfall cost x := by
  rw [shortfall, ← sq_abs]
  nlinarith [abs_nonneg x]

/-- One small step of the price raises the shortfall by at most the shortfall of the step itself. `so_far` bounds the shortfall of the distance `v`
from the middle and of the two points that lie a round trip, `2 * cost`, above and below it. -/
theorem one_more_step {cost v s so_far : ℝ} (small : |s| ≤ 2 * cost) (here : shortfall cost v ≤ so_far)
    (above : shortfall cost (v - 2 * cost) ≤ so_far) (below : shortfall cost (v + 2 * cost) ≤ so_far) (nonneg : 0 ≤ so_far) :
    shortfall cost (v + s) ≤ so_far + shortfall cost s := by
  have own := shortfall_nonneg small
  have near {w : ℝ} (close : |w| ≤ 2 * cost) : shortfall cost (w + s) ≤ shortfall cost w + shortfall cost s := by
    unfold shortfall
    rw [abs_le] at close small
    rcases abs_cases w with ⟨a, _⟩ | ⟨a, _⟩ <;> rcases abs_cases s with ⟨b, _⟩ | ⟨b, _⟩ <;>
      rcases abs_cases (w + s) with ⟨d, _⟩ | ⟨d, _⟩ <;> rw [a, b, d] <;> nlinarith
  have far {w : ℝ} (out : 2 * cost ≤ |w|) : shortfall cost w ≤ 0 := by
    rw [shortfall, ← sq_abs]
    nlinarith [abs_nonneg w]
  have limits := abs_le.1 small
  rcases le_or_gt |v| (2 * cost) with close | away
  · linarith [near close]
  rcases le_or_gt (2 * cost) |v + s| with out | inside
  · linarith [far out]
  have within := abs_lt.1 inside
  rcases lt_abs.1 away with up | down
  · have mirror : shortfall cost (v + s) = shortfall cost (v - 2 * cost + s) := by
      rw [shortfall, shortfall, abs_of_nonneg (by linarith : 0 ≤ v + s), abs_of_nonpos (by linarith : v - 2 * cost + s ≤ 0)]
      ring
    linarith [near (w := v - 2 * cost) (abs_le.2 ⟨by linarith, by linarith⟩)]
  · have mirror : shortfall cost (v + s) = shortfall cost (v + 2 * cost + s) := by
      rw [shortfall, shortfall, abs_of_nonpos (by linarith : v + s ≤ 0), abs_of_nonneg (by linarith : 0 ≤ v + 2 * cost + s)]
      ring
    linarith [near (w := v + 2 * cost) (abs_le.2 ⟨by linarith, by linarith⟩)]

/-- After `k` small steps the shortfall of the distance from the middle is no more than that of the first bet and of all steps together. The integer `j` moves
the middle by whole round trips; the induction needs all of them. -/
theorem no_way_round {cost m : ℝ} {X : ℕ → ℝ} (costly : 0 ≤ cost) (start : |X 0 - m| ≤ 2 * cost) :
    ∀ k : ℕ, (∀ n < k, |X (n + 1) - X n| ≤ 2 * cost) → ∀ j : ℤ, shortfall cost (X k - m + 2 * cost * j)
      ≤ shortfall cost (X 0 - m) + ∑ n ∈ range k, shortfall cost (X (n + 1) - X n) := by
  intro k
  induction k with
  | zero =>
    intro _ j
    have grid (i : ℤ) : shortfall cost (2 * cost * i) ≤ 0 := by
      have whole : (|i| : ℝ) ≤ (i : ℝ) ^ 2 := by
        have : |i| ≤ i ^ 2 := by
          rcases eq_or_ne i 0 with zero | some_way
          · simp [zero]
          · nlinarith [Int.one_le_abs some_way, sq_abs i]
        exact_mod_cast this
      rw [shortfall, abs_mul, abs_of_nonneg (by linarith : 0 ≤ 2 * cost)]
      nlinarith [mul_le_mul_of_nonneg_left whole (sq_nonneg cost)]
    have := one_more_step (v := 2 * cost * j) (so_far := 0) start (grid j) (by simpa [mul_sub] using grid (j - 1))
      (by simpa [mul_add] using grid (j + 1)) le_rfl
    simpa [add_comm] using this
  | succ k ih =>
    intro steps j
    have before := ih fun n h => steps n (by omega)
    have nonneg : 0 ≤ shortfall cost (X 0 - m) + ∑ n ∈ range k, shortfall cost (X (n + 1) - X n) :=
      add_nonneg (shortfall_nonneg start) (sum_nonneg fun n h => shortfall_nonneg (steps n (by have := mem_range.1 h; omega)))
    have := one_more_step (v := X k - m + 2 * cost * j) (steps k (by omega)) (before j)
      (by have := before (j - 1); push_cast at this; convert this using 2; ring)
      (by have := before (j + 1); push_cast at this; convert this using 2; ring) nonneg
    rw [sum_range_succ, ← add_assoc]
    convert this using 2
    ring

/-- **How small is too small.** The cost of a round trip is `2 * cost`. If neither the distance at the first bet nor any step between two decisions is
larger, a bet on a return in proportion to the distance ends without a profit on every path, for every middle and for any number of steps. If the size
allowed for all of them is larger, even by very little, there is a path that pays: out and back. So the limit cannot be improved. Deciding more often
cuts the same path into smaller steps and so comes closer to this limit. -/
theorem small_moves_never_pay {cost d : ℝ} (costly : 0 ≤ cost) :
    (∀ (X : ℕ → ℝ) (m : ℝ) (T : ℕ), |X 0 - m| ≤ d → (∀ n ≤ T, |X (n + 1) - X n| ≤ d) → afterCosts X (fun n => m - X n) cost T ≤ 0)
      ↔ d ≤ 2 * cost := by
  constructor
  · intro never
    by_contra large
    rw [not_le] at large
    have positive : 0 < d := by linarith
    have there := never (fun n => if n = 1 then d else 0) 0 1 (by simp [positive.le]) (by
      intro n small
      interval_cases n <;> simp [abs_of_pos positive])
    simp [afterCosts, abs_of_pos positive] at there
    nlinarith
  · intro small X m T start steps
    have way := no_way_round costly (start.trans small) T (fun n h => (steps n h.le).trans small) 0
    have last := (steps T le_rfl).trans small
    have turn (n : ℕ) : |m - X (n + 1) - (m - X n)| = |X (n + 1) - X n| := by
      rw [← abs_neg]; congr 1; ring
    have product : -((X T - m) * (X (T + 1) - X T)) ≤ |X T - m| * (2 * cost) :=
      (neg_le_abs _).trans ((abs_mul _ _).le.trans (mul_le_mul_of_nonneg_left last (abs_nonneg _)))
    simp only [shortfall, sum_sub_distrib, ← mul_sum, ← sum_div, Int.cast_zero, mul_zero, add_zero] at way
    simp only [afterCosts, half_the_squares, turn, abs_sub_comm m, sum_range_succ]
    nlinarith

/-- What is left after a year, in percent of the capital: the gain before costs less `price` for every unit of the capital that is
traded, `traded` units a year. -/
def left (gain price traded : ℝ) : ℝ := gain - price * traded

/-- **Trading `k` times as much.** If a faster version trades at least `k` times as much, at no lower price, and does not gain more in a year, it ends
the year behind the slow one by at least `k - 1` times what the slow one paid in costs. -/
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

/-- **Neither speed.** The daily rule paid between 0.073% and 0.074% for each dollar traded. On average neither version gained anything before costs,
so cheaper trading would not have saved them. Applied every four hours, the rule traded five and a half times as much at about the same price and did
not gain more; that alone puts it at least 18 percent of the capital a year behind the daily rule. -/
theorem neither_speed_earned_its_costs :
    0.073 < dailyPrice ∧ dailyPrice < 0.074 ∧ daily < 0 ∧ fast < 0
      ∧ left fast fastPrice (365 * fastTraded) ≤ left daily dailyPrice (365 * dailyTraded) - 18 := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · norm_num [dailyPrice, daily, dailyLeft, dailyTraded]
  · norm_num [dailyPrice, daily, dailyLeft, dailyTraded]
  · norm_num [daily]
  · norm_num [fast]
  · have bill := faster_without_more_gain_pays_more (gain := daily) (price := dailyPrice) (traded := 365 * dailyTraded) (fastGain := fast)
      (fastPrice := fastPrice) (fastTraded := 365 * fastTraded) (k := 5.5) (by norm_num [dailyPrice, daily, dailyLeft, dailyTraded])
      (by norm_num [dailyTraded]) (by norm_num) (by norm_num [dailyTraded, fastTraded])
      (by norm_num [dailyPrice, fastPrice, daily, dailyLeft, dailyTraded, fast, fastLeft, fastTraded]) (by norm_num [daily, fast])
    have eighteen : (18 : ℝ) ≤ (5.5 - 1) * (dailyPrice * (365 * dailyTraded)) := by
      norm_num [dailyPrice, daily, dailyLeft, dailyTraded]
    linarith

end ResidualArbitrageOutcome
