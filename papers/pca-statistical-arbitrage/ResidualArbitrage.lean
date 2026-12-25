module

public import Common
public import Mathlib.Probability.Independence.Integration

/-!
# Avellaneda and Lee (2010): what the score of a residual promises, and what it cannot show

The article reads the part of a price that common factors do not explain as a process that is pulled back to a middle, and trades when it is 1.25
standard deviations away. Three theorems follow the argument. The first says what such a trade earns if the model is true and its middle is known. The
second says why the data of the window cannot distinguish a pull from its absence as well as one would think: the running sum of the residuals of a
regression begins and ends at zero, and a path that ends where it began and moves in between always looks as if it were pulled back. The third says
that half of the score is the price at the start of the window. A remark in between, `a_random_walk_pays_nobody`, covers the case in which the model
is false.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset

namespace ResidualArbitrage

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P]

/-- The model of the article in steps: from `x` on, the part `b` of the distance to the middle `m` is left after each step, plus noise. -/
def residual (m b x : ℝ) (noise : ℕ → Ω → ℝ) : ℕ → Ω → ℝ
  | 0 => fun _ => x
  | n + 1 => fun ω => m + b * (residual m b x noise n ω - m) + noise n ω

theorem residual_mean (m b x : ℝ) {noise : ℕ → Ω → ℝ} (square : ∀ n, Integrable (noise n) P) (fair : ∀ n, ∫ ω, noise n ω ∂P = 0) (h : ℕ) :
    Integrable (residual m b x noise h) P ∧ ∫ ω, residual m b x noise h ω ∂P = m + b ^ h * (x - m) := by
  induction h with
  | zero => exact ⟨integrable_const x, by simp [residual]⟩
  | succ n ih =>
    have centred : Integrable (fun ω => residual m b x noise n ω - m) P := ih.1.sub (integrable_const m)
    have pulled : Integrable (fun ω => m + b * (residual m b x noise n ω - m)) P := (integrable_const m).add (centred.const_mul b)
    refine ⟨pulled.add (square n), ?_⟩
    have split : ∫ ω, residual m b x noise (n + 1) ω ∂P = (∫ ω, m + b * (residual m b x noise n ω - m) ∂P) + ∫ ω, noise n ω ∂P :=
      integral_add pulled (square n)
    rw [split, fair n, integral_add (integrable_const m) (centred.const_mul b), integral_const_mul, integral_sub ih.1 (integrable_const m), ih.2]
    simp only [integral_const, probReal_univ, smul_eq_mul, one_mul, pow_succ]
    ring

/-- **When the model is true.** Whoever buys at the score `s` (distance from the middle divided by the standard deviation `σ`) and holds for `h` steps
earns on average more than the cost exactly when the score lies below minus the cost over `σ (1 - b ^ h)`. Here `m`, `b` and `σ` are the true numbers
and stay the same while the position is held; in real trading the score has to estimate them, see `half_of_the_score_is_old`. A hedge and funding are
left out. The assumption that a market can break is `returns`: that a residual is pulled back at all. -/
theorem buying_pays_iff {m b x σ s cost : ℝ} {noise : ℕ → Ω → ℝ} (square : ∀ n, Integrable (noise n) P) (fair : ∀ n, ∫ ω, noise n ω ∂P = 0)
    {h : ℕ} (risky : 0 < σ) (returns : b ^ h < 1) (score : s = (x - m) / σ) :
    cost < ∫ ω, residual m b x noise h ω - x ∂P ↔ s < -(cost / (σ * (1 - b ^ h))) := by
  obtain ⟨fine, mean⟩ := residual_mean m b x square fair h
  have gain : ∫ ω, residual m b x noise h ω - x ∂P = -s * (σ * (1 - b ^ h)) := by
    rw [integral_sub fine (integrable_const x), mean, score]
    simp only [integral_const, probReal_univ, smul_eq_mul, one_mul]
    field_simp
    ring
  have positive : 0 < σ * (1 - b ^ h) := mul_pos risky (by linarith)
  rw [gain, ← div_lt_iff₀ positive]
  constructor <;> intro <;> linarith

