module

public import Mathlib.Analysis.Convex.SpecificFunctions.Basic
public import Mathlib.Analysis.SpecialFunctions.ImproperIntegrals
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
public import Mathlib.MeasureTheory.Function.ConditionalExpectation.PullOut
public import Mathlib.MeasureTheory.Integral.Layercake
public import Mathlib.Probability.Distributions.Gaussian.Real
public import Mathlib.Probability.Independence.Integration
public import Mathlib.Probability.Moments.Variance
public import Mathlib.Probability.Process.Filtration

/-!
# Avellaneda and Stoikov (2008): where a dealer should quote, why leaning cuts the risk, and what a filled quote earns

Dealers hold `q` shares until time `T`. First they ask which price would leave them as well off as before if they bought or sold one more share. Then
they move their quotes away from these prices, weighing a better price against fewer orders. The result is a pair of quotes around a price that falls
with the shares they hold: equations (29) and (30), theorem `optimal_quotes`.

The paper then simulates these quotes and finds less risk than with symmetric ones. `leaning_cuts_the_holding_risk` proves it for the part of
the risk that comes from holding shares while the price moves.

In the paper orders know nothing about the price, and the dealer keeps the whole distance between the quote and the mid-price. `what_stays_decides`
asks what happens when a part of the distance that an order runs stays in the price. That part decides whether the dealer earns money.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Real
open scoped NNReal

namespace MarketMaking

/-- The dealer and the market, sections 2.1 to 2.5 of the paper. -/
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

/-- What a bid at price `p` adds to expected utility per unit of time: the rate at which orders reach it times the change of utility when one does.
This is the term that section 3.1 maximises, with the utility of a dealer who keeps the shares to the end in place of the unknown utility of a dealer
who goes on trading. -/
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

/-- **The quotes of the paper, equations (29) and (30).** For dealers who value their shares as if they held them to the end, the best bid and the
best ask lie half a spread below and above the indifference price, and every other price is worse. The shares they hold move both quotes and leave the
spread unchanged. -/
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

end Dealer

section Holdings

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}

/-- How a dealer's holdings change, one share per order. `ℱ n` is all that is known before the orders of step `n`. The only assumption is that an
order hits the bid with the chance `buy n q` and the ask with the chance `sell n q` when the dealer holds `q` shares, whatever else is known, and
that, given this, the two do not depend on each other. The paper's simulation is such a market. -/
structure Holdings (P : Measure Ω) (ℱ : Filtration ℕ ‹MeasurableSpace Ω›) (buy sell : ℕ → ℝ → ℝ) where
  held : ℕ → Ω → ℤ
  bought : ℕ → Set Ω
  sold : ℕ → Set Ω
  start : ∀ ω, held 0 ω = 0
  next : ∀ n ω, (held (n + 1) ω : ℝ) = held n ω + (bought n).indicator 1 ω - (sold n).indicator 1 ω
  known : ∀ n, StronglyMeasurable[ℱ n] fun ω => (held n ω : ℝ)
  bought_set : ∀ n, MeasurableSet (bought n)
  sold_set : ∀ n, MeasurableSet (sold n)
  chance_buy : ∀ n, P[(bought n).indicator 1 | ℱ n] =ᵐ[P] fun ω => buy n (held n ω)
  chance_sell : ∀ n, P[(sold n).indicator 1 | ℱ n] =ᵐ[P] fun ω => sell n (held n ω)
  chance_both : ∀ n, P[(bought n ∩ sold n).indicator 1 | ℱ n] =ᵐ[P] fun ω => buy n (held n ω) * sell n (held n ω)

/-- A price of which nothing is known in advance except the size of its moves: given `ℱ n` the next move is zero on average and its square is `v n`.
-/
structure FairMoves (P : Measure Ω) (ℱ : Filtration ℕ ‹MeasurableSpace Ω›) (v : ℕ → ℝ) (move : ℕ → Ω → ℝ) : Prop where
  known : ∀ n, StronglyMeasurable[ℱ (n + 1)] (move n)
  square : ∀ n, MemLp (move n) 2 P
  fair : ∀ n, P[move n | ℱ n] =ᵐ[P] 0
  size : ∀ n, P[fun ω => move n ω ^ 2 | ℱ n] =ᵐ[P] fun _ => v n

