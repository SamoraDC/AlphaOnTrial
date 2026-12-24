module

public import Mathlib.Analysis.Convex.SpecificFunctions.Basic
public import Mathlib.Probability.Distributions.Gaussian.Real
public import Mathlib.Probability.Independence.Integration
public import Mathlib.Probability.Martingale.Basic

/-!
# Avellaneda and Stoikov (2008): where a dealer should quote, and what a quote earns

A dealer holds `q` shares until time `T`. First he asks which price would leave him as well off as
before if he bought or sold one more share. Then he moves his quotes away from these prices, weighing
a better price against fewer orders. The result is a pair of quotes around a price that falls with the
shares he holds: equations (29) and (30). These quotes pull his holdings back to zero, which is why the
paper finds less risk.

The last two theorems are about the profit. In the paper orders arrive independently of the price, and
the dealer keeps the whole distance he quotes. If instead the price itself comes to his quote, he keeps
nothing. Which of the two a real market resembles, only data can say.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Real
open scoped NNReal

namespace MarketMaking

/-- The dealer and his market, sections 2.1 to 2.5 of the paper. -/
structure Dealer where
  /-- the mid-price now -/
  s : ℝ
  /-- volatility of the mid-price, a Brownian motion without drift, equation (1) -/
  σ : ℝ
  /-- time left, `T - t` -/
  left : ℝ
  /-- risk aversion in the utility `-exp (-γ w)` -/
  γ : ℝ
  /-- a quote at distance `δ` from the mid-price is reached at the rate `A exp (-k δ)`, equation (20) -/
  A : ℝ
  k : ℝ
  left_nonneg : 0 ≤ left
  γ_pos : 0 < γ
  A_pos : 0 < A
  k_pos : 0 < k

namespace Dealer

variable (D : Dealer)

/-- The market of the paper's simulation at the start of a session; the assumptions can hold together. -/
noncomputable example : Dealer where
  s := 100
  σ := 2
  left := 1
  γ := 0.1
  A := 140
  k := 1.5
  left_nonneg := by norm_num
  γ_pos := by norm_num
  A_pos := by norm_num
  k_pos := by norm_num

/-- Variance of the price at the end, `σ² (T - t)`. -/
noncomputable def variance : ℝ≥0 := ⟨D.σ ^ 2 * D.left, mul_nonneg (sq_nonneg _) D.left_nonneg⟩

theorem variance_eq : (D.variance : ℝ) = D.σ ^ 2 * D.left := rfl

/-- Expected utility of `x` dollars and `q` shares kept until the end, section 2.2. -/
noncomputable def value (x q : ℝ) : ℝ := ∫ S, -exp (-D.γ * (x + q * S)) ∂gaussianReal D.s D.variance

/-- **Equation (3).** -/
theorem value_eq (x q : ℝ) :
    D.value x q = -exp (-D.γ * x - D.γ * q * D.s + D.γ ^ 2 * q ^ 2 * (D.σ ^ 2 * D.left) / 2) := by
  have split : (fun S => -exp (-D.γ * (x + q * S))) = fun S => -exp (-D.γ * x) * exp ((-D.γ * q) * S) := by
    funext S
    rw [show -D.γ * (x + q * S) = -D.γ * x + (-D.γ * q) * S by ring, exp_add]
    ring
  have moment := congrFun (mgf_id_gaussianReal (μ := D.s) (v := D.variance)) (-D.γ * q)
  simp only [mgf, id] at moment
  rw [value, split, integral_const_mul, moment, variance_eq, show -D.γ * x - D.γ * q * D.s
    + D.γ ^ 2 * q ^ 2 * (D.σ ^ 2 * D.left) / 2 = -D.γ * x + (D.s * (-D.γ * q) + D.σ ^ 2 * D.left * (-D.γ * q) ^ 2 / 2) by ring,
    exp_add (-D.γ * x)]
  ring

/-- Definition 1: paying `r` for one more share changes nothing. -/
def IsReservationBid (q r : ℝ) : Prop := ∀ x, D.value (x - r) (q + 1) = D.value x q

/-- Definition 1: receiving `r` for one share changes nothing. -/
def IsReservationAsk (q r : ℝ) : Prop := ∀ x, D.value (x + r) (q - 1) = D.value x q

