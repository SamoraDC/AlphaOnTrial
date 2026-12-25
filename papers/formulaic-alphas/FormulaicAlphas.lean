module

public import Common

/-!
# Kakushadze (2016): why many weak formulas are worth more together, and what limits them

The article gives no argument for a single formula. Its argument is about their number: none of them is traded alone, and all are mixed into one
portfolio. This spreads the risk and saves trades, because one formula often buys what another one sells. The low average correlation, 15.9%, is
therefore its main number. These theorems say what follows from it: how much the mix gains, that the correlation and not the number of formulas sets
the ceiling, and what the netting of trades is worth.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory

namespace FormulaicAlphas

section Mix

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P] {n : ℕ}

/-- `n` formulas with the same variance `σ ^ 2`, any two of them with the correlation `ρ`: the variance of the mix in equal parts. -/
theorem variance_of_mix (some_formulas : 0 < n) {x : Fin n → Ω → ℝ} {σ ρ : ℝ} (square : ∀ i, MemLp (x i) 2 P)
    (same : ∀ i, Var[x i; P] = σ ^ 2) (related : ∀ i j, i ≠ j → cov[x i, x j; P] = ρ * σ ^ 2) :
    Var[fun ω => (∑ i, x i ω) / n; P] = σ ^ 2 * (1 + (n - 1) * ρ) / n := by
  have total : Var[∑ i, x i; P] = n * (σ ^ 2 * (1 + (n - 1) * ρ)) := by
    rw [variance_sum square]
    have row : ∀ i : Fin n, ∑ j, cov[x i, x j; P] = σ ^ 2 * (1 + (n - 1) * ρ) := fun i => by
      rw [← Finset.add_sum_erase _ _ (Finset.mem_univ i), covariance_self (square i).aemeasurable, same i,
        Finset.sum_congr rfl fun j hj => related i j (Finset.ne_of_mem_erase hj).symm, Finset.sum_const, Finset.card_erase_of_mem (Finset.mem_univ i),
        Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, Nat.cast_sub some_formulas]
      push_cast
      ring
    rw [Finset.sum_congr rfl fun i _ => row i, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  have shape : (fun ω => (∑ i, x i ω) / n) = fun ω => (n : ℝ)⁻¹ * (∑ i, x i) ω := by
    funext ω; simp [div_eq_inv_mul]
  have positive : (n : ℝ) ≠ 0 := by positivity
  rw [shape, variance_const_mul, total]
  field_simp

/-- What the mix does to a Sharpe ratio (average over standard deviation) when every formula has the ratio `s`. -/
noncomputable def mixedSharpe (s ρ : ℝ) (n : ℕ) : ℝ := s * √(n / (1 + (n - 1) * ρ))

/-- **The gain of mixing.** Formulas with the average `m`, the standard deviation `σ` and a correlation `ρ` that is not below zero have, mixed in equal
parts, the Sharpe ratio of one of them times the square root of `n / (1 + (n - 1) ρ)`. -/
theorem sharpe_of_mix (some_formulas : 0 < n) {x : Fin n → Ω → ℝ} {m σ ρ : ℝ} (risky : 0 < σ) (not_opposed : 0 ≤ ρ)
    (square : ∀ i, MemLp (x i) 2 P) (gain : ∀ i, ∫ ω, x i ω ∂P = m) (same : ∀ i, Var[x i; P] = σ ^ 2)
    (related : ∀ i j, i ≠ j → cov[x i, x j; P] = ρ * σ ^ 2) :
    (∫ ω, (∑ i, x i ω) / n ∂P) / √(Var[fun ω => (∑ i, x i ω) / n; P]) = mixedSharpe (m / σ) ρ n := by
  have count : (0 : ℝ) < n := by exact_mod_cast some_formulas
  have one : (1 : ℝ) ≤ n := by exact_mod_cast some_formulas
  have average : ∫ ω, (∑ i, x i ω) / n ∂P = m := by
    rw [integral_div, integral_finsetSum _ fun i _ => (square i).integrable (by norm_num)]
    simp only [gain, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    field_simp
  have inside : 0 < 1 + ((n : ℝ) - 1) * ρ := by nlinarith [mul_nonneg (sub_nonneg.2 one) not_opposed]
  rw [average, variance_of_mix some_formulas square same related, mixedSharpe, mul_div_assoc, Real.sqrt_mul (sq_nonneg σ),
    Real.sqrt_sq risky.le, Real.sqrt_div inside.le, Real.sqrt_div count.le]
  have := Real.sqrt_pos.2 inside
  have := Real.sqrt_pos.2 count
  field_simp

/-- **The ceiling.** However many such formulas are added, if they do not lose and `ρ` is above zero, the mix never exceeds the Sharpe ratio of one
formula divided by the square root of the correlation. -/
theorem correlation_sets_the_ceiling {s ρ : ℝ} (good : 0 ≤ s) (positive : 0 < ρ) (at_most_one : ρ ≤ 1) (some_formulas : 0 < n) :
    mixedSharpe s ρ n ≤ s / √ρ := by
  have one : (1 : ℝ) ≤ n := by exact_mod_cast some_formulas
  have inside : 0 < 1 + ((n : ℝ) - 1) * ρ := by nlinarith [mul_nonneg (sub_nonneg.2 one) positive.le]
  have : √((n : ℝ) / (1 + (n - 1) * ρ)) ≤ √(1 / ρ) :=
    Real.sqrt_le_sqrt ((div_le_div_iff₀ inside positive).2 (by nlinarith))
  calc mixedSharpe s ρ n ≤ s * √(1 / ρ) := mul_le_mul_of_nonneg_left this good
    _ = s / √ρ := by rw [Real.sqrt_div zero_le_one, Real.sqrt_one, mul_one_div]

/-- With the averages that the article prints (a ratio of 2.265 and a correlation of 0.1586) its 101 formulas would together have a ratio above 5.5,
if all were alike. A million of them would not reach 5.7. -/
theorem what_the_article_implies : 5.5 < mixedSharpe 2.265 0.1586 101 ∧ mixedSharpe 2.265 0.1586 1000000 < 5.7 := by
  constructor
  · have : (5.5 / 2.265 : ℝ) < √(((101 : ℕ) : ℝ) / (1 + (((101 : ℕ) : ℝ) - 1) * 0.1586)) :=
      Real.lt_sqrt_of_sq_lt (by norm_num)
    rw [mixedSharpe]
    linarith
  · have : √(((1000000 : ℕ) : ℝ) / (1 + (((1000000 : ℕ) : ℝ) - 1) * 0.1586)) < 5.7 / 2.265 :=
      (Real.sqrt_lt' (by norm_num)).2 (by norm_num)
    rw [mixedSharpe]
    linarith

end Mix

section Trades

variable {Contract : Type*} [Fintype Contract] {n : ℕ}

/-- What a change of positions trades, as a share of the capital. -/
def traded (change : Contract → ℝ) : ℝ := ∑ c, |change c|

/-- **Netting.** The mix never trades more than its formulas do on average, since a purchase of one is set off against a sale of another. -/
theorem the_mix_trades_less (change : Fin n → Contract → ℝ) :
    traded (fun c => (∑ i, change i c) / n) ≤ (∑ i, traded (change i)) / n := by
  unfold traded
  rw [Finset.sum_comm, Finset.sum_div]
  refine Finset.sum_le_sum fun c _ => ?_
  rw [abs_div, Nat.abs_cast]
  exact div_le_div_of_nonneg_right (Finset.abs_sum_le_sum_abs _ _) (Nat.cast_nonneg n)

/-- **The condition between gain and loss.** A portfolio earns money after costs exactly when what it earns per dollar traded exceeds the cost. -/
theorem pays_iff {gain cost trades : ℝ} (trading : 0 < trades) : 0 < gain - cost * trades ↔ cost < gain / trades := by
  rw [lt_div_iff₀ trading, sub_pos]

/-- **Netting pays, also with the whole capital at work.** Netted positions add up to less than the capital, so a trader scales the mix up by some
factor `k`; then the mix may trade more than a single formula does. But the scale multiplies what it earns as much as what it trades. So the mix pays
after costs whenever its formulas pay on average. `gain i` is what formula `i` earns before costs. -/
theorem the_mix_pays_first {cost k : ℝ} (costly : 0 ≤ cost) (scaled_up : 0 < k) (gain : Fin n → ℝ) (change : Fin n → Contract → ℝ)
    (average_pays : 0 < (∑ i, gain i) / n - cost * ((∑ i, traded (change i)) / n)) :
    0 < k * ((∑ i, gain i) / n) - cost * traded (fun c => k * ((∑ i, change i c) / n)) := by
  have size : traded (fun c => k * ((∑ i, change i c) / n)) = k * traded (fun c => (∑ i, change i c) / n) := by
    simp only [traded, abs_mul, abs_of_pos scaled_up, Finset.mul_sum]
  have less := mul_le_mul_of_nonneg_left (the_mix_trades_less change) costly
  rw [size]
  nlinarith [mul_pos scaled_up (lt_of_lt_of_le average_pays (sub_le_sub_left less _))]

/-- The reverse is false: two formulas that trade against each other lose money on average after costs, and their mix earns some. -/
example : ∃ change : Fin 2 → Fin 1 → ℝ, (1 : ℝ) - 2 * ((∑ i, traded (change i)) / 2) < 0 ∧
    0 < (1 : ℝ) - 2 * traded (fun c => (∑ i, change i c) / 2) := by
  refine ⟨![fun _ => 1, fun _ => -1], ?_, ?_⟩ <;> simp [traded]

end Trades

end FormulaicAlphas