/-- A factor that is already known can be taken out: only the forecast of the other one counts. -/
theorem known_factor [IsFiniteMeasure P] {ℱ : Filtration ℕ ‹MeasurableSpace Ω›} {n : ℕ} {g f forecast : Ω → ℝ} (known : StronglyMeasurable[ℱ n] g)
    (product : Integrable (fun ω => g ω * f ω) P) (integrable : Integrable f P) (is : P[f | ℱ n] =ᵐ[P] forecast) :
    ∫ ω, g ω * f ω ∂P = ∫ ω, g ω * forecast ω ∂P := by
  rw [← integral_condExp (ℱ.le n)]
  refine integral_congr_ae ?_
  filter_upwards [condExp_mul_of_stronglyMeasurable_left known product integrable, is] with ω a b
  rw [← b]
  exact a

/-- The average change of the squared holdings in one step with the chances `b` and `s`. -/
def drift (b s q : ℝ) : ℝ := 2 * q * (b - s) + b + s - 2 * (b * s)

/-- Leaning in one step. With `B` the chance of either quote for a dealer without shares, and quotes that move so that the chances become
`B exp (∓ c q)`, the squared holdings grow by at least `min (2 B c) (1 - B) |q|` less than with symmetric quotes. -/
theorem lean_step {B c : ℝ} (B0 : 0 ≤ B) (B1 : B ≤ 1) (c0 : 0 ≤ c) (q : ℤ) :
    drift (min 1 (B * exp (-(c * q)))) (min 1 (B * exp (c * q))) q + min (2 * B * c) (1 - B) * |(q : ℝ)| ≤ 2 * B * (1 - B) := by
  have main : ∀ r : ℝ, 1 ≤ r → drift (min 1 (B * exp (-(c * r)))) (min 1 (B * exp (c * r))) r + min (2 * B * c) (1 - B) * r ≤ 2 * B * (1 - B) := by
    intro r r1
    have x0 : 0 ≤ c * r := by positivity
    have small : exp (-(c * r)) ≤ 1 := exp_le_one_iff.2 (by linarith)
    have one : exp (c * r) * exp (-(c * r)) = 1 := by rw [← exp_add]; simp
    have sinh := self_le_sinh_iff.2 x0
    rw [sinh_eq] at sinh
    have pos := exp_pos (-(c * r))
    set u := exp (c * r)
    set w := exp (-(c * r))
    have low : B * w ≤ B := mul_le_of_le_one_right B0 small
    rw [min_eq_right (low.trans B1)]
    unfold drift
    rcases le_total (B * u) 1 with h | h
    · rw [min_eq_right h]
      have k := min_le_left (2 * B * c) (1 - B)
      have k' := mul_le_mul_of_nonneg_right k (by linarith : 0 ≤ r)
      have both : B * w * (B * u) = B * B := by linear_combination B * B * one
      have grow : 0 ≤ (r - 1) * (u - w) := mul_nonneg (by linarith) (by linarith)
      have : r * (2 * w - 2 * u) + w + u + 2 * (c * r) ≤ 2 := by nlinarith
      nlinarith [mul_le_mul_of_nonneg_left this B0]
    · rw [min_eq_left h]
      have k := min_le_right (2 * B * c) (1 - B)
      have k' := mul_le_mul_of_nonneg_right k (by linarith : 0 ≤ r)
      nlinarith [mul_le_mul_of_nonneg_right low (by linarith : 0 ≤ 2 * r - 1), mul_nonneg B0 (sub_nonneg.2 B1)]
  rcases lt_trichotomy q 0 with h | h | h
  · have : (1 : ℝ) ≤ -q := by exact_mod_cast (by omega : 1 ≤ -q)
    have m := main (-q) this
    rw [abs_of_neg (by exact_mod_cast h)]
    simp only [mul_neg, neg_neg, drift] at m ⊢
    linarith
  · subst h
    simp only [drift, Int.cast_zero, mul_zero, neg_zero, exp_zero, mul_one, min_eq_right B1, abs_zero]
    linarith
  · have : (1 : ℝ) ≤ q := by exact_mod_cast (by omega : 1 ≤ q)
    rw [abs_of_pos (by linarith)]
    exact main q this

/-- `f` can be averaged and its average is `x`. -/
def HasMean (P : Measure Ω) (f : Ω → ℝ) (x : ℝ) : Prop := Integrable f P ∧ ∫ ω, f ω ∂P = x

