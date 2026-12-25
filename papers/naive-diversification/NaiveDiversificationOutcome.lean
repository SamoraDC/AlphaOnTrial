module

public import Common
public import Mathlib.Analysis.SpecialFunctions.NonIntegrable
public import Mathlib.Probability.Distributions.Gaussian.Real
public import Mathlib.Probability.Independence.InfinitePi
public import Mathlib.Probability.StrongLaw

/-!
# DeMiguel, Garlappi and Uppal (2009): what went wrong with the optimised weights, and why no sample settles it

The paper divides the raw weights of the optimiser by their net sum, long minus short (equation 1). If this sum falls into every
range just above zero with a chance at least proportional to the length of the range, while the raw position and its gain or loss do
not vanish too, the total position and the return of the portfolio have no finite average, and more months do not help: the average
position grows without bound. Dividing by the gross sum, long plus short, or selling nothing short, avoids it. Even for a rule
with a finite variation, a lead as small as the measured one needs more than a century to stand out.
-/

@[expose] public section

open Common Filter MeasureTheory ProbabilityTheory Set

namespace NaiveDiversificationOutcome

variable {Asset Ω : Type*} [Fintype Asset] [MeasurableSpace Ω]

/-- The net sum of raw weights, long minus short. -/
def net (x : Asset → ℝ) : ℝ := ∑ i, x i

/-- The gross sum of weights, long plus short. -/
def gross (x : Asset → ℝ) : ℝ := ∑ i, |x i|

/-- Equation (1) of the paper: the raw weights divided by the absolute value of their net sum. -/
noncomputable def normalised (x : Asset → ℝ) (i : Asset) : ℝ := x i / |net x|

/-- The net sum can come out just above zero while `X` is not small: for any set of values between 0 and `ε`, the chance that the
sum falls into it and `|X|` is at least `δ` is at least `c` times its length. Estimates with a density, such as normal ones, are
expected to behave like this if long and short positions can cancel; that a market gives such weights is an assumption. -/
def ComesNearZero (P : Measure Ω) (raw : Ω → Asset → ℝ) (X : Ω → ℝ) : Prop :=
  ∃ δ ε c : ℝ, 0 < δ ∧ 0 < ε ∧ 0 < c ∧
    ENNReal.ofReal c • volume.restrict (Ioc 0 ε) ≤ (P.restrict {ω | δ ≤ |X ω|}).map (fun ω => net (raw ω))

theorem gross_normalised (x : Asset → ℝ) : gross (normalised x) = gross x / |net x| := by
  simp [gross, normalised, abs_div, Finset.sum_div]

theorem gross_nonneg (x : Asset → ℝ) : 0 ≤ gross x := Finset.sum_nonneg fun _ _ => abs_nonneg _

theorem measurable_net : Measurable (net : (Asset → ℝ) → ℝ) := by unfold net; fun_prop

theorem measurable_gross : Measurable (gross : (Asset → ℝ) → ℝ) := by unfold gross; fun_prop

