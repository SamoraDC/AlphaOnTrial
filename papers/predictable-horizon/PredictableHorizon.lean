module

public import Common
public import Mathlib.MeasureTheory.Function.ConditionalExpectation.PullOut
public import Mathlib.MeasureTheory.Function.ConditionalExpectation.Real
public import Mathlib.Probability.ConditionalExpectation
public import Mathlib.Probability.Independence.Integration

/-!
# Lucchese, Pakkanen and Veraart (2024): where does the forecast of an order book end?

The paper looks for the longest horizon at which some model beats a forecast of no change. The model here has one assumption about the market: beyond
some step the present book says nothing about the steps of the price.

* `known_stops`, `foreseen_share`: from then on the part of the move that can be known stays the same while the move goes on
  growing. The share that is foreseen falls like one over the horizon and never reaches zero.
* `last_horizon`: so the last horizon that a test finds depends on the amount of data. It is the horizon at which noise begins to hide a forecast that
  is still as good as before.
* `profit_possible_iff`: beyond that step, market orders can earn money exactly when the known part is sometimes larger than their cost. Holding the
  position longer does not help.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset

namespace PredictableHorizon

variable {Ω : Type*}

/-- A price that moves by `step k` in its step `k`, and what can be read in the order book now (`book`). The steps have the same size `v` (their
average square) and are unrelated to each other. From step `reach` on, the best forecast of a step from the book is zero. -/
structure Price (book : MeasurableSpace Ω) {all : MeasurableSpace Ω} (P : Measure Ω) where
  step : ℕ → Ω → ℝ
  v : ℝ
  reach : ℕ
  below : book ≤ all
  square : ∀ k, MemLp (step k) 2 P
  size : ∀ k, ∫ ω, step k ω ^ 2 ∂P = v
  unrelated : ∀ i j, i ≠ j → ∫ ω, step i ω * step j ω ∂P = 0
  forgotten : ∀ k, reach ≤ k → P[step k | book] =ᵐ[P] 0

namespace Price

variable {book all : MeasurableSpace Ω} {P : Measure Ω} (M : Price book P)

/-- Move of the price over the next `n` steps. -/
def move (n : ℕ) (ω : Ω) : ℝ := ∑ k ∈ range n, M.step k ω

/-- The best forecast of that move from the book. -/
noncomputable def known (n : ℕ) : Ω → ℝ := P[M.move n | book]

/-- Out-of-sample R² of the best forecast against a forecast of no change, as in the measured curve. -/
noncomputable def foreseen (n : ℕ) : ℝ := 1 - (∫ ω, (M.move n ω - M.known n ω) ^ 2 ∂P) / ∫ ω, M.move n ω ^ 2 ∂P

/-- By how much the squared error of the best forecast is below that of no change. This is what the paper's test compares. -/
noncomputable def gain (n : ℕ) (ω : Ω) : ℝ := M.move n ω ^ 2 - (M.move n ω - M.known n ω) ^ 2

/-- Average profit of a position that is taken now with market orders, held for `n` steps, and costs `cost` per unit in and out. -/
noncomputable def profit (cost : ℝ) (position : Ω → ℝ) (n : ℕ) : ℝ := ∫ ω, (position ω * M.move n ω - cost * |position ω|) ∂P

theorem move_mem (n : ℕ) : MemLp (M.move n) 2 P := memLp_finsetSum _ fun k _ => M.square k

/-- The move grows with the horizon: the average square of `n` steps is `n` times that of one. -/
theorem move_size (n : ℕ) : ∫ ω, M.move n ω ^ 2 ∂P = n * M.v := by
  have expand : (fun ω => M.move n ω ^ 2) = fun ω => ∑ i ∈ range n, ∑ j ∈ range n, M.step i ω * M.step j ω := by
    funext ω; rw [move, sq, sum_mul_sum]
  have int (i j : ℕ) : Integrable (fun ω => M.step i ω * M.step j ω) P := (M.square i).integrable_mul (M.square j)
  rw [expand, integral_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => int i j]
  calc ∑ i ∈ range n, ∫ ω, ∑ j ∈ range n, M.step i ω * M.step j ω ∂P = ∑ i ∈ range n, M.v := by
        refine sum_congr rfl fun i hi => ?_
        rw [integral_finsetSum _ fun j _ => int i j, sum_eq_single_of_mem i hi fun j _ h => M.unrelated i j h.symm, ← M.size i]
        exact integral_congr_ae (.of_forall fun ω => (sq _).symm)
    _ = n * M.v := by simp

