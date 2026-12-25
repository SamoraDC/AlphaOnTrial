module

public import Mathlib.MeasureTheory.Function.ConditionalExpectation.PullOut
public import Mathlib.MeasureTheory.Function.L2Space
public import Mathlib.Probability.Process.Filtration
public import Mathlib.MeasureTheory.Measure.Haar.NormedSpace
public import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
public import Mathlib.MeasureTheory.MeasurableSpace.Instances
public import Mathlib.MeasureTheory.Group.Integral
public import Mathlib.MeasureTheory.Integral.Prod
public import Mathlib.MeasureTheory.Measure.Haar.Unique

/-!
# Bouchaud, Gefen, Potters and Wyart (2004): how can prices be random when orders are not?

Buyers follow buyers for thousands of trades, and yet the price is close to a random walk. The paper answers with a model in
which the price is the sum of the impacts of all past trades, equation (12), and the impact of a trade fades.

* `Market.unpredictable_iff`: the next price change cannot be forecast exactly when the old trades give back what the expected
  next order brings.
* `Market.balanced_impact_hides_persistence`: under this balance the response to a trade is the same after one trade and after
  any number of them, and the variances of the price changes add up, however persistent the orders are. `Market.balanced_change` says why: only
  the surprise in an order moves the price. With an impact that stays,
  `Market.permanent_response` says that the response grows with every correlation of the signs, equation (19).
* `diffusive_iff`: for power laws the balance is `2 β + γ = 1`, equation (23); below it prices trend and above it they turn back.
  `every_persistence_can_be_hidden`: such a speed of fading exists for every persistence `γ` below 1.
* `following_pays_iff`: a rule that knows the past earns money after costs exactly when the forecast of the move sometimes
  exceeds the cost. `Market.balanced_leaves_nothing` and `Market.even_permanent_impact_needs_many_trades` apply it.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset

namespace PropagatorResponse

variable {Ω : Type*} [m₀ : MeasurableSpace Ω]

/-! ## The balance, for any orders and any impact -/

/-- The model (12) of the paper, from the first trade of the day on. Signs of orders may depend on their past in any way. -/
structure Market (P : Measure Ω) where
  /-- `impact k`: what is left of the impact of a trade when `k` trades have come, the propagator `G₀` of the paper -/
  impact : ℕ → ℝ
  /-- `known n`: what a trader can know just before trade `n` -/
  known : Filtration ℕ m₀
  /-- `flow n`: the sign of trade `n`, or its sign times a function of its size -/
  flow : ℕ → Ω → ℝ
  /-- `news n`: what moves the price at trade `n` and has nothing to do with orders -/
  news : ℕ → Ω → ℝ
  flow_square : ∀ n, MemLp (flow n) 2 P
  news_square : ∀ n, MemLp (news n) 2 P
  flow_seen : ∀ n, StronglyMeasurable[known (n + 1)] (flow n)
  news_seen : ∀ n, StronglyMeasurable[known (n + 1)] (news n)
  /-- nobody can forecast the news -/
  news_fair : ∀ n, P[news n | known n] =ᵐ[P] 0

namespace Market

variable {P : Measure Ω} (M : Market P)

/-- The price just before trade `n`: the impacts of all earlier trades, each as far as it is left, and the news. -/
noncomputable def price (n : ℕ) (ω : Ω) : ℝ := ∑ j ∈ range n, (M.impact (n - j) * M.flow j ω + M.news j ω)

/-- The price change from trade `n` to the next one. -/
noncomputable def change (n : ℕ) (ω : Ω) : ℝ := M.price (n + 1) ω - M.price n ω

/-- How much of the impact of all earlier trades disappears between trade `n` and the next one. -/
noncomputable def givenBack (n : ℕ) (ω : Ω) : ℝ := ∑ j ∈ range n, (M.impact (n - j) - M.impact (n + 1 - j)) * M.flow j ω

/-- The response `R(ℓ)` of the paper: the average price change over the next `ℓ` trades in the direction of trade `n`. -/
noncomputable def response (n ℓ : ℕ) : ℝ := ∫ ω, (M.price (n + ℓ) ω - M.price n ω) * M.flow n ω ∂P

/-- The balance: the old trades give back what the expected next order brings. -/
def Balanced : Prop := ∀ n, M.givenBack n =ᵐ[P] fun ω => M.impact 1 * (P[M.flow n | M.known n]) ω

theorem change_eq (n : ℕ) (ω : Ω) : M.change n ω = M.impact 1 * M.flow n ω - M.givenBack n ω + M.news n ω := by
  simp only [change, price, givenBack, sum_range_succ, sum_add_distrib, sub_mul, sum_sub_distrib, Nat.add_sub_cancel_left]
  ring

theorem price_add (n ℓ : ℕ) (ω : Ω) : M.price (n + ℓ) ω - M.price n ω = ∑ j ∈ range ℓ, M.change (n + j) ω := by
  simp only [change, add_assoc]
  exact (sum_range_sub (fun j => M.price (n + j) ω) ℓ).symm

theorem flow_known {j n : ℕ} (h : j < n) : StronglyMeasurable[M.known n] (M.flow j) :=
  (M.flow_seen j).mono (M.known.mono h)

theorem givenBack_known (n : ℕ) : StronglyMeasurable[M.known n] (M.givenBack n) :=
  Finset.stronglyMeasurable_fun_sum _ fun _ hj => (M.flow_known (mem_range.1 hj)).const_mul _

theorem givenBack_square (n : ℕ) : MemLp (M.givenBack n) 2 P :=
  memLp_finsetSum _ fun j _ => (M.flow_square j).const_mul _

theorem change_shape (n : ℕ) : M.change n = (M.impact 1 • M.flow n - M.givenBack n) + M.news n := by
  funext ω; simp [M.change_eq n ω]

theorem change_square (n : ℕ) : MemLp (M.change n) 2 P := by
  rw [M.change_shape n]
  exact (((M.flow_square n).const_smul _).sub (M.givenBack_square n)).add (M.news_square n)

theorem change_known (n : ℕ) : StronglyMeasurable[M.known (n + 1)] (M.change n) := by
  rw [M.change_shape n]
  exact (((M.flow_seen n).const_smul _).sub ((M.givenBack_known n).mono (M.known.mono n.le_succ))).add (M.news_seen n)