theorem HasMean.add {f g : Ω → ℝ} {x y : ℝ} (a : HasMean P f x) (b : HasMean P g y) : HasMean P (fun ω => f ω + g ω) (x + y) :=
  ⟨a.1.add b.1, by rw [integral_add a.1 b.1, a.2, b.2]⟩

theorem HasMean.sub {f g : Ω → ℝ} {x y : ℝ} (a : HasMean P f x) (b : HasMean P g y) : HasMean P (fun ω => f ω - g ω) (x - y) :=
  ⟨a.1.sub b.1, by rw [integral_sub a.1 b.1, a.2, b.2]⟩

namespace Holdings

variable {ℱ : Filtration ℕ ‹MeasurableSpace Ω›} {buy sell : ℕ → ℝ → ℝ} (H : Holdings P ℱ buy sell)
include H

theorem bounded (n : ℕ) (ω : Ω) : |(H.held n ω : ℝ)| ≤ n := by
  induction n with
  | zero => simp [H.start]
  | succ n ih =>
    rw [H.next]
    rw [abs_le] at ih ⊢
    push_cast
    by_cases a : ω ∈ H.bought n <;> by_cases b : ω ∈ H.sold n <;> simp [a, b] <;> constructor <;> linarith

variable [IsProbabilityMeasure P]

omit [IsProbabilityMeasure P] in
theorem measurable (n : ℕ) : AEStronglyMeasurable (fun ω => (H.held n ω : ℝ)) P :=
  ((H.known n).mono (ℱ.le n)).aestronglyMeasurable

theorem square_int (n : ℕ) : Integrable (fun ω => (H.held n ω : ℝ) ^ 2) P :=
  Integrable.of_bound ((H.measurable n).pow 2) ((n : ℝ) ^ 2) (.of_forall fun ω => by
    rw [norm_pow]; exact pow_le_pow_left₀ (norm_nonneg _) (H.bounded n ω) 2)

theorem abs_int (n : ℕ) : Integrable (fun ω => |(H.held n ω : ℝ)|) P :=
  Integrable.of_bound (H.measurable n).norm n (.of_forall fun ω => by simpa using H.bounded n ω)

