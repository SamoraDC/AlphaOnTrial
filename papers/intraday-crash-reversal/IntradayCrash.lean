module

public import Common
public import Mathlib.MeasureTheory.Integral.Average
public import Mathlib.Probability.ConditionalExpectation

/-!
# Zawadowski, Andor and Kertész (2006): why a price that crashed may come back, and when that pays

The authors offer two explanations of the rebound. In both, a fall is partly news, whose effect stays, and partly pressure, whose effect passes: it
comes from sellers who overreact or who must sell. From this they conclude that the rebound grows in proportion to the fall (section 2.2), and they
measure the proportion with averages over events picked by different filters. The first theorem says what this number is. The second says why somebody
is paid for buying: whoever takes over what others must sell carries a risk, and the rebound is the reward that makes the buyers take over all of it.
The third says that the averages of all filters lie on one line, as the authors argue, and where on this line a profit begins.

Real markets may break these assumptions: news and pressure can be correlated, buyers can run out of money in a crash and then cannot buy the amount
that is best for them, and the part of a fall that comes back can differ from one kind of contract to another.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory

namespace IntradayCrash

section Slope

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P]

/-- **What the slope measures.** A move is news plus pressure, the two are not correlated, and later only the pressure is taken back.
Then the slope of a regression of the later move on the first one is minus the share of pressure in the variance of the moves. -/
theorem slope_is_the_share_of_pressure {news pressure : Ω → ℝ} (hn : MemLp news 2 P) (hp : MemLp pressure 2 P)
    (unrelated : cov[news, pressure; P] = 0) :
    cov[news + pressure, -pressure; P] / Var[news + pressure; P]
      = -(Var[pressure; P] / (Var[news; P] + Var[pressure; P])) := by
  have top : cov[news + pressure, -pressure; P] = -Var[pressure; P] := by
    rw [covariance_neg_right, covariance_add_left hn hp hp, unrelated, zero_add, covariance_self hp.aemeasurable]
  have bottom : Var[news + pressure; P] = Var[news; P] + Var[pressure; P] := by
    rw [variance_add hn hp, unrelated]; ring
  rw [top, bottom, neg_div]

/-- So the slope lies between -1, all pressure, and 0, all news. -/
theorem slope_lies_between {news pressure : Ω → ℝ} (hn : MemLp news 2 P) (hp : MemLp pressure 2 P)
    (unrelated : cov[news, pressure; P] = 0) :
    -1 ≤ cov[news + pressure, -pressure; P] / Var[news + pressure; P] ∧ cov[news + pressure, -pressure; P] / Var[news + pressure; P] ≤ 0 := by
  rw [slope_is_the_share_of_pressure hn hp unrelated]
  have a := variance_nonneg news P
  have b := variance_nonneg pressure P
  exact ⟨neg_le_neg (div_le_one_of_le₀ (by linarith) (by linarith)), neg_nonpos.2 (div_nonneg b (by linarith))⟩

end Slope

section Reward

/-- What `amount` is worth to a buyer: the expected rebound less their cost, less a penalty for the risk that they carry. -/
noncomputable def worth (rebound cost aversion variance amount : ℝ) : ℝ := amount * (rebound - cost) - aversion * variance * amount ^ 2 / 2

/-- The amount that is best for this buyer. -/
noncomputable def best (rebound cost aversion variance : ℝ) : ℝ := (rebound - cost) / (aversion * variance)

theorem best_is_best {rebound cost aversion variance : ℝ} (careful : 0 < aversion) (risky : 0 < variance) (amount : ℝ) :
    worth rebound cost aversion variance amount ≤ worth rebound cost aversion variance (best rebound cost aversion variance) := by
  have positive := mul_pos careful risky
  have key : rebound - cost = aversion * variance * best rebound cost aversion variance := by
    unfold best; field_simp
  have : worth rebound cost aversion variance (best rebound cost aversion variance) - worth rebound cost aversion variance amount
      = aversion * variance * (amount - best rebound cost aversion variance) ^ 2 / 2 := by
    unfold worth; linear_combination (best rebound cost aversion variance - amount) * key
  nlinarith [mul_nonneg positive.le (sq_nonneg (amount - best rebound cost aversion variance))]