/-- **When the model is false** (a remark, not one of the three theorems of the study). If the steps of the residual are fair and independent of what
was known before them, no rule that decides from the past earns anything on average, whatever its score says; it pays its costs. -/
theorem a_random_walk_pays_nobody {hold noise : ℕ → Ω → ℝ} (size : ∀ n, Integrable (hold n) P) (square : ∀ n, Integrable (noise n) P)
    (fair : ∀ n, ∫ ω, noise n ω ∂P = 0) (unknown : ∀ n, IndepFun (hold n) (noise n) P) (cost : ℝ) (h : ℕ) :
    ∫ ω, (∑ n ∈ range h, hold n ω * noise n ω) - cost ∂P = -cost := by
  have each (n : ℕ) : Integrable (fun ω => hold n ω * noise n ω) P := IndepFun.integrable_mul (unknown n) (size n) (square n)
  rw [integral_sub (integrable_finsetSum _ fun n _ => each n) (integrable_const cost), integral_finsetSum _ fun n _ => each n]
  have nothing (n : ℕ) : ∫ ω, hold n ω * noise n ω ∂P = 0 := by
    rw [IndepFun.integral_fun_mul_eq_mul_integral (unknown n) (size n).aestronglyMeasurable (square n).aestronglyMeasurable, fair n, mul_zero]
  simp [nothing]

/-- The slope of a regression of each value of a path on the one before, over all `T` steps. The appendix of the article begins with the
step from the first value to the second and so leaves out the one from `X 0 = 0`; see the next theorem. -/
noncomputable def slope (X : ℕ → ℝ) (T : ℕ) : ℝ :=
  (T * ∑ n ∈ range T, X n * X (n + 1) - (∑ n ∈ range T, X n) * ∑ n ∈ range T, X (n + 1))
    / (T * ∑ n ∈ range T, X n ^ 2 - (∑ n ∈ range T, X n) ^ 2)