/-- One step of the average squared holdings. -/
theorem square_step (n : ℕ) :
    Integrable (fun ω => drift (buy n (H.held n ω)) (sell n (H.held n ω)) (H.held n ω)) P ∧
    ∫ ω, (H.held (n + 1) ω : ℝ) ^ 2 ∂P
      = ∫ ω, (H.held n ω : ℝ) ^ 2 ∂P + ∫ ω, drift (buy n (H.held n ω)) (sell n (H.held n ω)) (H.held n ω) ∂P := by
  have one (A : Set Ω) (h : MeasurableSet A) : Integrable (A.indicator (1 : Ω → ℝ)) P := (integrable_const (1 : ℝ)).indicator h
  have b := one _ (H.bought_set n)
  have s := one _ (H.sold_set n)
  have bs := one _ ((H.bought_set n).inter (H.sold_set n))
  have qb {f : Ω → ℝ} (h : Integrable f P) : Integrable (fun ω => (H.held n ω : ℝ) * f ω) P :=
    h.bdd_mul (c := n) (H.measurable n) (.of_forall fun ω => by simpa using H.bounded n ω)
  have b' : Integrable (fun ω => buy n (H.held n ω)) P := integrable_condExp.congr (H.chance_buy n)
  have s' : Integrable (fun ω => sell n (H.held n ω)) P := integrable_condExp.congr (H.chance_sell n)
  have bs' : Integrable (fun ω => buy n (H.held n ω) * sell n (H.held n ω)) P := integrable_condExp.congr (H.chance_both n)
  have mean {f g : Ω → ℝ} (h : P[f | ℱ n] =ᵐ[P] g) : ∫ ω, f ω ∂P = ∫ ω, g ω ∂P := by
    rw [← integral_condExp (ℱ.le n)]; exact integral_congr_ae h
  have shape : (fun ω => drift (buy n (H.held n ω)) (sell n (H.held n ω)) (H.held n ω)) = fun ω =>
      2 * ((H.held n ω : ℝ) * buy n (H.held n ω)) - 2 * ((H.held n ω : ℝ) * sell n (H.held n ω)) + buy n (H.held n ω)
        + sell n (H.held n ω) - 2 * (buy n (H.held n ω) * sell n (H.held n ω)) := by
    funext ω; unfold drift; ring
  have now : (fun ω => (H.held (n + 1) ω : ℝ) ^ 2) = fun ω => (H.held n ω : ℝ) ^ 2 +
      (2 * ((H.held n ω : ℝ) * (H.bought n).indicator 1 ω) - 2 * ((H.held n ω : ℝ) * (H.sold n).indicator 1 ω) + (H.bought n).indicator 1 ω
        + (H.sold n).indicator 1 ω - 2 * (H.bought n ∩ H.sold n).indicator 1 ω) := by
    funext ω
    rw [H.next]
    by_cases a : ω ∈ H.bought n <;> by_cases b : ω ∈ H.sold n <;> simp [a, b] <;> ring
  have twice (c : ℝ) {f : Ω → ℝ} {x : ℝ} (h : HasMean P f x) : HasMean P (fun ω => c * f ω) (c * x) :=
    ⟨h.1.const_mul c, by rw [integral_const_mul, h.2]⟩
  have qB : HasMean P (fun ω => (H.held n ω : ℝ) * (H.bought n).indicator 1 ω) _ := ⟨qb b, known_factor (H.known n) (qb b) b (H.chance_buy n)⟩
  have qS : HasMean P (fun ω => (H.held n ω : ℝ) * (H.sold n).indicator 1 ω) _ := ⟨qb s, known_factor (H.known n) (qb s) s (H.chance_sell n)⟩
  have after := HasMean.add ⟨H.square_int n, rfl⟩ ((((twice 2 qB).sub (twice 2 qS)).add ⟨b, mean (H.chance_buy n)⟩ |>.add
    ⟨s, mean (H.chance_sell n)⟩).sub (twice 2 ⟨bs, mean (H.chance_both n)⟩))
  have change := ((((twice 2 ⟨qb b', rfl⟩).sub (twice 2 ⟨qb s', rfl⟩)).add ⟨b', rfl⟩ |>.add ⟨s', rfl⟩).sub (twice 2 ⟨bs', rfl⟩))
  rw [now, shape]
  exact ⟨change.1, by rw [after.2, change.2]⟩

/-- What the holdings gain and lose with a fair price is zero on average. -/
theorem holding_mean {v : ℕ → ℝ} {move : ℕ → Ω → ℝ} (price : FairMoves P ℱ v move) (N : ℕ) :
    HasMean P (fun ω => ∑ n ∈ Finset.range N, (H.held n ω : ℝ) * move n ω) 0 := by
  have part (n : ℕ) : Integrable (fun ω => (H.held n ω : ℝ) * move n ω) P :=
    ((price.square n).integrable one_le_two).bdd_mul (c := n) (H.measurable n) (.of_forall fun ω => by simpa using H.bounded n ω)
  refine ⟨integrable_finsetSum _ fun n _ => part n, ?_⟩
  rw [integral_finsetSum _ fun n _ => part n]
  refine Finset.sum_eq_zero fun n _ => ?_
  rw [known_factor (H.known n) (part n) ((price.square n).integrable one_le_two) (price.fair n)]
  simp

/-- Its variance is the sum of the average squared holdings, each times the variance of the price move. -/
theorem holding_risk {v : ℕ → ℝ} {move : ℕ → Ω → ℝ} (price : FairMoves P ℱ v move) (N : ℕ) :
    Var[fun ω => ∑ n ∈ Finset.range N, (H.held n ω : ℝ) * move n ω; P] = ∑ n ∈ Finset.range N, v n * ∫ ω, (H.held n ω : ℝ) ^ 2 ∂P := by
  have mean := H.holding_mean price N
  rw [variance_of_integral_eq_zero mean.1.aestronglyMeasurable.aemeasurable mean.2]
  clear mean
  let gain (N : ℕ) (ω : Ω) : ℝ := ∑ n ∈ Finset.range N, (H.held n ω : ℝ) * move n ω
  have part (n : ℕ) : MemLp (fun ω => (H.held n ω : ℝ) * move n ω) 2 P :=
    (price.square n).of_le_mul (c := n) ((H.measurable n).mul (price.square n).aestronglyMeasurable) (.of_forall fun ω => by
      rw [norm_mul]; exact mul_le_mul_of_nonneg_right (by simpa using H.bounded n ω) (norm_nonneg _))
  have whole (N : ℕ) : MemLp (gain N) 2 P := memLp_finsetSum _ fun n _ => part n
  have known (N : ℕ) : StronglyMeasurable[ℱ N] (gain N) :=
    Finset.stronglyMeasurable_fun_sum _ fun n h =>
      ((H.known n).mono (ℱ.mono (Finset.mem_range.1 h).le)).mul ((price.known n).mono (ℱ.mono (Finset.mem_range.1 h)))
  change ∫ ω, gain N ω ^ 2 ∂P = _
  induction N with
  | zero => simp [gain]
  | succ N ih =>
    have split : (fun ω => gain (N + 1) ω ^ 2) = fun ω =>
        gain N ω ^ 2 + 2 * ((gain N ω * H.held N ω) * move N ω) + (H.held N ω : ℝ) ^ 2 * move N ω ^ 2 := by
      funext ω; simp only [gain, Finset.sum_range_succ]; ring
    have cross : Integrable (fun ω => (gain N ω * H.held N ω) * move N ω) P := by
      have := (whole N).integrable_mul (part N)
      refine this.congr (.of_forall fun ω => ?_)
      simp only [Pi.mul_apply]; ring
    have last : Integrable (fun ω => (H.held N ω : ℝ) ^ 2 * move N ω ^ 2) P := by
      refine (part N).integrable_sq.congr (.of_forall fun ω => ?_)
      simp only []; ring
    have middle : ∫ ω, 2 * ((gain N ω * H.held N ω) * move N ω) ∂P = 0 := by
      have := known_factor (g := fun ω => gain N ω * H.held N ω) ((known N).mul (H.known N)) cross ((price.square N).integrable one_le_two) (price.fair N)
      rw [integral_const_mul, this]
      simp
    rw [split, (HasMean.add (HasMean.add ⟨(whole N).integrable_sq, ih⟩ ⟨cross.const_mul 2, middle⟩)
      ⟨last, known_factor ((H.known N).pow 2) last (price.square N).integrable_sq (price.size N)⟩).2, Finset.sum_range_succ, integral_mul_const]
    ring

end Holdings

end Holdings

namespace Dealer

variable (D : Dealer)

/-- How often each of the two quotes is hit when the dealer holds no shares: the rate of equation (20) at half the spread. -/
noncomputable def calm : ℝ := D.A * exp (-D.k * (D.spread / 2))

/-- How strongly one share held changes the two rates: `k` times the step by which it moves the quotes. -/
noncomputable def pull : ℝ := D.k * (D.γ * D.σ ^ 2 * D.left)

/-- How often the bid of `optimal_quotes` is hit when the dealer holds `q` shares, equation (20). -/
noncomputable def buying (q : ℝ) : ℝ := D.A * exp (-D.k * (D.s - (D.indifference q - D.spread / 2)))

/-- How often the ask of the same dealer is hit. -/
noncomputable def selling (q : ℝ) : ℝ := D.A * exp (-D.k * (D.indifference q + D.spread / 2 - D.s))

theorem buying_eq (q : ℝ) : D.buying q = D.calm * exp (-(D.pull * q)) := by
  rw [buying, calm, mul_assoc, ← exp_add]
  simp only [indifference, pull]
  ring_nf

theorem selling_eq (q : ℝ) : D.selling q = D.calm * exp (D.pull * q) := by
  rw [selling, calm, mul_assoc, ← exp_add]
  simp only [indifference, pull]
  ring_nf

theorem calm_nonneg : 0 ≤ D.calm := mul_nonneg D.A_pos.le (exp_pos _).le

theorem pull_nonneg : 0 ≤ D.pull := mul_nonneg D.k_pos.le (mul_nonneg (mul_nonneg D.γ_pos.le (sq_nonneg _)) D.left_nonneg)

end Dealer

/-- **Leaning cuts the risk of holding shares.** `D n` is the dealer of `optimal_quotes` at step `n`, a step lasts `dt`, and a chance is a rate times
`dt`, or 1 if that is less. `lean` follows these quotes; `plain` quotes the same spread around the mid-price at every step (the paper takes its
average over the session). Then
(1) the average squared holdings of `lean` are never larger than those of `plain`. The gap is at least a sum over the steps. Every step at which the
dealer holds something adds to it, provided that the quotes react (`pull`) and are not certain to be hit; what a held share adds grows with `pull` up
to a limit;
(2) if the price has no drift, the variance of what the holdings gain and lose is no larger either. This is the risk of holding shares, not the risk
of the whole profit. Nothing is assumed about how an order and the price move of its own step are related. So the cut in risk does not need orders
that know nothing about the price; only the profit does. A real market breaks two assumptions: the chances depend on more than the holdings, and the
price goes on after a fill. -/
theorem leaning_cuts_the_holding_risk {Ω Ω' : Type*} [MeasurableSpace Ω] [MeasurableSpace Ω'] {P : Measure Ω} {P' : Measure Ω'}
    [IsProbabilityMeasure P] [IsProbabilityMeasure P'] {ℱ : Filtration ℕ ‹MeasurableSpace Ω›} {ℱ' : Filtration ℕ ‹MeasurableSpace Ω'›}
    (D : ℕ → Dealer) {dt : ℝ} (time : 0 ≤ dt) (chance : ∀ n, dt * (D n).calm ≤ 1)
    (lean : Holdings P ℱ (fun n q => min 1 (dt * (D n).buying q)) fun n q => min 1 (dt * (D n).selling q))
    (plain : Holdings P' ℱ' (fun n _ => dt * (D n).calm) fun n _ => dt * (D n).calm)
    {v : ℕ → ℝ} (v_nonneg : ∀ n, 0 ≤ v n) {move : ℕ → Ω → ℝ} {move' : ℕ → Ω' → ℝ}
    (price : FairMoves P ℱ v move) (price' : FairMoves P' ℱ' v move') (N : ℕ) :
    ∫ ω, (lean.held N ω : ℝ) ^ 2 ∂P
          + ∑ n ∈ Finset.range N, min (2 * (dt * (D n).calm) * (D n).pull) (1 - dt * (D n).calm) * ∫ ω, |(lean.held n ω : ℝ)| ∂P
        ≤ ∫ ω, (plain.held N ω : ℝ) ^ 2 ∂P'
      ∧ Var[fun ω => ∑ n ∈ Finset.range N, (lean.held n ω : ℝ) * move n ω; P]
        ≤ Var[fun ω => ∑ n ∈ Finset.range N, (plain.held n ω : ℝ) * move' n ω; P'] := by
  have B0 n : 0 ≤ dt * (D n).calm := mul_nonneg time (D n).calm_nonneg
  have wide (N : ℕ) : ∫ ω, (plain.held N ω : ℝ) ^ 2 ∂P' = ∑ n ∈ Finset.range N, 2 * (dt * (D n).calm) * (1 - dt * (D n).calm) := by
    induction N with
    | zero => simp [plain.start]
    | succ N ih =>
      have flat : (fun ω => drift (dt * (D N).calm) (dt * (D N).calm) (plain.held N ω))
          = fun _ => 2 * (dt * (D N).calm) * (1 - dt * (D N).calm) := by
        funext ω; unfold drift; ring
      rw [(plain.square_step N).2, ih, flat, Finset.sum_range_succ]
      simp
  have narrow (N : ℕ) : ∫ ω, (lean.held N ω : ℝ) ^ 2 ∂P
      + ∑ n ∈ Finset.range N, min (2 * (dt * (D n).calm) * (D n).pull) (1 - dt * (D n).calm) * ∫ ω, |(lean.held n ω : ℝ)| ∂P
        ≤ ∑ n ∈ Finset.range N, 2 * (dt * (D n).calm) * (1 - dt * (D n).calm) := by
    induction N with
    | zero => simp [lean.start]
    | succ N ih =>
      have step := lean.square_step N
      have pulled := (lean.abs_int N).const_mul (min (2 * (dt * (D N).calm) * (D N).pull) (1 - dt * (D N).calm))
      have less := integral_mono (step.1.add pulled) (integrable_const (2 * (dt * (D N).calm) * (1 - dt * (D N).calm))) fun ω => by
        have := lean_step (B0 N) (chance N) (D N).pull_nonneg (lean.held N ω)
        simp only [Pi.add_apply]
        rwa [(D N).buying_eq, (D N).selling_eq, ← mul_assoc, ← mul_assoc]
      rw [integral_add' step.1 pulled, integral_const_mul] at less
      simp only [integral_const, probReal_univ, one_smul] at less
      rw [step.2, Finset.sum_range_succ, Finset.sum_range_succ]
      linarith
  have less (N : ℕ) : ∫ ω, (lean.held N ω : ℝ) ^ 2 ∂P ≤ ∫ ω, (plain.held N ω : ℝ) ^ 2 ∂P' := by
    have gap : 0 ≤ ∑ n ∈ Finset.range N, min (2 * (dt * (D n).calm) * (D n).pull) (1 - dt * (D n).calm) * ∫ ω, |(lean.held n ω : ℝ)| ∂P :=
      Finset.sum_nonneg fun n _ => mul_nonneg (le_min (mul_nonneg (mul_nonneg two_pos.le (B0 n)) (D n).pull_nonneg) (sub_nonneg.2 (chance n)))
        (integral_nonneg fun ω => abs_nonneg _)
    have := narrow N
    rw [wide]
    linarith
  refine ⟨(narrow N).trans_eq (wide N).symm, ?_⟩
  rw [lean.holding_risk price, plain.holding_risk price']
  exact Finset.sum_le_sum fun n _ => mul_le_mul_of_nonneg_left (less n) (v_nonneg n)

section Reach

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P]

/-- What a bid at distance `δ` earns on an average order; `what_stays_decides` explains the terms. -/
theorem profit_of_a_bid {reach rest : Ω → ℝ} {k s stays δ : ℝ} (hk : 0 < k) (hδ : 0 ≤ δ) (measurable : Measurable reach) (reach_int : Integrable reach P)
    (rest_int : Integrable rest P) (law : ∀ d, 0 ≤ d → P.real {ω | d < reach ω} = exp (-k * d))
    (independent : IndepFun reach rest P) (no_drift : ∫ ω, rest ω ∂P = 0) :
    ∫ ω in {ω | δ < reach ω}, (s - stays * reach ω + rest ω - (s - δ)) ∂P = exp (-k * δ) * (δ - stays * (δ + 1 / k)) := by
  have filled : MeasurableSet {ω | δ < reach ω} := measurableSet_lt measurable_const measurable
  have nothing : ∫ ω in {ω | δ < reach ω}, rest ω ∂P = 0 := by
    let beyond : ℝ → ℝ := (Set.Ioi δ).indicator fun _ => 1
    have same : ({ω | δ < reach ω}.indicator rest) = fun ω => beyond (reach ω) * rest ω := by
      funext ω
      by_cases h : δ < reach ω <;> simp [beyond, Set.indicator, h]
    rw [← integral_indicator filled, same, independent.integral_fun_comp_mul_comp (f := beyond) (g := fun p => p)
      measurable.aemeasurable rest_int.aemeasurable (measurable_const.indicator measurableSet_Ioi).aestronglyMeasurable
      measurable_id.aestronglyMeasurable, no_drift, mul_zero]
  have over : ∫ ω in {ω | δ < reach ω}, (reach ω - δ) ∂P = exp (-k * δ) / k := by
    have pos : {ω | δ < reach ω}.indicator (fun ω => reach ω - δ) = fun ω => max (reach ω - δ) 0 := by
      funext ω
      by_cases h : δ < reach ω
      · simp [Set.indicator, h, h.le]
      · simp [Set.indicator, h, not_lt.1 h]
    have pos_int : Integrable (fun ω => max (reach ω - δ) 0) P := (reach_int.sub (integrable_const δ)).pos_part
    rw [← integral_indicator filled, pos, pos_int.integral_eq_integral_meas_lt (.of_forall fun ω => le_max_right _ _)]
    have tail : ∀ t ∈ Set.Ioi (0 : ℝ), P.real {ω | t < max (reach ω - δ) 0} = exp (-k * δ) * exp (-k * t) := by
      intro t ht
      have : {ω | t < max (reach ω - δ) 0} = {ω | δ + t < reach ω} := by
        ext ω
        simp only [Set.mem_ofPred_eq, lt_max_iff, not_lt.2 (le_of_lt ht), or_false]
        constructor <;> intro h <;> linarith
      rw [this, law _ (by linarith [Set.mem_Ioi.1 ht]), ← exp_add]
      ring_nf
    rw [setIntegral_congr_fun measurableSet_Ioi tail, integral_const_mul, integral_exp_mul_Ioi (by linarith)]
    simp
    ring
  have over_int : Integrable (fun ω => reach ω - δ) P := reach_int.sub (integrable_const δ)
  have sum := HasMean.add (HasMean.sub (P := P.restrict {ω | δ < reach ω}) (f := fun _ => (1 - stays) * δ) ⟨integrable_const _, rfl⟩
    ⟨(over_int.const_mul stays).integrableOn, by rw [integral_const_mul, over]⟩) ⟨rest_int.integrableOn, nothing⟩
  calc _ = ∫ ω in {ω | δ < reach ω}, ((1 - stays) * δ - stays * (reach ω - δ) + rest ω) ∂P := by congr 1; funext ω; ring
    _ = _ := by
      rw [sum.2, setIntegral_const, law δ hδ, smul_eq_mul]
      ring

/-- **What decides between gain and loss.** Every sell order runs some distance below the mid-price `s`, farther than `d` with the chance `exp (-k
d)`: this is the law of the paper, equation (20). It fills a bid at distance `δ` when it goes farther than `δ`. The part `stays` of its distance
remains in the price. Whatever else the price does until the shares are valued, `rest`, has nothing to do with the order and has no drift. Then
(1) the average profit per order is the chance of a fill times `(1 - stays) δ - stays / k`: the whole distance if nothing stays, as in the paper;
(2) a bid earns money exactly when `stays` is less than `k δ / (1 + k δ)`, so no distance helps when all of it stays;
(3) at the distance that `best_distance` finds, where the paper's dealer quotes when holding no shares at the end of a session, one half is already
too much. In a real market the distance of an order need not follow this law, `stays` may differ from order to order, and the price may run on by
itself. -/
theorem what_stays_decides {reach rest : Ω → ℝ} {k s stays : ℝ} (hk : 0 < k) (measurable : Measurable reach) (reach_int : Integrable reach P)
    (rest_int : Integrable rest P) (law : ∀ d, 0 ≤ d → P.real {ω | d < reach ω} = exp (-k * d))
    (independent : IndepFun reach rest P) (no_drift : ∫ ω, rest ω ∂P = 0) :
    let profit (δ : ℝ) : ℝ := ∫ ω in {ω | δ < reach ω}, (s - stays * reach ω + rest ω - (s - δ)) ∂P
    (∀ δ, 0 ≤ δ → profit δ = P.real {ω | δ < reach ω} * ((1 - stays) * δ - stays / k))
      ∧ (∀ δ, 0 ≤ δ → (0 < profit δ ↔ stays < k * δ / (1 + k * δ)))
      ∧ ∀ γ, 0 < γ → 1 / 2 ≤ stays → profit (log (1 + γ / k) / γ) < 0 := by
  intro profit
  have value (δ : ℝ) (hδ : 0 ≤ δ) : profit δ = exp (-k * δ) * ((1 - stays) * δ - stays / k) := by
    rw [show profit δ = _ from profit_of_a_bid hk hδ measurable reach_int rest_int law independent no_drift]
    ring
  refine ⟨fun δ hδ => by rw [value δ hδ, law δ hδ], fun δ hδ => ?_, fun γ hγ half => ?_⟩
  · have scale : (1 - stays) * δ - stays / k = (k * δ - stays * (1 + k * δ)) / k := by field_simp; ring
    have below : 0 < 1 + k * δ := by positivity
    rw [value δ hδ, mul_pos_iff_of_pos_left (exp_pos _), scale, div_pos_iff_of_pos_right hk, sub_pos, lt_div_iff₀ below]
  · have ratio : 0 < γ / k := by positivity
    have short : log (1 + γ / k) < γ / k := by
      have := log_lt_sub_one_of_pos (x := 1 + γ / k) (by positivity) (by linarith)
      linarith
    have near : log (1 + γ / k) / γ < 1 / k := by
      rw [div_lt_iff₀ hγ]
      calc _ < γ / k := short
        _ = _ := by ring
    have nonneg : 0 ≤ log (1 + γ / k) / γ := div_nonneg (log_nonneg (by linarith)) hγ.le
    rw [value _ nonneg]
    refine mul_neg_of_pos_of_neg (exp_pos _) ?_
    rw [div_eq_mul_one_div stays k]
    nlinarith

end Reach

end MarketMaking