theorem known_mem (n : ℕ) : MemLp (M.known n) 2 P := (M.move_mem n).condExp one_le_two

theorem known_measurable (n : ℕ) : StronglyMeasurable[book] (M.known n) := stronglyMeasurable_condExp

variable [IsProbabilityMeasure P]

/-- Beyond the reach of the book the best forecast stays the same, however far ahead one looks. -/
theorem known_stops {n : ℕ} (far : M.reach ≤ n) : M.known n =ᵐ[P] M.known M.reach := by
  induction n, far using Nat.le_induction with
  | base => rfl
  | succ n hn ih =>
    have next : M.move (n + 1) = M.move n + M.step n := by
      funext ω; simp [move, sum_range_succ]
    have split := condExp_add ((M.move_mem n).integrable one_le_two) ((M.square n).integrable one_le_two) book
    filter_upwards [split, ih, M.forgotten n hn] with ω a b c
    change P[M.move (n + 1) | book] ω = _
    rw [next, a, Pi.add_apply, c, Pi.zero_apply, add_zero]
    exact b

/-- Whoever decides from the book catches, on average, only the known part of the move. -/
theorem meets_the_known {f : Ω → ℝ} (measurable : StronglyMeasurable[book] f) (square : MemLp f 2 P) (n : ℕ) :
    ∫ ω, f ω * M.move n ω ∂P = ∫ ω, f ω * M.known n ω ∂P := by
  have pull : P[f * M.move n | book] =ᵐ[P] f * M.known n :=
    condExp_mul_of_stronglyMeasurable_left measurable (square.integrable_mul (M.move_mem n)) ((M.move_mem n).integrable one_le_two)
  have := integral_condExp (μ := P) M.below (f := f * M.move n)
  rw [integral_congr_ae pull] at this
  exact this.symm

/-- The test compares two errors, and on average their difference is the average square of the known part. -/
theorem average_gain (n : ℕ) : ∫ ω, M.gain n ω ∂P = ∫ ω, M.known n ω ^ 2 ∂P := by
  have kk := (M.known_mem n).integrable_sq
  have km : Integrable (fun ω => M.known n ω * M.move n ω) P := (M.known_mem n).integrable_mul (M.move_mem n)
  have expand : M.gain n = fun ω => 2 * (M.known n ω * M.move n ω) - M.known n ω ^ 2 := by
    funext ω; simp only [gain]; ring
  have same : ∫ ω, M.known n ω * M.known n ω ∂P = ∫ ω, M.known n ω ^ 2 ∂P := by simp only [sq]
  rw [expand, integral_sub (km.const_mul 2) kk, integral_const_mul, M.meets_the_known (M.known_measurable n) (M.known_mem n), same]
  ring

/-- **The curve of the paper.** Beyond the reach of the book the share of the squared move that is foreseen is a fixed number over the
horizon. It falls because the move grows, not because the forecast gets worse, and it is never zero if anything is known. -/
theorem foreseen_share {n : ℕ} (far : M.reach ≤ n) (some_steps : 0 < n) (moves : 0 < M.v) :
    M.foreseen n = (∫ ω, M.known M.reach ω ^ 2 ∂P) / (n * M.v) := by
  have positive : (0 : ℝ) < n * M.v := mul_pos (Nat.cast_pos.2 some_steps) moves
  have fixed : ∫ ω, M.known n ω ^ 2 ∂P = ∫ ω, M.known M.reach ω ^ 2 ∂P :=
    integral_congr_ae ((M.known_stops far).mono fun ω h => by simp only [h])
  have split : ∫ ω, M.gain n ω ∂P = (n * M.v) - ∫ ω, (M.move n ω - M.known n ω) ^ 2 ∂P := by
    rw [← M.move_size n]
    exact integral_sub (M.move_mem n).integrable_sq ((M.move_mem n).sub (M.known_mem n)).integrable_sq
  rw [foreseen, M.move_size, ← fixed, ← M.average_gain, split]
  field_simp