variable [IsProbabilityMeasure P]

/-- The best forecast of the next price change: what the expected order brings, less what the old trades give back. -/
theorem forecast (n : ℕ) :
    P[M.change n | M.known n] =ᵐ[P] fun ω => M.impact 1 * (P[M.flow n | M.known n]) ω - M.givenBack n ω := by
  have flow := (M.flow_square n).integrable one_le_two
  have back := (M.givenBack_square n).integrable one_le_two
  rw [M.change_shape n]
  have a := condExp_add (m := M.known n) ((flow.smul (M.impact 1)).sub back) ((M.news_square n).integrable one_le_two)
  have b := condExp_sub (m := M.known n) (flow.smul (M.impact 1)) back
  have c := condExp_smul (μ := P) (M.impact 1) (M.flow n) (M.known n)
  have d := condExp_of_stronglyMeasurable (M.known.le n) (M.givenBack_known n) back
  filter_upwards [a, b, c, M.news_fair n] with ω a b c e
  rw [a, Pi.add_apply, b, Pi.sub_apply, c, d, e]
  simp

/-- The next price change cannot be forecast exactly when the old trades give back what the expected next order brings. -/
theorem unpredictable_iff (n : ℕ) : P[M.change n | M.known n] =ᵐ[P] 0 ↔
    M.givenBack n =ᵐ[P] fun ω => M.impact 1 * (P[M.flow n | M.known n]) ω := by
  constructor <;> intro h <;> filter_upwards [h, M.forecast n] with ω h f
  · rw [h, Pi.zero_apply] at f; linarith
  · rw [f, h, Pi.zero_apply, sub_self]

/-- A price change that cannot be forecast has nothing to do with anything known before it. -/
theorem unrelated {n : ℕ} (fair : P[M.change n | M.known n] =ᵐ[P] 0) {x : Ω → ℝ} (seen : StronglyMeasurable[M.known n] x)
    (square : MemLp x 2 P) : ∫ ω, M.change n ω * x ω ∂P = 0 := by
  have both : Integrable (M.change n * x) P := (M.change_square n).integrable_mul square
  have pull := condExp_mul_of_stronglyMeasurable_right seen both ((M.change_square n).integrable one_le_two)
  calc ∫ ω, M.change n ω * x ω ∂P = ∫ ω, (P[M.change n * x | M.known n]) ω ∂P := (integral_condExp (M.known.le n)).symm
    _ = ∫ _, (0 : ℝ) ∂P := integral_congr_ae (by
        filter_upwards [pull, fair] with ω p f
        rw [p, Pi.mul_apply, f, Pi.zero_apply, zero_mul])
    _ = 0 := integral_zero _ _

/-- The puzzle and its solution, for orders that follow each other in any way. If the impact of old trades fades by exactly
as much as the expected next order brings, nobody can forecast the price, the response to a trade is the same after one trade and
after `ℓ` trades, and the variances of the price changes add up as in a random walk. -/
theorem balanced_impact_hides_persistence (balance : M.Balanced) :
    (∀ n, P[M.change n | M.known n] =ᵐ[P] 0) ∧ (∀ n ℓ, 1 ≤ ℓ → M.response n ℓ = M.response n 1) ∧
      ∀ n ℓ, ∫ ω, (M.price (n + ℓ) ω - M.price n ω) ^ 2 ∂P = ∑ j ∈ range ℓ, ∫ ω, M.change (n + j) ω ^ 2 ∂P := by
  have fair : ∀ n, P[M.change n | M.known n] =ᵐ[P] 0 := fun n => (M.unpredictable_iff n).2 (balance n)
  have moves : ∀ n ℓ, MemLp (fun ω => M.price (n + ℓ) ω - M.price n ω) 2 P := fun n ℓ => by
    simp only [M.price_add n ℓ]
    exact memLp_finsetSum _ fun j _ => M.change_square _
  have next : ∀ n ℓ ω, M.price (n + (ℓ + 1)) ω - M.price n ω = (M.price (n + ℓ) ω - M.price n ω) + M.change (n + ℓ) ω :=
    fun n ℓ ω => by simp only [M.price_add, sum_range_succ]
  refine ⟨fair, fun n ℓ h => ?_, fun n ℓ => ?_⟩
  · induction ℓ, h using Nat.le_induction with
    | base => rfl
    | succ ℓ h ih =>
      have zero := M.unrelated (fair (n + ℓ)) (M.flow_known (by omega : n < n + ℓ)) (M.flow_square n)
      rw [← ih]
      unfold response
      simp only [next, add_mul]
      have a : Integrable (fun ω => (M.price (n + ℓ) ω - M.price n ω) * M.flow n ω) P := (moves n ℓ).integrable_mul (M.flow_square n)
      have b : Integrable (fun ω => M.change (n + ℓ) ω * M.flow n ω) P := (M.change_square _).integrable_mul (M.flow_square n)
      rw [integral_add a b, zero, add_zero]
  · induction ℓ with
    | zero => simp
    | succ ℓ ih =>
      have seen : StronglyMeasurable[M.known (n + ℓ)] fun ω => M.price (n + ℓ) ω - M.price n ω := by
        simp only [M.price_add n ℓ]
        refine Finset.stronglyMeasurable_fun_sum _ fun j hj => (M.change_known (n + j)).mono (M.known.mono ?_)
        have := mem_range.1 hj
        omega
      have zero := M.unrelated (fair (n + ℓ)) seen (moves n ℓ)
      have expand : ∀ ω, (M.price (n + (ℓ + 1)) ω - M.price n ω) ^ 2 = (M.price (n + ℓ) ω - M.price n ω) ^ 2
          + 2 * (M.change (n + ℓ) ω * (M.price (n + ℓ) ω - M.price n ω)) + M.change (n + ℓ) ω ^ 2 := fun ω => by
        rw [next]; ring
      have cross : Integrable (fun ω => 2 * (M.change (n + ℓ) ω * (M.price (n + ℓ) ω - M.price n ω))) P :=
        ((M.change_square _).integrable_mul (moves n ℓ)).const_mul 2
      simp only [expand]
      have old : Integrable (fun ω => (M.price (n + ℓ) ω - M.price n ω) ^ 2) P := (moves n ℓ).integrable_sq
      have new : Integrable (fun ω => M.change (n + ℓ) ω ^ 2) P := (M.change_square _).integrable_sq
      have both : Integrable (fun ω => (M.price (n + ℓ) ω - M.price n ω) ^ 2
          + 2 * (M.change (n + ℓ) ω * (M.price (n + ℓ) ω - M.price n ω))) P := old.add cross
      rw [integral_add both new, integral_add old cross, integral_const_mul, zero, mul_zero, add_zero, ih, sum_range_succ]

