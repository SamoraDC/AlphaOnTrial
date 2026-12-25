module

public import FormulaicAlphas

/-!
# Kakushadze (2016) on futures of Binance after 2020: mixing divides the risk, not the lack of a gain

The article mixes many weak formulas, because a mix swings less than each of them. This multiplies the gain per unit of risk, whatever its sign, and
adds nothing to the gain itself. So a mix can earn something for two reasons only: its formulas earn something on average, or its weights know which
of them will. Setting off purchases against sales lowers the costs, but it cannot create a gain that is not there.
-/

@[expose] public section

open MeasureTheory

namespace FormulaicAlphasOutcome

open FormulaicAlphas

variable {n : ℕ}

/-- What the formulas are expected to earn, on average over the formulas. -/
noncomputable def average (gain : Fin n → ℝ) : ℝ := (∑ i, gain i) / n

/-- What the weights know: how much more weight than an equal part goes to formulas that earn more than the average one. It is zero for
equal parts, and also when all formulas earn the same. -/
noncomputable def knowledge (weight gain : Fin n → ℝ) : ℝ := ∑ i, (weight i - 1 / n) * (gain i - average gain)

/-- What a mix earns from any list of gains when its weights add up to one: the average plus what the weights know. -/
theorem split_of_any_weights (some_formulas : 0 < n) {weight : Fin n → ℝ} (all_of_it : ∑ i, weight i = 1) (gain : Fin n → ℝ) :
    ∑ i, weight i * gain i = average gain + knowledge weight gain := by
  have count : (n : ℝ) ≠ 0 := by positivity
  have whole : ∑ i, gain i = n * average gain := by rw [average]; field_simp
  have apart : ∀ i, (weight i - 1 / n) * (gain i - average gain)
      = weight i * gain i - average gain * weight i - 1 / n * gain i + 1 / n * average gain := fun i => by ring
  simp only [knowledge, apart, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum, all_of_it, whole, Finset.sum_const,
    Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  field_simp
  ring

/-- **Where the gain of a mix comes from.** For any number of formulas, any weights that add up to one, negative ones included, and returns that move
together in any way: the mix earns what the average formula earns plus what the weights know. The correlation and the number of formulas do not
appear. -/
theorem gain_of_any_mix {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} (some_formulas : 0 < n) {x : Fin n → Ω → ℝ} {weight : Fin n → ℝ}
    (has_average : ∀ i, Integrable (x i) P) (all_of_it : ∑ i, weight i = 1) :
    ∫ ω, ∑ i, weight i * x i ω ∂P = average (fun i => ∫ ω, x i ω ∂P) + knowledge weight fun i => ∫ ω, x i ω ∂P := by
  rw [integral_finsetSum _ fun i _ => (has_average i).const_mul _]
  simp only [integral_const_mul]
  exact split_of_any_weights some_formulas all_of_it fun i => ∫ ω, x i ω ∂P

/-- **The same for weights that change.** Weights that are chosen anew again and again, such as equal parts of the ten best formulas of the past year,
are random themselves. If they add up to one at all times, the mix still earns what the average formula earns plus what the weights know. -/
theorem gain_of_changing_weights {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} (some_formulas : 0 < n) {x weight : Fin n → Ω → ℝ}
    (all_of_it : ∀ ω, ∑ i, weight i ω = 1) (has_average : Integrable (fun ω => average fun i => x i ω) P)
    (has_knowledge : Integrable (fun ω => knowledge (fun i => weight i ω) fun i => x i ω) P) :
    ∫ ω, ∑ i, weight i ω * x i ω ∂P =
      ∫ ω, average (fun i => x i ω) ∂P + ∫ ω, knowledge (fun i => weight i ω) (fun i => x i ω) ∂P := by
  rw [← integral_add has_average has_knowledge]
  exact integral_congr_ae (.of_forall fun ω => split_of_any_weights some_formulas (all_of_it ω) fun i => x i ω)

/-- **The condition.** The mix is expected to earn something exactly when what the average formula earns and what the weights know add up to more than
zero. -/
theorem a_mix_gains_iff {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} (some_formulas : 0 < n) {x : Fin n → Ω → ℝ} {weight : Fin n → ℝ}
    (has_average : ∀ i, Integrable (x i) P) (all_of_it : ∑ i, weight i = 1) :
    0 < ∫ ω, ∑ i, weight i * x i ω ∂P ↔ -average (fun i => ∫ ω, x i ω ∂P) < knowledge weight fun i => ∫ ω, x i ω ∂P := by
  rw [gain_of_any_mix some_formulas has_average all_of_it]
  constructor <;> intro h <;> linarith

/-- Equal parts know nothing. -/
theorem equal_parts_know_nothing (gain : Fin n → ℝ) : knowledge (fun _ => 1 / (n : ℝ)) gain = 0 := by simp [knowledge]

/-- **A mix keeps the sign.** For formulas that are alike, the mix has a ratio of gain to risk above zero exactly when each of them has such a ratio.
If they lose, the mix loses at least as much per unit of risk, because the risk is spread and the loss is not. -/
theorem mixing_keeps_the_sign {s ρ : ℝ} (some_formulas : 0 < n) (not_opposed : 0 ≤ ρ) (at_most_one : ρ ≤ 1) :
    (0 < mixedSharpe s ρ n ↔ 0 < s) ∧ (s ≤ 0 → mixedSharpe s ρ n ≤ s) := by
  have one : (1 : ℝ) ≤ n := by exact_mod_cast some_formulas
  have inside : 0 < 1 + ((n : ℝ) - 1) * ρ := by nlinarith [mul_nonneg (sub_nonneg.2 one) not_opposed]
  have more : 1 ≤ √((n : ℝ) / (1 + (n - 1) * ρ)) :=
    Real.one_le_sqrt.2 ((one_le_div₀ inside).2 (by nlinarith [mul_nonneg (sub_nonneg.2 one) (sub_nonneg.2 at_most_one)]))
  refine ⟨mul_pos_iff_of_pos_right (by linarith), fun loses => ?_⟩
  rw [mixedSharpe]
  nlinarith

/-- **Netting cannot save it.** The counterpart of `the_mix_pays_first`: if the formulas earn nothing on average before costs, their mix in equal
parts loses money as soon as it trades, however many of the trades are set off and whatever its size `k`. -/
theorem netting_cannot_save_it {Contract : Type*} [Fintype Contract] {cost k : ℝ} (costly : 0 < cost) (scaled_up : 0 < k) (gain : Fin n → ℝ)
    (change : Fin n → Contract → ℝ) (worthless : average gain ≤ 0) (trades : 0 < traded fun c => k * ((∑ i, change i c) / n)) :
    k * average gain - cost * traded (fun c => k * ((∑ i, change i c) / n)) < 0 := by
  nlinarith [mul_pos costly trades, mul_nonneg scaled_up.le (neg_nonneg.2 worthless)]

/-- A portfolio with the ratio `s` of gain to risk pays for its costs exactly when that ratio exceeds the costs per unit of risk. -/
theorem pays_iff_ratio {s risk costs : ℝ} (risky : 0 < risk) : 0 < s * risk - costs ↔ costs / risk < s := by
  rw [div_lt_iff₀ risky, sub_pos]

-- measured: sharpe.after_sample.estimate
/-- Yearly Sharpe ratio of the average formula before costs, 2021 to 2026. -/
noncomputable def formulaRatio : ℝ := -0.00257655
-- measured: sharpe.after_sample.std_error
/-- Its standard error. -/
noncomputable def formulaError : ℝ := 0.120831
-- measured: unshared.after_sample.estimate
/-- What two formulas do not share, in percent: 100 less their average correlation. -/
noncomputable def unshared : ℝ := 90.5776
-- measured: mix.after_sample.estimate
/-- What all formulas in equal parts earned before costs, in percent per year. -/
noncomputable def mixGain : ℝ := -1.52067
-- measured: mix.after_sample.net.estimate
/-- The same after costs. -/
noncomputable def mixKept : ℝ := -26.2043
-- measured: mix[The mix = as designed][Sharpe ratio before]
/-- Its Sharpe ratio before costs. -/
noncomputable def mixRatio : ℝ := -0.0529765
-- measured: picked.after_sample.estimate
/-- What the ten best formulas of the past year earned before costs: weights that try to know. -/
noncomputable def bestGain : ℝ := -9.02144

/-- The ratio before costs that the mix needed to pay for its trades: its costs over its risk. -/
noncomputable def needed : ℝ := (mixGain - mixKept) / (mixGain / mixRatio)

/-- **On which side the market was.** The measured averages of the formulas, of their mix and of the ten best of the past year all lie below zero
before costs, though none of them clearly. That the true averages are not above zero remains an assumption. The mix would have needed a ratio of 0.86.
-/
theorem on_the_losing_side :
    formulaRatio < 0 ∧ mixGain < 0 ∧ bestGain < 0 ∧ 0.85 < needed ∧ needed < 0.87 ∧ mixRatio < needed := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> norm_num [formulaRatio, mixGain, bestGain, needed, mixKept, mixRatio]

/-- Bad luck is not enough to explain it: if the average formula were better than measured by twice the standard error, a mix of 100 formulas
that are alike would still miss what the costs take. -/
theorem not_even_with_luck : mixedSharpe (formulaRatio + 2 * formulaError) (1 - unshared / 100) 100 < needed := by
  have root : √(((100 : ℕ) : ℝ) / (1 + (((100 : ℕ) : ℝ) - 1) * (1 - unshared / 100))) < 3.2 :=
    (Real.sqrt_lt' (by norm_num)).2 (by norm_num [unshared])
  have better : (0 : ℝ) < formulaRatio + 2 * formulaError := by norm_num [formulaRatio, formulaError]
  calc mixedSharpe (formulaRatio + 2 * formulaError) (1 - unshared / 100) 100 < (formulaRatio + 2 * formulaError) * 3.2 :=
        mul_lt_mul_of_pos_left root better
    _ < needed := by norm_num [formulaRatio, formulaError, needed, mixGain, mixKept, mixRatio]

end FormulaicAlphasOutcome