/-- **Who is paid, and by whom.** Each buyer `i` has their own `aversion` to risk; the cost and the variance are the same for all. Together they take
exactly the amount `sold` by those who must sell when the price is expected to come back by their cost plus a reward for risk. The reward grows with
what must be sold and with the variance, both highest in a crash, and shrinks with every buyer who joins and with every buyer who minds the risk less.
For `n` equal buyers it is `aversion * variance * sold / n`. -/
theorem the_rebound_pays_the_risk {Buyer : Type*} [Fintype Buyer] [Nonempty Buyer] {rebound cost variance sold : ℝ} {aversion : Buyer → ℝ}
    (careful : ∀ i, 0 < aversion i) (risky : 0 < variance) :
    ∑ i, best rebound cost (aversion i) variance = sold ↔ rebound = cost + variance * sold / ∑ i, (aversion i)⁻¹ := by
  have room : 0 < ∑ i, (aversion i)⁻¹ := Finset.sum_pos (fun i _ => inv_pos.2 (careful i)) Finset.univ_nonempty
  have total : ∑ i, best rebound cost (aversion i) variance = (rebound - cost) / variance * ∑ i, (aversion i)⁻¹ := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    have := (careful i).ne'
    unfold best; field_simp
  rw [total, ← sub_eq_iff_eq_add', eq_div_iff room.ne', div_mul_eq_mul_div, div_eq_iff risky.ne', mul_comm sold]

end Reward

section Filter

variable {Ω : Type*} {everything : MeasurableSpace Ω} {P : Measure Ω} [IsProbabilityMeasure P]

/-- **Every filter lies on one line, and the line decides between gain and loss.** `known` is what everybody knows at minute 0, the fall included.
Suppose that the later rise expected at that moment is the part `share` of the fall, the same part for every fall. Then, whatever rule picks the
events from what is known at minute 0, their average rise is that part of their average fall (the line of Figure 2). Buying them pays after costs on
average exactly when their average fall is larger than their average cost divided by the part. The cost may differ from event to event: if the spread
widens with the fall, as the authors saw on the NYSE, waiting for larger falls also raises what the fall must exceed. -/
theorem pays_iff_the_average_fall_is_large {known : MeasurableSpace Ω} (earlier : known ≤ everything) {fall later cost : Ω → ℝ} {share : ℝ}
    (hl : Integrable later P) (hc : Integrable cost P) (linear : P[later | known] =ᵐ[P] fun ω => share * fall ω) (some_pressure : 0 < share)
    {filter : Set Ω} (seen : MeasurableSet[known] filter) :
    ⨍ ω in filter, later ω ∂P = share * ⨍ ω in filter, fall ω ∂P ∧
      (0 < ⨍ ω in filter, (later ω - cost ω) ∂P ↔ (⨍ ω in filter, cost ω ∂P) / share < ⨍ ω in filter, fall ω ∂P) := by
  have total : ∫ ω in filter, later ω ∂P = share * ∫ ω in filter, fall ω ∂P := by
    rw [← setIntegral_condExp earlier hl seen, ← integral_const_mul]
    exact integral_congr_ae (ae_restrict_of_ae linear)
  have line : ⨍ ω in filter, later ω ∂P = share * ⨍ ω in filter, fall ω ∂P := by
    rw [setAverage_eq, setAverage_eq, total, smul_eq_mul, smul_eq_mul]; ring
  have left : ⨍ ω in filter, (later ω - cost ω) ∂P = ⨍ ω in filter, later ω ∂P - ⨍ ω in filter, cost ω ∂P := by
    rw [setAverage_eq, setAverage_eq, setAverage_eq, integral_sub hl.integrableOn hc.integrableOn, smul_sub]
  exact ⟨line, by rw [left, line, div_lt_iff₀' some_pressure, sub_pos]⟩

/-- The assumptions can hold, whatever the distribution of falls and later moves: the rise is a part of the fall plus a `rest` that is zero on average
and independent of the fall. Then nothing but the part of the fall can be expected at minute 0. -/
example {falls rest : Measure ℝ} [IsProbabilityMeasure falls] [IsProbabilityMeasure rest] (hf : Integrable (fun x => x) falls)
    (hr : Integrable (fun x => x) rest) (blind : ∫ x, x ∂rest = 0) (share : ℝ) :
    Integrable (fun ω : ℝ × ℝ => share * ω.1 + ω.2) (falls.prod rest) ∧
      (falls.prod rest)[fun ω : ℝ × ℝ => share * ω.1 + ω.2 | MeasurableSpace.comap Prod.fst inferInstance]
        =ᵐ[falls.prod rest] fun ω => share * ω.1 := by
  have first : Integrable (fun ω : ℝ × ℝ => share * ω.1) (falls.prod rest) := (hf.comp_fst rest).const_mul share
  have second : Integrable (fun ω : ℝ × ℝ => ω.2) (falls.prod rest) := hr.comp_snd falls
  refine ⟨first.add second, ?_⟩
  have seen : StronglyMeasurable[MeasurableSpace.comap Prod.fst inferInstance] fun ω : ℝ × ℝ => share * ω.1 :=
    ((comap_measurable Prod.fst).const_mul share).stronglyMeasurable
  have apart : Indep (MeasurableSpace.comap (Prod.snd : ℝ × ℝ → ℝ) inferInstance) (MeasurableSpace.comap Prod.fst inferInstance)
      (falls.prod rest) := (indepFun_prod (X := fun x : ℝ => x) (Y := fun x : ℝ => x) measurable_id measurable_id).symm
  have unforeseen := condExp_indep_eq measurable_snd.comap_le measurable_fst.comap_le (comap_measurable Prod.snd).stronglyMeasurable apart
  have mean : ∫ ω : ℝ × ℝ, ω.2 ∂falls.prod rest = 0 := by
    rw [integral_fun_snd (fun x : ℝ => x), blind, smul_zero]
  filter_upwards [condExp_add first second (MeasurableSpace.comap Prod.fst inferInstance), unforeseen] with ω sum zero
  have here := congrFun (condExp_of_stronglyMeasurable measurable_fst.comap_le seen first) ω
  rw [mean] at zero
  change _ = share * ω.1
  refine sum.trans ?_
  rw [Pi.add_apply, here]
  exact (congrArg (share * ω.1 + ·) zero).trans (add_zero _)

end Filter

end IntradayCrash