omit [IsProbabilityMeasure P] in
/-- In balance the price moves only by the surprise in the orders. An order that was expected moves it little, because the price has
moved before the order came; an order on the other side moves it by nearly twice the impact. -/
theorem balanced_change (balance : M.Balanced) (n : ℕ) :
    M.change n =ᵐ[P] fun ω => M.impact 1 * (M.flow n ω - (P[M.flow n | M.known n]) ω) + M.news n ω := by
  filter_upwards [balance n] with ω h
  rw [M.change_eq, h]
  ring

omit [IsProbabilityMeasure P] in
/-- Equation (19). If the impact stayed, the response would grow with every correlation between the signs. The news must have
nothing to do with the earlier trade, as in the paper. -/
theorem permanent_response (stays : ∀ k, 1 ≤ k → M.impact k = M.impact 1) (n ℓ : ℕ)
    (apart : ∀ j, ∫ ω, M.news (n + j) ω * M.flow n ω ∂P = 0) :
    M.response n ℓ = M.impact 1 * ∑ j ∈ range ℓ, ∫ ω, M.flow (n + j) ω * M.flow n ω ∂P := by
  have none : ∀ k ω, M.givenBack k ω = 0 := fun k ω => sum_eq_zero fun j hj => by
    have := mem_range.1 hj
    rw [stays (k - j) (by omega), stays (k + 1 - j) (by omega), sub_self, zero_mul]
  have a : ∀ j, Integrable (fun ω => M.impact 1 * (M.flow (n + j) ω * M.flow n ω)) P := fun j =>
    ((M.flow_square _).integrable_mul (M.flow_square n)).const_mul _
  have b : ∀ j, Integrable (fun ω => M.news (n + j) ω * M.flow n ω) P := fun j =>
    (M.news_square _).integrable_mul (M.flow_square n)
  have each : ∀ ω, (M.price (n + ℓ) ω - M.price n ω) * M.flow n ω
      = ∑ j ∈ range ℓ, (M.impact 1 * (M.flow (n + j) ω * M.flow n ω) + M.news (n + j) ω * M.flow n ω) := fun ω => by
    rw [M.price_add, sum_mul]
    refine sum_congr rfl fun j _ => ?_
    rw [M.change_eq, none]; ring
  unfold response
  simp only [each]
  have ab : ∀ j ∈ range ℓ, Integrable (fun ω => M.impact 1 * (M.flow (n + j) ω * M.flow n ω) + M.news (n + j) ω * M.flow n ω) P :=
    fun j _ => (a j).add (b j)
  rw [integral_finsetSum _ ab, mul_sum]
  refine sum_congr rfl fun j _ => ?_
  rw [integral_add (a j) (b j), apart j, add_zero, integral_const_mul]

end Market

/-! ## The balance of the two exponents -/

section Exponents

/-- What a trade at time `u` adds to the price change between 0 and `T`: a new trade its impact, an old one the change of what
is left of it. `old` is 1 when trades before time 0 count, and 0 when the market opens at time 0. -/
noncomputable def share (G : ℝ → ℝ) (old T u : ℝ) : ℝ :=
  if 0 ≤ u ∧ u < T then G (T - u) else if u < 0 then old * (G (T - u) - G (-u)) else 0

/-- Average squared price change over the time `T`, equation (20) in continuous time: the sum over all pairs of trades. `C` is
the correlation of their signs. Where the integral does not exist Lean calls it 0, so a positive value also says that it exists. -/
noncomputable def squaredMove (G C : ℝ → ℝ) (old T : ℝ) : ℝ := ∫ u, ∫ v, share G old T u * share G old T v * C (u - v)

variable {G C : ℝ → ℝ} {β γ : ℝ}

theorem share_scales (fades : ∀ c > 0, ∀ x > 0, G (c * x) = c ^ (-β) * G x) (old : ℝ) {T : ℝ} (hT : 0 < T) (u : ℝ) :
    share G old T (T * u) = T ^ (-β) * share G old 1 u := by
  have a : 0 ≤ T * u ↔ 0 ≤ u := mul_nonneg_iff_of_pos_left hT
  have b : T * u < T ↔ u < 1 := mul_lt_iff_lt_one_right hT
  have c : T * u < 0 ↔ u < 0 := by constructor <;> intro h <;> nlinarith
  unfold share
  simp only [a, b, c]
  split_ifs with h k
  · rw [show T - T * u = T * (1 - u) by ring, fades T hT _ (by linarith [h.2])]
  · rw [show T - T * u = T * (1 - u) by ring, show -(T * u) = T * -u by ring, fades T hT _ (by linarith), fades T hT _ (by linarith)]
    ring
  · simp