/-- One divided by a number that comes near zero in this way has no finite average, because `1/s` has no finite area next to zero. -/
theorem ratio_has_no_average {P : Measure Ω} {raw : Ω → Asset → ℝ} (raw_meas : Measurable raw) {X : Ω → ℝ}
    (X_meas : Measurable X) (near : ComesNearZero P raw X) : ¬ Integrable (fun ω => X ω / |net (raw ω)|) P := by
  obtain ⟨δ, ε, c, δ_pos, ε_pos, c_pos, dense⟩ := near
  intro finite
  have sum : Measurable fun ω => net (raw ω) := measurable_net.comp raw_meas
  have shape : Measurable ((Ioc 0 ε).indicator fun s : ℝ => s⁻¹) := measurable_inv.indicator measurableSet_Ioc
  have small : Integrable (fun ω => (Ioc 0 ε).indicator (fun s : ℝ => s⁻¹) (net (raw ω))) (P.restrict {ω | δ ≤ |X ω|}) := by
    refine ((finite.norm.const_mul δ⁻¹).restrict).mono' (shape.comp sum).aestronglyMeasurable ?_
    filter_upwards [ae_restrict_mem (measurableSet_le measurable_const (by fun_prop : Measurable fun ω => |X ω|))] with ω large
    by_cases inside : net (raw ω) ∈ Ioc 0 ε
    · rw [indicator_of_mem inside, Real.norm_eq_abs, Real.norm_eq_abs, abs_div, abs_abs, abs_inv, inv_mul_eq_div,
        div_right_comm, ← one_div]
      exact div_le_div_of_nonneg_right ((one_le_div δ_pos).2 large) (abs_nonneg _)
    · rw [indicator_of_notMem inside, norm_zero]
      positivity
  have line := ((integrable_map_measure shape.aestronglyMeasurable sum.aemeasurable).2 small).mono_measure dense
  have lebesgue := (integrable_smul_measure (ENNReal.ofReal_pos.2 c_pos).ne' ENNReal.ofReal_ne_top).1 line
  have near_zero : IntegrableOn (fun s : ℝ => s⁻¹) (Ioc 0 ε) :=
    IntegrableOn.congr_fun lebesgue (fun s inside => indicator_of_mem inside _) measurableSet_Ioc
  rcases intervalIntegrable_inv_iff.1 ((intervalIntegrable_iff_integrableOn_Ioc_of_le ε_pos.le).2 near_zero) with same | away
  · exact ε_pos.ne same
  · exact away left_mem_uIcc

/-- **What went wrong.** `raw` are the weights that the optimiser wants, `r` the returns of the next month. If the net sum comes near zero
while the gross sum does not, the total position after division has no finite average, and neither has the bill of whoever builds it
from cash at a cost per trade. If the sum comes near zero while the raw weights gain or lose something, the return has no finite average
either: there is no true average return, and no true Sharpe ratio, that a sample could estimate. -/
theorem net_scaling_has_no_average {P : Measure Ω} {raw r : Ω → Asset → ℝ} (raw_meas : Measurable raw) (r_meas : Measurable r) :
    (ComesNearZero P raw (fun ω => gross (raw ω)) → ¬ Integrable (fun ω => gross (normalised (raw ω))) P) ∧
    (ComesNearZero P raw (fun ω => ∑ i, raw ω i * r ω i) → ¬ Integrable (fun ω => ∑ i, normalised (raw ω) i * r ω i) P) := by
  refine ⟨fun near => ?_, fun near => ?_⟩
  · simpa only [gross_normalised] using ratio_has_no_average (X := fun ω => gross (raw ω)) raw_meas (measurable_gross.comp raw_meas) near
  · have ratio := ratio_has_no_average raw_meas (by fun_prop) near
    simpa only [normalised, div_mul_eq_mul_div, ← Finset.sum_div] using ratio

/-- Averages of independent draws of a quantity that is never negative and has no finite average grow without bound. -/
theorem average_grows {P : Measure Ω} [IsProbabilityMeasure P] {Y : ℕ → Ω → ℝ} (meas : ∀ s, Measurable (Y s))
    (nonneg : ∀ s ω, 0 ≤ Y s ω) (apart : Pairwise fun s t => Y s ⟂ᵢ[P] Y t) (alike : ∀ s, IdentDistrib (Y s) (Y 0) P P)
    (endless : ¬ Integrable (Y 0) P) : ∀ᵐ ω ∂P, Tendsto (fun n : ℕ => (∑ s ∈ Finset.range n, Y s ω) / n) atTop atTop := by
  have cut (K : ℝ) : Measurable fun y : ℝ => min y K := by fun_prop
  have bounded (K : ℕ) : Integrable (fun ω => min (Y 0 ω) K) P := by
    refine Integrable.of_bound ((cut K).comp (meas 0)).aestronglyMeasurable (K : ℝ) (ae_of_all _ fun ω => ?_)
    rw [Real.norm_eq_abs, abs_of_nonneg (le_min (nonneg 0 ω) K.cast_nonneg)]
    exact min_le_right _ _
  have law : ∀ᵐ ω ∂P, ∀ K : ℕ, Tendsto (fun n : ℕ => (∑ s ∈ Finset.range n, min (Y s ω) K) / n) atTop
      (nhds (∫ ω, min (Y 0 ω) K ∂P)) :=
    ae_all_iff.2 fun K => strong_law_ae_real (fun s ω => min (Y s ω) (K : ℝ)) (bounded K)
      (fun s t differ => (apart differ).comp (cut K) (cut K)) fun s => (alike s).comp (cut K)
  have high (B : ℝ) : ∃ K : ℕ, B < ∫ ω, min (Y 0 ω) K ∂P := by
    by_contra low
    push Not at low
    have limit (ω : Ω) : Tendsto (fun K : ℕ => min (Y 0 ω) K) atTop (nhds (Y 0 ω)) := by
      obtain ⟨K, beyond⟩ := exists_nat_ge (Y 0 ω)
      exact tendsto_atTop_of_eventually_const fun L (later : K ≤ L) => min_eq_left (beyond.trans (by exact_mod_cast later))
    refine endless ⟨(meas 0).aestronglyMeasurable, lt_of_le_of_lt ?_ (ENNReal.ofReal_lt_top (r := B))⟩
    calc ∫⁻ ω, ‖Y 0 ω‖ₑ ∂P = ∫⁻ ω, liminf (fun K : ℕ => ‖min (Y 0 ω) K‖ₑ) atTop ∂P :=
          lintegral_congr fun ω => (limit ω).eNorm.liminf_eq.symm
      _ ≤ liminf (fun K : ℕ => ∫⁻ ω, ‖min (Y 0 ω) K‖ₑ ∂P) atTop :=
          lintegral_liminf_le' fun K => (bounded K).aestronglyMeasurable.eNorm
      _ ≤ ENNReal.ofReal B := ?_
    · refine liminf_le_of_frequently_le' (Frequently.of_forall fun K => ?_)
      have value := ofReal_integral_norm_eq_lintegral_eNorm (bounded K)
      rw [← value]
      refine ENNReal.ofReal_le_ofReal (le_trans (le_of_eq (integral_congr_ae (ae_of_all _ fun ω => ?_))) (low K))
      exact abs_of_nonneg (le_min (nonneg 0 ω) K.cast_nonneg)
  filter_upwards [law] with ω settles
  refine tendsto_atTop.2 fun B => ?_
  obtain ⟨K, above⟩ := high B
  filter_upwards [(settles K).eventually_const_lt above] with n passed
  refine passed.le.trans (div_le_div_of_nonneg_right (Finset.sum_le_sum fun s _ => min_le_left _ _) n.cast_nonneg)

/-- **More months do not help.** The average position over the months grows without bound, with probability one. Weights of neighbouring
months may depend on each other, since their windows overlap; it is assumed that months a whole window apart are independent and alike. Real
markets, where risk and averages change slowly, meet this only roughly. -/
theorem more_months_do_not_help {P : Measure Ω} [IsProbabilityMeasure P] {raw : ℕ → Ω → Asset → ℝ}
    (meas : ∀ t, Measurable (raw t)) {window : ℕ} (some_past : 0 < window)
    (apart : Pairwise fun s t => raw (window * s) ⟂ᵢ[P] raw (window * t))
    (alike : ∀ s, IdentDistrib (raw (window * s)) (raw 0) P P)
    (near : ComesNearZero P (raw 0) (fun ω => gross (raw 0 ω))) :
    ∀ᵐ ω ∂P, Tendsto (fun n : ℕ => (∑ t ∈ Finset.range n, gross (normalised (raw t ω))) / n) atTop atTop := by
  have size : Measurable fun x : Asset → ℝ => gross (normalised x) := by
    simp only [gross_normalised]
    unfold gross net
    fun_prop
  have apart_months := average_grows (P := P) (Y := fun s ω => gross (normalised (raw (window * s) ω)))
    (fun s => size.comp (meas _)) (fun s ω => gross_nonneg _) (fun s t differ => (apart differ).comp size size)
    (fun s => by simpa [Function.comp_def] using (alike s).comp size)
    (by simpa using (net_scaling_has_no_average (meas 0) (meas 0)).1 near)
  filter_upwards [apart_months] with ω grows
  have blocks : Tendsto (fun n : ℕ => n / window) atTop atTop := Nat.tendsto_div_const_atTop some_past.ne'
  refine tendsto_atTop_mono' _ ?_ ((grows.comp blocks).atTop_div_const (r := 2 * (window : ℝ)) (by positivity))
  filter_upwards [blocks.eventually_ge_atTop 1] with n enough
  have some_months : 0 < n := Nat.pos_of_ne_zero fun none => by simp [none] at enough
  have few : (n : ℝ) ≤ 2 * window * (n / window : ℕ) := by
    have : n < window * (n / window) + window := by
      have := Nat.div_add_mod n window
      have := Nat.mod_lt n some_past
      omega
    have : window ≤ window * (n / window) := Nat.le_mul_of_pos_right _ enough
    exact_mod_cast (show n ≤ 2 * window * (n / window) by rw [mul_assoc]; omega)
  have part : ∑ s ∈ Finset.range (n / window), gross (normalised (raw (window * s) ω))
      ≤ ∑ t ∈ Finset.range n, gross (normalised (raw t ω)) := by
    rw [← Finset.sum_image (f := fun t => gross (normalised (raw t ω))) (g := fun s => window * s)
      fun s _ t _ same => Nat.eq_of_mul_eq_mul_left some_past same]
    refine Finset.sum_le_sum_of_subset_of_nonneg (fun t => ?_) fun t _ _ => gross_nonneg _
    simp only [Finset.mem_image, Finset.mem_range]
    rintro ⟨s, early, rfl⟩
    exact (Nat.mul_lt_mul_of_pos_left early some_past).trans_le (Nat.mul_div_le n window)
  have total := Finset.sum_nonneg fun t (_ : t ∈ Finset.range (n / window)) => gross_nonneg (normalised (raw (window * t) ω))
  simp only [Function.comp_apply, div_div]
  refine (div_le_div_of_nonneg_left total (by positivity) ?_).trans (div_le_div_of_nonneg_right part n.cast_nonneg)
  linarith

/-- **The remedy.** Weights divided by their gross sum can never move more than the asset that moves most (`most`), however close to
zero the net sum is. Without short sales both sums are the same, so a rule without short sales has this protection already. -/
theorem gross_scaling_is_bounded {x r : Asset → ℝ} {most : ℝ} (moves : ∀ i, |r i| ≤ most) (invested : 0 < gross x) :
    |∑ i, x i / gross x * r i| ≤ most ∧ ((∀ i, 0 ≤ x i) → normalised x = fun i => x i / gross x) := by
  constructor
  · calc |∑ i, x i / gross x * r i| ≤ ∑ i, |x i / gross x * r i| := Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ i, |x i| / gross x * most := Finset.sum_le_sum fun i _ => by
          rw [abs_mul, abs_div, abs_of_pos invested]
          exact mul_le_mul_of_nonneg_left (moves i) (by positivity)
      _ = most := by rw [← Finset.sum_mul, ← Finset.sum_div, ← gross, div_self invested.ne', one_mul]
  · intro long
    have same : gross x = net x := Finset.sum_congr rfl fun i _ => abs_of_nonneg (long i)
    funext i
    rw [normalised, ← same, abs_of_pos invested]

-- measured: equal_minus_mean_variance.in_sample.n
/-- Months in the sample of the paper. -/
noncomputable def months : ℝ := 377
-- measured: equal_minus_mean_variance.in_sample.t
noncomputable def t : ℝ := 0.939531

/-- **At best a century.** A lead that has a finite variation `σ` per month, the same in all months, and that would be expected to show the
t-value of the paper's sample after its 377 months, is expected to reach a t-value of two only after more than 1700 months, that
is 141 years. The error is taken to fall with the root of the number of months; for a difference of two Sharpe ratios this holds only
in large samples and with returns that are not too wild. The weights of the theorems above break it. -/
theorem more_than_a_century {lead σ m : ℝ} (ahead : 0 < lead) (noise : 0 < σ) (time : 0 ≤ m) (seen : expectedT lead σ months = t)
    (clear : 2 ≤ expectedT lead σ m) : 1700 < m := by
  have := (observations_needed (n := months) ahead noise (by norm_num [months]) time (by norm_num : (0 : ℝ) < 2)).1 clear
  rw [seen] at this
  refine lt_of_lt_of_le ?_ this
  norm_num [months, t]

open Measure in
/-- All assumptions about the weights can hold together: one asset sold short with weight 1, another held with weight 1 plus a normal
error, new every month. The net sum is the error itself. The windows have 120 months, as in the paper, and the held asset stands
still while the other gains 1. -/
example :
    let P : Measure (ℕ → ℝ) := infinitePi fun _ => gaussianReal 0 1
    let raw : ℕ → (ℕ → ℝ) → Fin 2 → ℝ := fun t z => ![1 + z t, -1]
    (∀ t, Measurable (raw t)) ∧ (Pairwise fun s t => raw (120 * s) ⟂ᵢ[P] raw (120 * t)) ∧
      (∀ s, IdentDistrib (raw (120 * s)) (raw 0) P P) ∧ ComesNearZero P (raw 0) (fun z => gross (raw 0 z)) ∧
      ComesNearZero P (raw 0) (fun z => ∑ i, raw 0 z i * ![0, 1] i) := by
  intro P raw
  let shape : ℝ → Fin 2 → ℝ := fun x => ![1 + x, -1]
  have shape_meas : Measurable shape := by
    refine Measurable.of_eval fun i => ?_
    fin_cases i
    · simp [shape]
      fun_prop
    · simp [shape]
  have law (t : ℕ) : P.map (fun z => z t) = gaussianReal 0 1 := infinitePi_map_eval _ t
  have near (X : (ℕ → ℝ) → ℝ) (large : ∀ z, 1 ≤ |X z|) : ComesNearZero P (raw 0) X := by
    refine ⟨1, 1, gaussianPDFReal 0 1 1, one_pos, one_pos, gaussianPDFReal_pos _ _ _ one_ne_zero, ?_⟩
    have all : {z | 1 ≤ |X z|} = univ := eq_univ_of_forall large
    have sum : (fun z => net (raw 0 z)) = fun z => z 0 := by
      funext z
      simp [net, raw]
    rw [all, Measure.restrict_univ, sum, law, gaussianReal_of_var_ne_zero _ one_ne_zero, ← withDensity_const,
      ← withDensity_indicator measurableSet_Ioc]
    refine withDensity_mono (ae_of_all _ fun x => ?_)
    by_cases inside : x ∈ Ioc (0 : ℝ) 1
    · rw [indicator_of_mem inside]
      refine ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_left (Real.exp_le_exp.2 ?_) (by positivity))
      have : x ^ 2 ≤ 1 := by nlinarith [inside.1, inside.2]
      norm_num
      linarith
    · rw [indicator_of_notMem inside]
      exact bot_le
  refine ⟨fun t => shape_meas.comp (measurable_pi_apply t), fun s t differ => ?_, fun s => ?_, near _ fun z => ?_, near _ fun z => ?_⟩
  · have := (iIndepFun_infinitePi (P := fun _ : ℕ => gaussianReal 0 1) (X := fun _ x => x) fun _ => measurable_id).indepFun
      (show 120 * s ≠ 120 * t by omega)
    exact this.comp shape_meas shape_meas
  · exact (IdentDistrib.mk (f := fun z : ℕ → ℝ => z (120 * s)) (g := fun z : ℕ → ℝ => z 0) (measurable_pi_apply _).aemeasurable
      (measurable_pi_apply _).aemeasurable (by rw [law, law])).comp shape_meas
  · have := abs_nonneg (1 + z 0)
    simp only [gross, raw, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one]
    rw [abs_of_nonneg (by positivity)]
    norm_num
  · simp [raw]

end NaiveDiversificationOutcome