/-- The noise of the comparison when the book gives only a direction: the known part is always `a` up or `a` down. -/
theorem gain_variance {a : ℝ} {n : ℕ} (far : M.reach ≤ n) (direction : ∀ᵐ ω ∂P, M.known M.reach ω ^ 2 = a ^ 2) :
    Var[M.gain n; P] = 4 * a ^ 2 * (n * M.v - a ^ 2) := by
  have size : ∀ᵐ ω ∂P, M.known n ω ^ 2 = a ^ 2 := by
    filter_upwards [M.known_stops far, direction] with ω h d
    rw [h, d]
  set rest : Ω → ℝ := fun ω => M.known n ω * (M.move n ω - M.known n ω) with hrest
  have shape : M.gain n =ᵐ[P] fun ω => a ^ 2 + 2 * rest ω := by
    filter_upwards [size] with ω h
    simp only [gain, hrest]
    linear_combination h
  have measurable : AEStronglyMeasurable rest P :=
    (M.known_mem n).aestronglyMeasurable.mul ((M.move_mem n).sub (M.known_mem n)).aestronglyMeasurable
  have kk := (M.known_mem n).integrable_sq
  have km : Integrable (fun ω => M.known n ω * M.move n ω) P := (M.known_mem n).integrable_mul (M.move_mem n)
  have mean : ∫ ω, rest ω ∂P = 0 := by
    have expand : rest = fun ω => M.known n ω * M.move n ω - M.known n ω ^ 2 := by funext ω; simp only [hrest]; ring
    have same : ∫ ω, M.known n ω * M.known n ω ∂P = ∫ ω, M.known n ω ^ 2 ∂P := by simp only [sq]
    rw [expand, integral_sub km kk, M.meets_the_known (M.known_measurable n) (M.known_mem n), same, sub_self]
  have average : ∫ ω, M.known n ω ^ 2 ∂P = a ^ 2 := by
    rw [integral_congr_ae size]; simp
  have error : ∫ ω, (M.move n ω - M.known n ω) ^ 2 ∂P = n * M.v - a ^ 2 := by
    have : ∫ ω, M.gain n ω ∂P = (∫ ω, M.move n ω ^ 2 ∂P) - ∫ ω, (M.move n ω - M.known n ω) ^ 2 ∂P :=
      integral_sub (M.move_mem n).integrable_sq ((M.move_mem n).sub (M.known_mem n)).integrable_sq
    rw [M.average_gain, average, M.move_size] at this
    linarith
  rw [variance_congr shape, variance_const_add (measurable.const_mul 2), variance_const_mul,
    variance_of_integral_eq_zero measurable.aemeasurable mean]
  have : ∫ ω, rest ω ^ 2 ∂P = a ^ 2 * (n * M.v - a ^ 2) := by
    rw [← error, ← integral_const_mul]
    refine integral_congr_ae ?_
    filter_upwards [size] with ω h
    simp only [hrest, mul_pow, h]
  rw [this]
  ring