/-- **The window always sees a pull.** The sum of the residuals of a regression with a constant begins and ends at zero. For every path that does so
and moves in between, the estimated slope is one minus a positive number, whether anything pulls the path back or not. Without the step from the
start, as in the article, a path whose first step is far larger than the others can be an exception; a random walk practically never is. -/
theorem a_pinned_path_always_returns {X : ℕ → ℝ} {T : ℕ} (start : X 0 = 0) (finish : X T = 0)
    (moves : 0 < T * ∑ n ∈ range T, X n ^ 2 - (∑ n ∈ range T, X n) ^ 2) :
    slope X T = 1 - T * (∑ n ∈ range T, (X (n + 1) - X n) ^ 2) / (2 * (T * ∑ n ∈ range T, X n ^ 2 - (∑ n ∈ range T, X n) ^ 2)) ∧ slope X T < 1 := by
  have shift (f : ℝ → ℝ) (zero : f 0 = 0) : ∑ n ∈ range T, f (X (n + 1)) = ∑ n ∈ range T, f (X n) := by
    have one := sum_range_succ (fun n => f (X n)) T
    have two := sum_range_succ' (fun n => f (X n)) T
    simp only [start, finish, zero, add_zero] at one two
    linarith
  have same := shift id rfl
  have squares := shift (fun x => x ^ 2) (by norm_num)
  simp only [id] at same
  have steps : ∑ n ∈ range T, (X (n + 1) - X n) ^ 2 = 2 * ∑ n ∈ range T, X n ^ 2 - 2 * ∑ n ∈ range T, X n * X (n + 1) := by
    have expand : ∑ n ∈ range T, (X (n + 1) - X n) ^ 2
        = ∑ n ∈ range T, X (n + 1) ^ 2 + ∑ n ∈ range T, X n ^ 2 - 2 * ∑ n ∈ range T, X n * X (n + 1) := by
      rw [mul_sum, ← sum_add_distrib, ← sum_sub_distrib]
      exact sum_congr rfl fun n _ => by ring
    rw [expand, squares]
    ring
  have formula : slope X T
      = 1 - T * (∑ n ∈ range T, (X (n + 1) - X n) ^ 2) / (2 * (T * ∑ n ∈ range T, X n ^ 2 - (∑ n ∈ range T, X n) ^ 2)) := by
    unfold slope
    rw [same, steps]
    field_simp
    ring
  refine ⟨formula, ?_⟩
  have some_steps : (0 : ℝ) < T := by
    rcases Nat.eq_zero_or_pos T with empty | full
    · subst empty; simp at moves
    · exact_mod_cast full
  have moved : 0 < ∑ n ∈ range T, (X (n + 1) - X n) ^ 2 := by
    by_contra still
    have each : ∀ n ∈ range T, (X (n + 1) - X n) ^ 2 = 0 :=
      (sum_eq_zero_iff_of_nonneg fun n _ => sq_nonneg _).1 (le_antisymm (not_lt.1 still) (sum_nonneg fun n _ => sq_nonneg _))
    have flat : ∀ n ≤ T, X n = 0 := by
      intro n
      induction n with
      | zero => exact fun _ => start
      | succ k ih =>
        intro small
        have step : X (k + 1) - X k = 0 := (pow_eq_zero_iff two_ne_zero).1 (each k (mem_range.2 small))
        have before : X k = 0 := ih (Nat.le_of_succ_le small)
        linarith
    have no_squares : ∑ n ∈ range T, X n ^ 2 = 0 := sum_eq_zero fun n hn => by rw [flat n (mem_range.1 hn).le]; norm_num
    have no_sum : ∑ n ∈ range T, X n = 0 := sum_eq_zero fun n hn => flat n (mem_range.1 hn).le
    rw [no_squares, no_sum] at moves
    norm_num at moves
  rw [formula]
  have : 0 < T * (∑ n ∈ range T, (X (n + 1) - X n) ^ 2) / (2 * (T * ∑ n ∈ range T, X n ^ 2 - (∑ n ∈ range T, X n) ^ 2)) := by positivity
  linarith

/-- **Half of the score is old.** Let `L k` be the price of a contract after the common moves are removed. The regression of the article has a
constant, which takes out the straight line from the first to the last price of the window. What is then called the distance of today's price from the
average of the window is in fact the distance of the midpoint between the first and the last price from that average, up to `(L T - L 0) / (2 * T)`:
with 60 steps, 1/120 of the move over the window. The first and the last price have exactly the same weight in the score, `(T - 1) / (2 * T)` each,
because the average contains the last price and not the first. -/
theorem half_of_the_score_is_old (L : ℕ → ℝ) {T : ℕ} (some_steps : 0 < T) :
    ((L T - L 0) - T / T * (L T - L 0)) - (∑ k ∈ range T, ((L (k + 1) - L 0) - (k + 1) / T * (L T - L 0))) / T
      = ((T - 1) * L 0 + (T + 1) * L T) / (2 * T) - (∑ k ∈ range T, L (k + 1)) / T := by
  have count : (T : ℝ) ≠ 0 := by positivity
  have line : ∑ k ∈ range T, ((k : ℝ) + 1) = T * (T + 1) / 2 := by
    clear count some_steps
    induction T with
    | zero => simp
    | succ n ih => rw [sum_range_succ, ih]; push_cast; ring
  have total : ∑ k ∈ range T, ((L (k + 1) - L 0) - ((k : ℝ) + 1) / T * (L T - L 0))
      = ∑ k ∈ range T, L (k + 1) - T * L 0 - (T + 1) / 2 * (L T - L 0) := by
    rw [sum_sub_distrib, sum_sub_distrib, ← sum_mul, ← sum_div, line, sum_const, card_range, nsmul_eq_mul]
    field_simp
  rw [total]
  field_simp
  ring

end ResidualArbitrage