/-- Equation (7). -/
theorem reservation_bid (q r : ℝ) :
    D.IsReservationBid q r ↔ r = D.s + (-1 - 2 * q) * (D.γ * D.σ ^ 2 * D.left / 2) := by
  have positive := D.γ_pos
  have same (x : ℝ) : D.value (x - r) (q + 1) = D.value x q
      ↔ D.γ * (r - (D.s + (-1 - 2 * q) * (D.γ * D.σ ^ 2 * D.left / 2))) = 0 := by
    rw [value_eq, value_eq, neg_inj, exp_eq_exp, ← sub_eq_zero]
    ring_nf
  simp only [IsReservationBid, same, forall_const, mul_eq_zero, positive.ne', false_or, sub_eq_zero]

/-- Equation (6). -/
theorem reservation_ask (q r : ℝ) :
    D.IsReservationAsk q r ↔ r = D.s + (1 - 2 * q) * (D.γ * D.σ ^ 2 * D.left / 2) := by
  have positive := D.γ_pos
  have same (x : ℝ) : D.value (x + r) (q - 1) = D.value x q
      ↔ D.γ * (r - (D.s + (1 - 2 * q) * (D.γ * D.σ ^ 2 * D.left / 2))) = 0 := by
    rw [value_eq, value_eq, neg_inj, exp_eq_exp, ← sub_eq_zero, ← neg_eq_zero]
    ring_nf
  simp only [IsReservationAsk, same, forall_const, mul_eq_zero, positive.ne', false_or, sub_eq_zero]

/-- The indifference price, equations (8) and (29): it falls with the shares held. -/
noncomputable def indifference (q : ℝ) : ℝ := D.s - q * D.γ * D.σ ^ 2 * D.left

/-- The distance between the two quotes, equation (30): it does not depend on the shares held. -/
noncomputable def spread : ℝ := D.γ * D.σ ^ 2 * D.left + 2 / D.γ * log (1 + D.γ / D.k)

/-- The first step of the paper: the two reservation prices exist, and their middle is the
indifference price. -/
theorem reservation_price (q : ℝ) :
    ∃ b a, D.IsReservationBid q b ∧ D.IsReservationAsk q a ∧ (b + a) / 2 = D.indifference q := by
  refine ⟨_, _, (D.reservation_bid q _).mpr rfl, (D.reservation_ask q _).mpr rfl, ?_⟩
  simp only [indifference]
  ring

/-- What a bid at price `p` adds to expected utility per unit of time: the rate at which orders reach it
times the change of utility when one does. This is the term that section 3.1 maximises, with the utility
of a dealer who keeps his shares to the end in place of the unknown one of a dealer who goes on trading. -/
noncomputable def bidGain (x q p : ℝ) : ℝ := D.A * exp (-D.k * (D.s - p)) * (D.value (x - p) (q + 1) - D.value x q)

/-- The same for an ask at price `p`. -/
noncomputable def askGain (x q p : ℝ) : ℝ := D.A * exp (-D.k * (p - D.s)) * (D.value (x + p) (q - 1) - D.value x q)

end Dealer

/-- The trade-off of the second step. With `d` the distance from the indifferent price, a wider quote
earns more utility per order, `1 - exp (-γ d)`, and gets fewer orders, `exp (-k d)`. The best distance is
`log (1 + γ / k) / γ`, equations (18) and (19), and no other distance is as good. -/
theorem best_distance {γ k : ℝ} (hγ : 0 < γ) (hk : 0 < k) {d : ℝ} (other : d ≠ log (1 + γ / k) / γ) :
    exp (-k * d) * (1 - exp (-γ * d))
      < exp (-k * (log (1 + γ / k) / γ)) * (1 - exp (-γ * (log (1 + γ / k) / γ))) := by
  set best := log (1 + γ / k) / γ with hbest
  have total : 0 < γ + k := by positivity
  have one : exp (-γ * best) = k / (γ + k) := by
    have ratio : 0 < 1 + γ / k := by positivity
    rw [hbest, neg_mul, mul_div_cancel₀ _ hγ.ne', exp_neg, exp_log ratio]
    field_simp
    ring
  -- strict convexity of the exponential between 0 and (γ + k) y, where y is the distance from the best
  set y := d - best with hy
  have moved : (γ + k) * y ≠ 0 := mul_ne_zero total.ne' (sub_ne_zero.mpr other)
  have convex := strictConvexOn_exp.2 (Set.mem_univ (0 : ℝ)) (Set.mem_univ ((γ + k) * y)) moved.symm
    (div_pos hk total) (div_pos hγ total) (by field_simp; ring)
  have middle : (k / (γ + k)) • (0 : ℝ) + (γ / (γ + k)) • ((γ + k) * y) = γ * y := by
    simp only [smul_eq_mul]
    field_simp
    ring
  rw [middle, exp_zero] at convex
  simp only [smul_eq_mul, mul_one] at convex
  have there : d = best + y := by rw [hy]; ring
  have factor : exp (-k * d) * (1 - exp (-γ * d)) = exp (-k * best) * (exp (-((γ + k) * y)) * (exp (γ * y) - k / (γ + k))) := by
    rw [there, ← one]
    have a : exp (-k * (best + y)) = exp (-k * best) * exp (-k * y) := by rw [← exp_add]; ring_nf
    have b : exp (-γ * (best + y)) = exp (-γ * best) * exp (-γ * y) := by rw [← exp_add]; ring_nf
    have c : exp (-((γ + k) * y)) = exp (-k * y) * exp (-γ * y) := by rw [← exp_add]; ring_nf
    have e : exp (-γ * y) * exp (γ * y) = 1 := by rw [← exp_add]; simp
    rw [a, b, c]
    linear_combination (-(exp (-k * best) * exp (-k * y))) * e
  rw [factor, one]
  refine mul_lt_mul_of_pos_left ?_ (exp_pos _)
  have bound : exp (γ * y) - k / (γ + k) < γ / (γ + k) * exp ((γ + k) * y) := by linarith
  calc exp (-((γ + k) * y)) * (exp (γ * y) - k / (γ + k))
      < exp (-((γ + k) * y)) * (γ / (γ + k) * exp ((γ + k) * y)) := mul_lt_mul_of_pos_left bound (exp_pos _)
    _ = γ / (γ + k) := by
        have e : exp (-((γ + k) * y)) * exp ((γ + k) * y) = 1 := by rw [← exp_add]; simp
        linear_combination (γ / (γ + k)) * e
    _ = 1 - k / (γ + k) := by field_simp; ring

namespace Dealer

variable (D : Dealer)

/-- **The quotes of the paper, equations (29) and (30).** For a dealer who values his shares as if he
held them to the end, the best bid and the best ask lie half a spread below and above the indifference
price, and every other price is worse. The shares he holds move both quotes and leave the spread alone. -/
theorem optimal_quotes (x q : ℝ) :
    (∀ p, p ≠ D.indifference q - D.spread / 2 → D.bidGain x q p < D.bidGain x q (D.indifference q - D.spread / 2)) ∧
      ∀ p, p ≠ D.indifference q + D.spread / 2 → D.askGain x q p < D.askGain x q (D.indifference q + D.spread / 2) := by
  have hγ := D.γ_pos
  set best := log (1 + D.γ / D.k) / D.γ with hbest
  have scale : 0 < D.A * -D.value x q := by
    refine mul_pos D.A_pos ?_
    rw [value_eq, neg_neg]
    exact exp_pos _
  constructor
  · -- the reservation bid, and the gain written with the distance below it
    set r := D.s + (-1 - 2 * q) * (D.γ * D.σ ^ 2 * D.left / 2) with hr
    have at_best : D.indifference q - D.spread / 2 = r - best := by
      simp only [indifference, spread, hr, hbest]
      ring
    have gain (p : ℝ) : D.bidGain x q p
        = D.A * -D.value x q * exp (-D.k * (D.s - r)) * (exp (-D.k * (r - p)) * (1 - exp (-D.γ * (r - p)))) := by
      have utility : D.value (x - p) (q + 1) = D.value x q * exp (-D.γ * (r - p)) := by
        rw [value_eq, value_eq, neg_mul (exp _), ← exp_add, hr]
        ring_nf
      have rate : exp (-D.k * (D.s - p)) = exp (-D.k * (D.s - r)) * exp (-D.k * (r - p)) := by
        rw [← exp_add]
        ring_nf
      rw [bidGain, utility, rate]
      ring
    intro p other
    rw [at_best] at other ⊢
    have less := best_distance hγ D.k_pos (d := r - p) fun h => other (by rw [hbest]; linarith)
    rw [gain, gain, sub_sub_cancel r best]
    exact mul_lt_mul_of_pos_left less (mul_pos scale (exp_pos _))
  · set r := D.s + (1 - 2 * q) * (D.γ * D.σ ^ 2 * D.left / 2) with hr
    have at_best : D.indifference q + D.spread / 2 = r + best := by
      simp only [indifference, spread, hr, hbest]
      ring
    have gain (p : ℝ) : D.askGain x q p
        = D.A * -D.value x q * exp (-D.k * (r - D.s)) * (exp (-D.k * (p - r)) * (1 - exp (-D.γ * (p - r)))) := by
      have utility : D.value (x + p) (q - 1) = D.value x q * exp (-D.γ * (p - r)) := by
        rw [value_eq, value_eq, neg_mul (exp _), ← exp_add, hr]
        ring_nf
      have rate : exp (-D.k * (p - D.s)) = exp (-D.k * (r - D.s)) * exp (-D.k * (p - r)) := by
        rw [← exp_add]
        ring_nf
      rw [askGain, utility, rate]
      ring
    intro p other
    rw [at_best] at other ⊢
    have less := best_distance hγ D.k_pos (d := p - r) fun h => other (by rw [hbest]; linarith)
    rw [gain, gain, add_sub_cancel_left r best]
    exact mul_lt_mul_of_pos_left less (mul_pos scale (exp_pos _))

/-- How often the bid of the paper is hit when the dealer holds `q` shares, equation (20). -/
noncomputable def buying (q : ℝ) : ℝ := D.A * exp (-D.k * (D.s - (D.indifference q - D.spread / 2)))

/-- How often his ask is hit. -/
noncomputable def selling (q : ℝ) : ℝ := D.A * exp (-D.k * (D.indifference q + D.spread / 2 - D.s))

/-- **Why the risk falls.** As long as the price moves and time is left, a dealer who holds shares sells more
often than he buys, and one who is short buys more often than he sells: his holdings are pulled back to zero. -/
theorem inventory_pulls_back (moves : D.σ ≠ 0) (time : 0 < D.left) {q : ℝ} :
    (0 < q → D.buying q < D.selling q) ∧ (q < 0 → D.selling q < D.buying q) := by
  have pull : 0 < D.k * (D.γ * D.σ ^ 2 * D.left) := mul_pos D.k_pos (mul_pos (mul_pos D.γ_pos (sq_pos_of_ne_zero moves)) time)
  have gap : -D.k * (D.indifference q + D.spread / 2 - D.s) - -D.k * (D.s - (D.indifference q - D.spread / 2))
      = 2 * q * (D.k * (D.γ * D.σ ^ 2 * D.left)) := by
    simp only [indifference]
    ring
  constructor <;> intro h <;> refine mul_lt_mul_of_pos_left (exp_lt_exp.mpr ?_) D.A_pos
  · linarith [mul_pos (mul_pos two_pos h) pull]
  · linarith [mul_pos (mul_pos two_pos (neg_pos.mpr h)) pull]

end Dealer

section Profit

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P]

/-- **Orders that know nothing.** A market order reaches `reach` below the mid-price `s` and fills a bid at
distance `δ` when it goes further. If its reach is independent of the final price `S`, and the price has no
drift, the dealer earns the whole distance `δ` on every filled order. This is the profit in the tables of the paper. -/
theorem random_fill_keeps_the_distance {reach S : Ω → ℝ} {s : ℝ} (δ : ℝ) (measurable : Measurable reach)
    (independent : IndepFun reach S P) (integrable : Integrable S P) (no_drift : ∫ ω, S ω ∂P = s) :
    ∫ ω in {ω | δ < reach ω}, (S ω - (s - δ)) ∂P = δ * P.real {ω | δ < reach ω} := by
  have filled : MeasurableSet {ω | δ < reach ω} := measurableSet_lt measurable_const measurable
  let beyond : ℝ → ℝ := (Set.Ioi δ).indicator fun _ => 1
  have same : ({ω | δ < reach ω}.indicator fun ω => S ω - (s - δ)) = fun ω => beyond (reach ω) * (S ω - (s - δ)) := by
    funext ω
    by_cases h : δ < reach ω <;> simp [beyond, Set.indicator, h]
  have chance : (fun ω => beyond (reach ω)) = {ω | δ < reach ω}.indicator fun _ => 1 := by
    funext ω
    simp [beyond, Set.indicator]
  rw [← integral_indicator filled, same, independent.integral_fun_comp_mul_comp (f := beyond) (g := fun p => p - (s - δ))
    measurable.aemeasurable integrable.aemeasurable (measurable_const.indicator measurableSet_Ioi).aestronglyMeasurable
    (measurable_id.sub_const _).aestronglyMeasurable, chance, integral_indicator_const _ filled,
    integral_sub integrable (integrable_const _), no_drift]
  simp [mul_comm]

/-- **A price that comes to the quote.** Suppose nobody trades at random: a bid at `b` is filled only when
the price itself falls to `b` or below at some step up to `N`. If the price has no drift given what is
known (a martingale), the shares bought this way lose money or break even, however low the bid. -/
theorem fill_by_the_price_keeps_nothing {ℱ : Filtration ℕ ‹MeasurableSpace Ω›} {S : ℕ → Ω → ℝ}
    (fair : Martingale S ℱ P) (b : ℝ) (N : ℕ) :
    ∫ ω in {ω | ∃ n ≤ N, S n ω ≤ b}, (S N ω - b) ∂P ≤ 0 := by
  -- split by the first step at which the price reaches the bid
  let first (n : ℕ) : Set Ω := {ω | S n ω ≤ b ∧ ∀ m < n, b < S m ω}
  have known (n : ℕ) : MeasurableSet[ℱ n] (first n) := by
    have now : MeasurableSet[ℱ n] {ω | S n ω ≤ b} :=
      (fair.1 n).measurableSet_le stronglyMeasurable_const
    have before (m : ℕ) (h : m < n) : MeasurableSet[ℱ n] {ω | b < S m ω} :=
      stronglyMeasurable_const.measurableSet_lt ((fair.1 m).mono (ℱ.mono h.le))
    have all : first n = {ω | S n ω ≤ b} ∩ ⋂ m, ⋂ (_ : m < n), {ω | b < S m ω} := by
      ext ω
      simp [first]
    rw [all]
    exact now.inter (MeasurableSet.iInter fun m => MeasurableSet.iInter fun h => before m h)
  have measurable (n : ℕ) : MeasurableSet (first n) := ℱ.le n _ (known n)
  have cover : {ω | ∃ n ≤ N, S n ω ≤ b} = ⋃ n ∈ Finset.range (N + 1), first n := by
    classical
    ext ω
    simp only [Set.mem_ofPred_eq, Set.mem_iUnion, Finset.mem_range, exists_prop, first]
    constructor
    · rintro ⟨n, small, below⟩
      have some : ∃ n, S n ω ≤ b := ⟨n, below⟩
      exact ⟨Nat.find some, Nat.lt_succ_of_le ((Nat.find_min' some below).trans small), Nat.find_spec some,
        fun m h => not_le.mp (Nat.find_min some h)⟩
    · rintro ⟨n, small, below, -⟩
      exact ⟨n, Nat.lt_succ_iff.mp small, below⟩
  have apart : Set.PairwiseDisjoint (↑(Finset.range (N + 1))) first := by
    intro n _ m _ different
    refine Set.disjoint_left.mpr fun ω hn hm => ?_
    rcases lt_or_gt_of_ne different with h | h
    · exact absurd hn.1 (not_le.mpr (hm.2 n h))
    · exact absurd hm.1 (not_le.mpr (hn.2 m h))
  have whole : Integrable (fun ω => S N ω - b) P := (fair.integrable N).sub (integrable_const b)
  rw [cover, integral_biUnion_finset _ (fun n _ => measurable n) apart fun n _ => whole.integrableOn]
  refine Finset.sum_nonpos fun n small => ?_
  have early : n ≤ N := Nat.lt_succ_iff.mp (Finset.mem_range.mp small)
  -- on each part the later price is worth, on average, the price at the fill, which is at most b
  calc ∫ ω in first n, (S N ω - b) ∂P = ∫ ω in first n, (S n ω - b) ∂P := by
        rw [integral_sub (fair.integrable N).integrableOn (integrable_const b).integrableOn,
          integral_sub (fair.integrable n).integrableOn (integrable_const b).integrableOn,
          fair.setIntegral_eq early (known n)]
    _ ≤ 0 := setIntegral_nonpos (measurable n) fun ω h => sub_nonpos.mpr h.1

end Profit

end MarketMaking