/-- **Where the paper's test ends.** The gain is averaged over `N` windows that are unrelated to each other, and "no change" is rejected when the
expected t-value of that average reaches `z`. This happens exactly up to the horizon on the right: it is proportional to the squared forecast, and it
grows with the number of windows without limit. So the last horizon of a test is not the reach of the book, which was passed long before. -/
theorem last_horizon {a z : ℝ} {n : ℕ} {N : ℝ} (far : M.reach ≤ n) (moves : 0 < M.v) (known : 0 < a) (goal : 0 < z) (data : 0 < N)
    (direction : ∀ᵐ ω ∂P, M.known M.reach ω ^ 2 = a ^ 2) (noise : a ^ 2 < n * M.v) :
    z ≤ Common.expectedT (∫ ω, M.gain n ω ∂P) (√Var[M.gain n; P]) N ↔ (n : ℝ) ≤ a ^ 2 / M.v * (1 + N / (4 * z ^ 2)) := by
  have mean : ∫ ω, M.gain n ω ∂P = a ^ 2 := by
    have size : (fun ω => M.known n ω ^ 2) =ᵐ[P] fun _ => a ^ 2 := by
      filter_upwards [M.known_stops far, direction] with ω h d
      rw [h, d]
    rw [M.average_gain, integral_congr_ae size]
    simp
  have rest : 0 < n * M.v - a ^ 2 := by linarith
  have deviation : √Var[M.gain n; P] = 2 * a * √(n * M.v - a ^ 2) := by
    rw [M.gain_variance far direction, show 4 * a ^ 2 * (n * M.v - a ^ 2) = (2 * a) ^ 2 * (n * M.v - a ^ 2) by ring,
      Real.sqrt_mul (sq_nonneg _), Real.sqrt_sq (by positivity)]
  have root : 0 < √(n * M.v - a ^ 2) := Real.sqrt_pos.2 rest
  have value : Common.expectedT (a ^ 2) (2 * a * √(n * M.v - a ^ 2)) N = a * √N / (2 * √(n * M.v - a ^ 2)) := by
    have := Real.sqrt_pos.2 data
    unfold Common.expectedT
    field_simp
  rw [mean, deviation, value, le_div_iff₀ (by positivity), ← abs_of_pos (show 0 < z * (2 * √(n * M.v - a ^ 2)) by positivity),
    ← abs_of_pos (show 0 < a * √N by have := Real.sqrt_pos.2 data; positivity), ← sq_le_sq, mul_pow, mul_pow, mul_pow, Real.sq_sqrt rest.le,
    Real.sq_sqrt data.le, show a ^ 2 / M.v * (1 + N / (4 * z ^ 2)) = (a ^ 2 * (4 * z ^ 2 + N)) / (4 * z ^ 2 * M.v) by field_simp,
    le_div_iff₀ (by positivity)]
  constructor <;> intro h <;> linarith

/-- A position decided from the book, held for `n` steps beyond the reach of the book, earns what it would have earned at the reach. -/
theorem profit_of_position (cost : ℝ) {position : Ω → ℝ} (measurable : StronglyMeasurable[book] position) (limited : ∀ ω, |position ω| ≤ 1)
    {n : ℕ} (far : M.reach ≤ n) :
    M.profit cost position n = ∫ ω, (position ω * M.known M.reach ω - cost * |position ω|) ∂P := by
  have mem : MemLp position 2 P := .of_bound (measurable.mono M.below).aestronglyMeasurable 1 (.of_forall limited)
  have size : Integrable (fun ω => cost * |position ω|) P := (mem.integrable one_le_two).abs.const_mul cost
  have pm : Integrable (fun ω => position ω * M.move n ω) P := mem.integrable_mul (M.move_mem n)
  have pk : Integrable (fun ω => position ω * M.known M.reach ω) P := mem.integrable_mul (M.known_mem _)
  rw [profit, integral_sub pm size, integral_sub pk size, M.meets_the_known measurable mem n]
  congr 1
  exact integral_congr_ae ((M.known_stops far).mono fun ω h => by simp only [h])