/-- The variance follows a power law with the exponent `2 - 2β - γ` of the paper. -/
theorem squaredMove_scales (fades : ∀ c > 0, ∀ x > 0, G (c * x) = c ^ (-β) * G x)
    (persists : ∀ c > 0, ∀ x, C (c * x) = c ^ (-γ) * C x) (old : ℝ) {T : ℝ} (hT : 0 < T) :
    squaredMove G C old T = T ^ (2 - 2 * β - γ) * squaredMove G C old 1 := by
  have stretch : ∀ f : ℝ → ℝ, ∫ u, f u = T * ∫ u, f (T * u) := fun f => by
    rw [Measure.integral_comp_mul_left f T, abs_of_pos (inv_pos.2 hT), smul_eq_mul, ← mul_assoc, mul_inv_cancel₀ hT.ne', one_mul]
  have power : T ^ (2 - 2 * β - γ) = T * T * (T ^ (-β) * T ^ (-β) * T ^ (-γ)) := by
    rw [← Real.rpow_add hT, ← Real.rpow_add hT, show T * T = T ^ (2 : ℝ) by rw [Real.rpow_two, sq], ← Real.rpow_add hT]
    ring_nf
  unfold squaredMove
  rw [stretch]
  have inner : ∀ u, ∫ v, share G old T (T * u) * share G old T v * C (T * u - v)
      = T * (T ^ (-β) * T ^ (-β) * T ^ (-γ)) * ∫ v, share G old 1 u * share G old 1 v * C (u - v) := fun u => by
    have each : ∀ v, share G old T (T * u) * share G old T (T * v) * C (T * u - T * v)
        = T ^ (-β) * T ^ (-β) * T ^ (-γ) * (share G old 1 u * share G old 1 v * C (u - v)) := fun v => by
      rw [share_scales fades old hT, share_scales fades old hT, show T * u - T * v = T * (u - v) by ring, persists T hT]
      ring
    rw [stretch]
    simp only [each, integral_const_mul]
    ring
  simp only [inner, integral_const_mul]
  rw [power]
  ring

/-- Equation (23). The impact of a trade fades like `t ^ (-β)` and the correlation of the signs like `t ^ (-γ)`. Then the price
moves like a random walk, its variance in proportion to time, exactly when `2β + γ = 1`. If the impact fades more slowly the
variance grows faster than time (prices trend), if it fades faster the variance grows more slowly (prices turn back). -/
theorem diffusive_iff (fades : ∀ c > 0, ∀ x > 0, G (c * x) = c ^ (-β) * G x)
    (persists : ∀ c > 0, ∀ x, C (c * x) = c ^ (-γ) * C x) (old : ℝ) (moves : 0 < squaredMove G C old 1) :
    ((∀ T > 0, squaredMove G C old T = T * squaredMove G C old 1) ↔ 2 * β + γ = 1) ∧
      ((∀ T > 1, T * squaredMove G C old 1 < squaredMove G C old T) ↔ 2 * β + γ < 1) ∧
      ((∀ T > 1, squaredMove G C old T < T * squaredMove G C old 1) ↔ 1 < 2 * β + γ) := by
  have law : ∀ T > 0, squaredMove G C old T = T ^ (2 - 2 * β - γ) * squaredMove G C old 1 := fun T hT =>
    squaredMove_scales fades persists old hT
  have one : ∀ T : ℝ, T = T ^ (1 : ℝ) := fun T => (Real.rpow_one T).symm
  have two : (1 : ℝ) < 2 := one_lt_two
  refine ⟨⟨fun h => ?_, fun h T hT => ?_⟩, ⟨fun h => ?_, fun h T hT => ?_⟩, ⟨fun h => ?_, fun h T hT => ?_⟩⟩
  · have a := mul_right_cancel₀ moves.ne' ((law 2 two_pos).symm.trans (h 2 two_pos))
    rw [one 2, ← Real.rpow_mul two_pos.le, one_mul] at a
    have := (Real.rpow_right_inj two_pos two.ne').1 a
    linarith
  · rw [law T hT, show 2 - 2 * β - γ = 1 by linarith, Real.rpow_one]
  · have a := lt_of_mul_lt_mul_right ((h 2 two).trans_eq (law 2 two_pos)) moves.le
    rw [one 2, ← Real.rpow_mul two_pos.le, one_mul] at a
    have := (Real.rpow_lt_rpow_left_iff two).1 a
    linarith
  · rw [law T (by linarith)]
    refine mul_lt_mul_of_pos_right ?_ moves
    conv_lhs => rw [one T]
    exact Real.rpow_lt_rpow_of_exponent_lt hT (by linarith)
  · have a := lt_of_mul_lt_mul_right ((law 2 two_pos).symm.trans_lt (h 2 two)) moves.le
    rw [one 2, ← Real.rpow_mul two_pos.le, one_mul] at a
    have := (Real.rpow_lt_rpow_left_iff two).1 a
    linarith
  · rw [law T (by linarith)]
    refine mul_lt_mul_of_pos_right ?_ moves
    conv_rhs => rw [one T]
    exact Real.rpow_lt_rpow_of_exponent_lt hT (by linarith)

end Exponents

/-! ### The hypotheses of `diffusive_iff` can hold together -/

section Possible

variable {β γ : ℝ}

/-- A power of the distance to a trade, up to distance one. -/
noncomputable def near (s x : ℝ) : ℝ := (Set.Ioc (0 : ℝ) 1).indicator (fun x => x ^ (-s)) x

theorem near_nonneg (s x : ℝ) : 0 ≤ near s x := by
  unfold near; exact Set.indicator_nonneg (fun _ (h : _ ∈ Set.Ioc (0 : ℝ) 1) => Real.rpow_nonneg h.1.le _) _

theorem near_integrable {s : ℝ} (h : s < 1) : Integrable (near s) := by
  have a := (intervalIntegral.intervalIntegrable_rpow' (a := 0) (b := 1) (r := -s) (by linarith)).1
  exact (integrable_indicator_iff measurableSet_Ioc).2 a

theorem product_le (hβ : 0 ≤ β) (hγ : 0 ≤ γ) {a b : ℝ} (ha : 0 < a) (hb : 0 < b) :
    a ^ (-β) * b ^ (-γ) ≤ a ^ (-(β + γ)) + b ^ (-(β + γ)) := by
  have pa := Real.rpow_nonneg ha.le (-(β + γ))
  have pb := Real.rpow_nonneg hb.le (-(β + γ))
  rcases le_total a b with h | h
  · have : b ^ (-γ) ≤ a ^ (-γ) := Real.rpow_le_rpow_of_nonpos ha h (by linarith)
    calc a ^ (-β) * b ^ (-γ) ≤ a ^ (-β) * a ^ (-γ) := mul_le_mul_of_nonneg_left this (Real.rpow_nonneg ha.le _)
      _ = a ^ (-(β + γ)) := by rw [← Real.rpow_add ha]; ring_nf
      _ ≤ _ := by linarith
  · have : a ^ (-β) ≤ b ^ (-β) := Real.rpow_le_rpow_of_nonpos hb h (by linarith)
    calc a ^ (-β) * b ^ (-γ) ≤ b ^ (-β) * b ^ (-γ) := mul_le_mul_of_nonneg_right this (Real.rpow_nonneg hb.le _)
      _ = b ^ (-(β + γ)) := by rw [← Real.rpow_add hb]; ring_nf
      _ ≤ _ := by linarith

/-- The hypotheses of `diffusive_iff` hold together for every persistence and every fading with `β + γ < 1`: the variance is a
true, positive number. -/
theorem power_laws_move (hβ : 0 ≤ β) (hγ : 0 ≤ γ) (h : β + γ < 1) :
    0 < squaredMove (fun t => t ^ (-β)) (fun t => |t| ^ (-γ)) 0 1 := by
  set s := β + γ with hs
  let g : ℝ → ℝ := (Set.Ico (0 : ℝ) 1).indicator fun u => (1 - u) ^ (-β)
  have shape : share (fun t => t ^ (-β)) 0 1 = g := by
    funext u
    simp only [g, share, zero_mul, ite_self, Set.indicator_apply, Set.mem_Ico]
  have g_nonneg : ∀ u, 0 ≤ g u := fun u => Set.indicator_nonneg (fun _ k => Real.rpow_nonneg (by linarith [k.2]) _) _
  have g_seen : Measurable g := ((measurable_const.sub measurable_id).pow_const _).indicator measurableSet_Ico
  have g_le : ∀ u, g u ≤ near β (1 - u) := fun u => by
    by_cases k : u ∈ Set.Ico (0 : ℝ) 1
    · have : 1 - u ∈ Set.Ioc (0 : ℝ) 1 := ⟨by linarith [k.2], by linarith [k.1]⟩
      simp [g, near, k, this]
    · rw [show g u = 0 from Set.indicator_of_notMem k _]; exact near_nonneg _ _
  have g_int : Integrable g := ((near_integrable (by linarith : β < 1)).comp_sub_left 1).mono' g_seen.aestronglyMeasurable
    (ae_of_all _ fun u => by rw [Real.norm_of_nonneg (g_nonneg u)]; exact g_le u)
  have one_le : ∀ u ∈ Set.Ico (0 : ℝ) 1, 1 ≤ g u := fun u k => by
    rw [show g u = (1 - u) ^ (-β) from Set.indicator_of_mem k _]
    exact Real.one_le_rpow_of_pos_of_le_one_of_nonpos (by linarith [k.2]) (by linarith [k.1]) (by linarith)
  let f : ℝ → ℝ → ℝ := fun u v => g v * |u - v| ^ (-γ)
  let bound : ℝ → ℝ → ℝ := fun u v => near s (1 - v) + near s (u - v) + near s (v - u)
  have near_int := near_integrable h
  have bound_int : ∀ u, Integrable (bound u) := fun u =>
    ((near_int.comp_sub_left 1).add (near_int.comp_sub_left u)).add (near_int.comp_sub_right u)
  have bound_sum : ∀ u, ∫ v, bound u v = 3 * ∫ x, near s x := fun u => by
    have a : ∫ v, bound u v = (∫ v, (near s (1 - v) + near s (u - v))) + ∫ v, near s (v - u) :=
      integral_add ((near_int.comp_sub_left 1).add (near_int.comp_sub_left u)) (near_int.comp_sub_right u)
    rw [a, integral_add (near_int.comp_sub_left 1) (near_int.comp_sub_left u), integral_sub_left_eq_self (near s) volume 1,
      integral_sub_left_eq_self (near s) volume u, integral_sub_right_eq_self (near s) u]
    ring
  have f_nonneg : ∀ u v, 0 ≤ f u v := fun u v => mul_nonneg (g_nonneg v) (Real.rpow_nonneg (abs_nonneg _) _)
  have f_le : ∀ u ∈ Set.Ico (0 : ℝ) 1, ∀ v, v ≠ u → f u v ≤ bound u v := fun u hu v other => by
    have p1 := near_nonneg s (1 - v)
    have p2 := near_nonneg s (u - v)
    have p3 := near_nonneg s (v - u)
    by_cases k : v ∈ Set.Ico (0 : ℝ) 1
    · have in1 : 1 - v ∈ Set.Ioc (0 : ℝ) 1 := ⟨by linarith [k.2], by linarith [k.1]⟩
      have e1 : near s (1 - v) = (1 - v) ^ (-s) := Set.indicator_of_mem in1 _
      have far : |u - v| ≤ 1 := by rw [abs_le]; constructor <;> linarith [k.1, k.2, hu.1, hu.2]
      have e2 : |u - v| ^ (-s) ≤ near s (u - v) + near s (v - u) := by
        rcases lt_or_gt_of_ne other with l | l
        · have : u - v ∈ Set.Ioc (0 : ℝ) 1 := ⟨by linarith, (le_abs_self _).trans far⟩
          rw [abs_of_pos this.1, show near s (u - v) = (u - v) ^ (-s) from Set.indicator_of_mem this _]; linarith
        · have : v - u ∈ Set.Ioc (0 : ℝ) 1 := ⟨by linarith, by linarith [k.2, hu.1]⟩
          rw [abs_sub_comm, abs_of_pos this.1, show near s (v - u) = (v - u) ^ (-s) from Set.indicator_of_mem this _]; linarith
      have := product_le hβ hγ in1.1 (abs_pos.2 (sub_ne_zero.2 other.symm))
      calc f u v = (1 - v) ^ (-β) * |u - v| ^ (-γ) := by
            show g v * _ = _
            rw [show g v = (1 - v) ^ (-β) from Set.indicator_of_mem k _]
        _ ≤ bound u v := by show _ ≤ near s (1 - v) + near s (u - v) + near s (v - u); rw [e1]; linarith
    · have : f u v = 0 := by show g v * _ = 0; rw [show g v = 0 from Set.indicator_of_notMem k _, zero_mul]
      rw [this]; exact add_nonneg (add_nonneg p1 p2) p3
  have f_seen : Measurable (Function.uncurry f) :=
    (g_seen.comp measurable_snd).mul ((continuous_abs.measurable.comp (measurable_fst.sub measurable_snd)).pow_const _)
  have others : ∀ u : ℝ, ∀ᵐ v, v ≠ u := fun u => by simp [ae_iff]
  have f_int : ∀ u ∈ Set.Ico (0 : ℝ) 1, Integrable (f u) := fun u hu =>
    (bound_int u).mono' (f_seen.comp measurable_prodMk_left).aestronglyMeasurable (by
      filter_upwards [others u] with v k
      rw [Real.norm_of_nonneg (f_nonneg u v)]; exact f_le u hu v k)
  let total : ℝ → ℝ := fun u => ∫ v, f u v
  have total_nonneg : ∀ u, 0 ≤ total u := fun u => integral_nonneg (f_nonneg u)
  have total_le : ∀ u ∈ Set.Ico (0 : ℝ) 1, total u ≤ 3 * ∫ x, near s x := fun u hu => by
    rw [← bound_sum u]
    exact integral_mono_ae (f_int u hu) (bound_int u) (by filter_upwards [others u] with v k using f_le u hu v k)
  have unit : Integrable ((Set.Ico (0 : ℝ) 1).indicator fun _ => (1 : ℝ)) :=
    (integrable_indicator_iff measurableSet_Ico).2 (integrableOn_const (by simp) (by simp))
  have unit_sum : ∫ v, (Set.Ico (0 : ℝ) 1).indicator (fun _ => (1 : ℝ)) v = 1 := by
    rw [integral_indicator measurableSet_Ico]; simp
  have total_ge : ∀ u ∈ Set.Ico (0 : ℝ) 1, 1 ≤ total u := fun u hu => by
    rw [← unit_sum]
    refine integral_mono_ae unit (f_int u hu) ?_
    filter_upwards [others u] with v other
    by_cases k : v ∈ Set.Ico (0 : ℝ) 1
    · rw [Set.indicator_of_mem k]
      have far : |u - v| ≤ 1 := by rw [abs_le]; constructor <;> linarith [k.1, k.2, hu.1, hu.2]
      exact one_le_mul_of_one_le_of_one_le (one_le v k)
        (Real.one_le_rpow_of_pos_of_le_one_of_nonpos (abs_pos.2 (sub_ne_zero.2 other.symm)) far (by linarith))
    · rw [Set.indicator_of_notMem k]; exact f_nonneg u v
  have total_seen : StronglyMeasurable total := f_seen.stronglyMeasurable.integral_prod_right
  have outer_le : ∀ u, g u * total u ≤ g u * (3 * ∫ x, near s x) := fun u => by
    by_cases k : u ∈ Set.Ico (0 : ℝ) 1
    · exact mul_le_mul_of_nonneg_left (total_le u k) (g_nonneg u)
    · rw [show g u = 0 from Set.indicator_of_notMem k _, zero_mul, zero_mul]
  have outer : Integrable fun u => g u * total u := (g_int.mul_const _).mono'
    (g_seen.stronglyMeasurable.mul total_seen).aestronglyMeasurable
    (ae_of_all _ fun u => by rw [Real.norm_of_nonneg (mul_nonneg (g_nonneg u) (total_nonneg u))]; exact outer_le u)
  have same : squaredMove (fun t => t ^ (-β)) (fun t => |t| ^ (-γ)) 0 1 = ∫ u, g u * total u := by
    unfold squaredMove
    rw [shape]
    refine integral_congr_ae (ae_of_all _ fun u => ?_)
    show ∫ v, g u * g v * |u - v| ^ (-γ) = g u * ∫ v, g v * |u - v| ^ (-γ)
    simp only [mul_assoc, integral_const_mul]
  rw [same]
  refine lt_of_lt_of_le one_pos (unit_sum.symm.le.trans (integral_mono unit outer fun u => ?_))
  by_cases k : u ∈ Set.Ico (0 : ℝ) 1
  · rw [Set.indicator_of_mem k]; exact one_le_mul_of_one_le_of_one_le (one_le u k) (total_ge u k)
  · rw [Set.indicator_of_notMem k]; exact mul_nonneg (g_nonneg u) (total_nonneg u)

/-- For every persistence `0 ≤ γ < 1` of the orders there is a speed at which impact can fade, `β = (1 - γ) / 2`, so that the variance
of the price is positive and grows in proportion to time. -/
theorem every_persistence_can_be_hidden (hγ : 0 ≤ γ) (h : γ < 1) :
    0 < squaredMove (fun t => t ^ (-((1 - γ) / 2))) (fun t => |t| ^ (-γ)) 0 1 ∧
      ∀ T > 0, squaredMove (fun t => t ^ (-((1 - γ) / 2))) (fun t => |t| ^ (-γ)) 0 T
        = T * squaredMove (fun t => t ^ (-((1 - γ) / 2))) (fun t => |t| ^ (-γ)) 0 1 := by
  have moves := power_laws_move (β := (1 - γ) / 2) (by linarith) hγ (by linarith)
  exact ⟨moves, (diffusive_iff (β := (1 - γ) / 2) (γ := γ) (fun c hc x hx => Real.mul_rpow hc.le hx.le)
    (fun c hc x => by simp only [abs_mul, abs_of_pos hc]; exact Real.mul_rpow hc.le (abs_nonneg x)) 0 moves).1.2 (by ring)⟩

end Possible

/-! ## What the persistence is worth to a trader -/

section Following

variable {Ω : Type*} {known m₀ : MeasurableSpace Ω} {P : Measure Ω} [IsProbabilityMeasure P]

/-- What a position earns on average: `position` times the move of the price, less `cost` for a round trip of size one. -/
noncomputable def gain {m₀ : MeasurableSpace Ω} (P : Measure Ω) (position move : Ω → ℝ) (cost : ℝ) : ℝ :=
  ∫ ω, (position ω * move ω - cost * |position ω|) ∂P

/-- A rule that uses only what is known, takes at most one unit on either side and earns money after costs. -/
def Pays {m₀ : MeasurableSpace Ω} (P : Measure Ω) (known : MeasurableSpace Ω) (move : Ω → ℝ) (cost : ℝ) : Prop :=
  ∃ position : Ω → ℝ, StronglyMeasurable[known] position ∧ (∀ ω, |position ω| ≤ 1) ∧ 0 < gain P position move cost

theorem gain_eq (sub : known ≤ m₀) {position move : Ω → ℝ} (cost : ℝ) (int : Integrable move P)
    (seen : StronglyMeasurable[known] position) (small : ∀ ω, |position ω| ≤ 1) :
    gain P position move cost = ∫ ω, (position ω * (P[move | known]) ω - cost * |position ω|) ∂P := by
  have bound : ∀ᵐ ω ∂P, ‖position ω‖ ≤ 1 := ae_of_all _ small
  have here := (seen.mono sub).aestronglyMeasurable (μ := P)
  have one : Integrable position P := Integrable.of_bound here 1 bound
  have paid : Integrable (fun ω => cost * |position ω|) P := one.abs.const_mul cost
  have pull := condExp_stronglyMeasurable_mul_of_bound sub seen int 1 bound
  unfold gain
  rw [integral_sub (int.bdd_mul here bound) paid, integral_sub (integrable_condExp.bdd_mul here bound) paid]
  congr 1
  calc ∫ ω, position ω * move ω ∂P = ∫ ω, (P[position * move | known]) ω ∂P := (integral_condExp sub).symm
    _ = _ := integral_congr_ae pull

/-- The condition between gain and loss. Some rule that knows the past earns money after costs exactly when the best forecast
of the move is sometimes larger than the cost of a round trip. How often the forecast is right does not matter. -/
theorem following_pays_iff (sub : known ≤ m₀) {move : Ω → ℝ} (cost : ℝ) (int : Integrable move P) :
    Pays P known move cost ↔ ¬ ∀ᵐ ω ∂P, |(P[move | known]) ω| ≤ cost := by
  set edge := P[move | known] with edge_def
  have edge_seen : StronglyMeasurable[known] edge := stronglyMeasurable_condExp
  have edge_int : Integrable edge P := integrable_condExp
  constructor
  · rintro ⟨position, seen, small, wins⟩ never
    rw [gain_eq sub cost int seen small] at wins
    refine absurd wins (not_lt.2 (integral_nonpos_of_ae ?_))
    filter_upwards [never] with ω h
    have : position ω * edge ω ≤ |position ω| * cost :=
      (le_abs_self _).trans ((abs_mul _ _).le.trans (mul_le_mul_of_nonneg_left h (abs_nonneg _)))
    simp only [Pi.zero_apply]
    linarith
  · intro sometimes
    let strong : Set Ω := {ω | cost < |edge ω|}
    have strong_seen : MeasurableSet[known] strong := measurableSet_lt measurable_const (continuous_abs.measurable.comp edge_seen.measurable)
    let position : Ω → ℝ := strong.indicator fun ω => if 0 ≤ edge ω then 1 else -1
    have seen : StronglyMeasurable[known] position := StronglyMeasurable.indicator
      (StronglyMeasurable.ite (measurableSet_le measurable_const edge_seen.measurable)
        stronglyMeasurable_const stronglyMeasurable_const) strong_seen
    have small : ∀ ω, |position ω| ≤ 1 := fun ω => by
      simp only [position, Set.indicator_apply]
      split_ifs <;> simp
    refine ⟨position, seen, small, ?_⟩
    have value : ∀ ω, position ω * edge ω - cost * |position ω| = strong.indicator (fun ω => |edge ω| - cost) ω := fun ω => by
      simp only [position, Set.indicator_apply]
      split_ifs with h k
      · rw [abs_of_nonneg k]; simp
      · rw [abs_of_neg (not_le.1 k)]; simp
      · simp
    rw [gain_eq sub cost int seen small]
    simp only [← edge_def, value]
    have positive : 0 ≤ strong.indicator fun ω => |edge ω| - cost := fun ω => by
      simp only [Pi.zero_apply, Set.indicator_apply]
      split_ifs with h
      · exact (sub_pos.2 h).le
      · exact le_rfl
    rw [integral_pos_iff_support_of_nonneg positive ((edge_int.abs.sub (integrable_const cost)).indicator (sub _ strong_seen))]
    have support : Function.support (strong.indicator fun ω => |edge ω| - cost) = strong := by
      ext ω
      simp only [Function.mem_support, Set.indicator_apply, ne_eq, ite_eq_right_iff, not_forall]
      exact ⟨fun ⟨h, _⟩ => h, fun h => ⟨h, (sub_pos.2 h).ne'⟩⟩
    rw [support, pos_iff_ne_zero]
    intro none
    refine sometimes ?_
    rw [ae_iff]
    simpa only [not_le] using none

namespace Market

variable (M : Market P)

/-- In balance nobody earns anything from the past of the orders, not even without costs, however long the position is held and
although the signs repeat. -/
theorem balanced_leaves_nothing (balance : M.Balanced) (n ℓ : ℕ) {cost : ℝ} (costly : 0 ≤ cost) :
    ¬ Pays P (M.known n) (fun ω => M.price (n + ℓ) ω - M.price n ω) cost := by
  have move : (fun ω => M.price (n + ℓ) ω - M.price n ω) = ∑ j ∈ range ℓ, M.change (n + j) := by
    funext ω; simp [M.price_add]
  have int : ∀ j ∈ range ℓ, Integrable (M.change (n + j)) P := fun j _ => (M.change_square _).integrable one_le_two
  rw [move, following_pays_iff (M.known.le n) cost (integrable_finsetSum' _ int), not_not]
  have each : ∀ j, P[M.change (n + j) | M.known n] =ᵐ[P] 0 := fun j => by
    have tower := condExp_condExp_of_le (μ := P) (f := M.change (n + j)) (M.known.mono (Nat.le_add_right n j)) (M.known.le _)
    refine tower.symm.trans ((condExp_congr_ae ((M.unpredictable_iff (n + j)).2 (balance _))).trans ?_)
    rw [condExp_zero]
  filter_upwards [condExp_finsetSum int (M.known n), ae_all_iff.2 each] with ω sum h
  rw [sum, Finset.sum_apply, sum_eq_zero fun j _ => h j, abs_zero]
  exact costly

/-- The most that persistence could ever be worth. Even if the impact of every trade stayed, a rule that holds for `ℓ` trades
cannot earn anything as long as `ℓ` impacts do not exceed the cost of a round trip: it needs more than cost / impact trades on one side. -/
theorem even_permanent_impact_needs_many_trades (stays : ∀ k, 1 ≤ k → M.impact k = M.impact 1)
    (signs : ∀ n ω, |M.flow n ω| ≤ 1) (n ℓ : ℕ) {cost : ℝ} (few : ℓ * |M.impact 1| ≤ cost) :
    ¬ Pays P (M.known n) (fun ω => M.price (n + ℓ) ω - M.price n ω) cost := by
  have move : (fun ω => M.price (n + ℓ) ω - M.price n ω)
      = ∑ j ∈ range ℓ, (M.impact 1 • M.flow (n + j)) + ∑ j ∈ range ℓ, M.news (n + j) := by
    funext ω
    have none : ∀ k, M.givenBack k ω = 0 := fun k => sum_eq_zero fun j hj => by
      have := mem_range.1 hj
      rw [stays (k - j) (by omega), stays (k + 1 - j) (by omega), sub_self, zero_mul]
    simp [M.price_add, M.change_eq, none, sum_add_distrib]
  have flow_int : Integrable (∑ j ∈ range ℓ, (M.impact 1 • M.flow (n + j))) P :=
    integrable_finsetSum' _ fun j _ => ((M.flow_square _).integrable one_le_two).smul _
  have news_int : ∀ j ∈ range ℓ, Integrable (M.news (n + j)) P := fun j _ => (M.news_square _).integrable one_le_two
  have all_news : Integrable (∑ j ∈ range ℓ, M.news (n + j)) P := integrable_finsetSum' _ news_int
  rw [move, following_pays_iff (M.known.le n) cost (flow_int.add all_news), not_not]
  have silent : P[∑ j ∈ range ℓ, M.news (n + j) | M.known n] =ᵐ[P] 0 := by
    refine (condExp_finsetSum news_int _).trans ?_
    have each : ∀ j, P[M.news (n + j) | M.known n] =ᵐ[P] 0 := fun j => by
      have tower := condExp_condExp_of_le (μ := P) (f := M.news (n + j)) (M.known.mono (Nat.le_add_right n j)) (M.known.le _)
      refine tower.symm.trans ((condExp_congr_ae (M.news_fair (n + j))).trans ?_)
      rw [condExp_zero]
    have every := ae_all_iff.2 each
    filter_upwards [every] with ω h
    simp [h]
  have largest : ∀ᵐ ω ∂P, |(∑ j ∈ range ℓ, (M.impact 1 • M.flow (n + j))) ω| ≤ cost := ae_of_all _ fun ω => by
    refine le_trans ?_ few
    rw [Finset.sum_apply]
    refine (abs_sum_le_sum_abs _ _).trans ?_
    calc ∑ j ∈ range ℓ, |(M.impact 1 • M.flow (n + j)) ω| ≤ ∑ _j ∈ range ℓ, |M.impact 1| := sum_le_sum fun j _ => by
          rw [Pi.smul_apply, smul_eq_mul, abs_mul]
          exact mul_le_of_le_one_right (abs_nonneg _) (signs _ _)
      _ = ℓ * |M.impact 1| := by simp
  filter_upwards [condExp_add (m := M.known n) flow_int all_news, silent, ae_bdd_abs_condExp_of_ae_bdd_abs (m := M.known n) largest] with ω a b c
  rw [a, Pi.add_apply, b, Pi.zero_apply, add_zero]
  exact c

end Market

end Following

/-! ## The assumptions of the balance can hold together -/

section Examples

/-- The most persistent orders there are: a coin decides whether the day has only buyers or only sellers. -/
noncomputable def coin : Measure Bool := (2⁻¹ : ENNReal) • Measure.dirac true + (2⁻¹ : ENNReal) • Measure.dirac false

instance : IsProbabilityMeasure coin := ⟨by simp [coin, ENNReal.inv_two_add_inv_two]⟩

/-- Everybody knows the side of the day once the first trade is done. -/
def seen : Filtration ℕ (inferInstance : MeasurableSpace Bool) where
  seq n := if n = 0 then ⊥ else ⊤
  mono' i j h := by
    dsimp only
    split_ifs with a b
    · exact le_rfl
    · exact bot_le
    · omega
    · exact le_rfl
  le' _ := le_top

theorem seen_first : (seen 0 : MeasurableSpace Bool) = ⊥ := rfl

theorem seen_later {n : ℕ} (h : n ≠ 0) : (seen n : MeasurableSpace Bool) = ⊤ := ite_eq_right h

/-- The price jumps once, and every later trade only replaces the impact of the one before it. -/
noncomputable def oneSidedDay : Market coin where
  impact k := if k = 1 then 1 else 0
  known := seen
  flow _ side := if side then 1 else -1
  news _ _ := 0
  flow_square _ := MemLp.of_bound (measurable_of_finite _).aestronglyMeasurable 1 (ae_of_all _ fun side => by cases side <;> simp)
  news_square _ := MemLp.zero'
  flow_seen n := by rw [seen_later n.succ_ne_zero]; exact measurable_from_top.stronglyMeasurable
  news_seen _ := stronglyMeasurable_const
  news_fair _ := Filter.EventuallyEq.of_eq condExp_zero

/-- Its impact is balanced: signs that repeat for ever and a price that nobody can forecast. -/
example : oneSidedDay.Balanced := by
  intro n
  rcases n with _ | k
  · refine Filter.EventuallyEq.of_eq ?_
    change oneSidedDay.givenBack 0 = fun ω => oneSidedDay.impact 1 * (coin[oneSidedDay.flow 0 | seen 0]) ω
    rw [seen_first, condExp_bot]
    funext side
    have fair : ∫ side, (if side then (1 : ℝ) else -1) ∂coin = 0 := by
      unfold coin
      rw [integral_add_measure (Integrable.of_finite.smul_measure (by simp)) (Integrable.of_finite.smul_measure (by simp)),
         integral_smul_measure, integral_smul_measure]
      simp
    simp [Market.givenBack, oneSidedDay, fair]
  · refine Filter.EventuallyEq.of_eq ?_
    have own : StronglyMeasurable[oneSidedDay.known (k + 1)] (oneSidedDay.flow (k + 1)) := oneSidedDay.flow_seen k
    rw [condExp_of_stronglyMeasurable (oneSidedDay.known.le _) own ((oneSidedDay.flow_square _).integrable one_le_two)]
    funext side
    simp only [Market.givenBack, oneSidedDay]
    rw [sum_range_succ, sum_eq_zero fun j hj => ?_]
    · have two : k + 1 + 1 - k ≠ 1 := by omega
      simp [two]
    · have := mem_range.1 hj
      have a : k + 1 - j ≠ 1 := by omega
      have b : k + 1 + 1 - j ≠ 1 := by omega
      simp [a, b]

end Examples

end PropagatorResponse