/-- **When a taker can gain.** Some way of trading on the book earns money after its costs exactly when the known part of the move is larger than the
cost of a round trip in some states of the book. The horizon `n` does not appear on the right: holding longer than the reach of the book changes
nothing. -/
theorem profit_possible_iff {cost : ℝ} (costly : 0 ≤ cost) {n : ℕ} (far : M.reach ≤ n) :
    (∃ position : Ω → ℝ, StronglyMeasurable[book] position ∧ (∀ ω, |position ω| ≤ 1) ∧ 0 < M.profit cost position n)
      ↔ ¬ ∀ᵐ ω ∂P, |M.known M.reach ω| ≤ cost := by
  constructor
  · rintro ⟨position, measurable, limited, pays⟩ small
    rw [M.profit_of_position cost measurable limited far] at pays
    refine absurd pays (not_lt.2 (integral_nonpos_of_ae ?_))
    filter_upwards [small] with ω h
    have a : position ω * M.known M.reach ω ≤ |position ω| * |M.known M.reach ω| := (le_abs_self _).trans (abs_mul _ _).le
    have b : |position ω| * |M.known M.reach ω| ≤ |position ω| * cost := mul_le_mul_of_nonneg_left h (abs_nonneg _)
    simp only [Pi.zero_apply]
    linarith
  · intro large
    set f := M.known M.reach with hf
    have fm : StronglyMeasurable[book] f := M.known_measurable _
    set position : Ω → ℝ := fun ω => if cost < f ω then 1 else if f ω < -cost then -1 else 0 with hp
    have measurable : StronglyMeasurable[book] position := by
      refine StronglyMeasurable.ite (measurableSet_lt measurable_const fm.measurable) stronglyMeasurable_const ?_
      exact StronglyMeasurable.ite (measurableSet_lt fm.measurable measurable_const) stronglyMeasurable_const stronglyMeasurable_const
    have limited (ω : Ω) : |position ω| ≤ 1 := by
      simp only [hp]; split_ifs <;> norm_num
    have earns (ω : Ω) : position ω * f ω - cost * |position ω| = max (|f ω| - cost) 0 := by
      simp only [hp]
      split_ifs with h k
      · rw [abs_of_pos (costly.trans_lt h), max_eq_left (by linarith)]; simp
      · rw [abs_of_neg (by linarith : f ω < 0), max_eq_left (by linarith)]; norm_num
      · rw [max_eq_right]; · simp
        rw [sub_nonpos, abs_le]; constructor <;> linarith
    refine ⟨position, measurable, limited, ?_⟩
    rw [M.profit_of_position cost measurable limited far]
    simp only [← hf, earns]
    have int : Integrable (fun ω => max (|f ω| - cost) 0) P :=
      (((M.known_mem _).integrable one_le_two).abs.sub (integrable_const cost)).pos_part
    refine lt_of_le_of_ne (integral_nonneg fun ω => le_max_right _ _) fun zero => large ?_
    have := (integral_eq_zero_iff_of_nonneg (fun ω => le_max_right _ _) int).1 zero.symm
    filter_upwards [this] with ω h
    have : |f ω| - cost ≤ 0 := max_eq_right_iff.1 h
    linarith

end Price

/-- The assumptions fit together: a price of independent steps, when the book shows the next one and nothing else. -/
noncomputable def oneStepSeen [all : MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P] (step : ℕ → Ω → ℝ) (v : ℝ) (measurable : ∀ k, Measurable (step k))
    (square : ∀ k, MemLp (step k) 2 P) (independent : iIndepFun step P) (centred : ∀ k, ∫ ω, step k ω ∂P = 0)
    (size : ∀ k, ∫ ω, step k ω ^ 2 ∂P = v) : Price (MeasurableSpace.comap (step 0) inferInstance) P where
  step := step
  v := v
  reach := 1
  below := (measurable 0).comap_le
  square := square
  size := size
  unrelated i j h := by
    rw [(independent.indepFun h).integral_fun_mul_eq_mul_integral (square i).aestronglyMeasurable (square j).aestronglyMeasurable, centred, zero_mul]
  forgotten k hk := by
    have apart : Indep (MeasurableSpace.comap (step k) inferInstance) (MeasurableSpace.comap (step 0) inferInstance) P :=
      independent.indepFun (by omega)
    have := condExp_indep_eq (measurable k).comap_le (measurable 0).comap_le (comap_measurable (step k)).stronglyMeasurable apart
    rw [centred k] at this
    exact this

end PredictableHorizon
