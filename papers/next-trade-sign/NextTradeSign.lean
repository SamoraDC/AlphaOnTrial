module

public import Common
public import Mathlib.MeasureTheory.Function.ConditionalExpectation.PullOut
public import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
public import Mathlib.Analysis.SpecialFunctions.ExpDeriv

/-!
# Muni Toke and Yoshida (2020): which order comes next, and what is it worth to know this?

Orders of several kinds (here buyers and sellers) arrive with intensities that share one unknown factor, the activity of the
market, and differ by observed covariates: the book, the last side, the recent flow.

1. The activity cancels: the chance that the next order is of a kind depends on the covariates alone (`first_order`), and the
   parameters can be learned from the kinds of the orders without knowing the activity (`truth_wins`).
2. A forecast beats a rule of thumb only where it contradicts the rule (`gain_over_rule`).
3. To know the side is not to know the price. If the price is fair, hits and misses cancel for a follower of the forecast, however often they are
   right; so if hits are more frequent than misses and the price goes with the expected orders, it goes further with the unexpected ones
   (`fair_price_charges_misses`). In general they gain exactly when their share of hits exceeds a bound set by the two moves and their cost
   (`taker_gains_iff`).
-/

@[expose] public section

open MeasureTheory Finset Real

namespace NextTradeSign

/-! ## The ratio model -/

section Ratio

variable {Kind Covariate : Type*} [Fintype Kind] [Fintype Covariate]

/-- The exponent of equation (1): what the covariates `x` say for orders of kind `i`. -/
def score (θ : Kind → Covariate → ℝ) (x : Covariate → ℝ) (i : Kind) : ℝ := ∑ j, θ i j * x j

/-- Equation (1): the intensity of orders of kind `i` when the market is as active as `activity`. -/
noncomputable def intensity (activity : ℝ) (θ : Kind → Covariate → ℝ) (x : Covariate → ℝ) (i : Kind) : ℝ :=
  activity * exp (score θ x i)

/-- Equation (3): the share of kind `i` in the sum of all intensities. -/
noncomputable def share (θ : Kind → Covariate → ℝ) (x : Covariate → ℝ) (i : Kind) : ℝ :=
  exp (score θ x i) / ∑ k, exp (score θ x k)

variable (θ truth : Kind → Covariate → ℝ) (x : Covariate → ℝ)

theorem total_pos (i : Kind) : 0 < ∑ k, exp (score θ x k) := sum_pos (fun _ _ => exp_pos _) ⟨i, mem_univ i⟩

theorem share_pos (i : Kind) : 0 < share θ x i := div_pos (exp_pos _) (total_pos θ x i)

theorem share_sum (i : Kind) : ∑ k, share θ x k = 1 := by
  simp only [share, ← sum_div]
  exact div_self (total_pos θ x i).ne'

/-- Equation (4): the activity cancels from the ratio at every instant. -/
theorem ratio_of_intensities {activity : ℝ} (active : activity ≠ 0) (i : Kind) :
    intensity activity θ x i / ∑ k, intensity activity θ x k = share θ x i := by
  simp only [intensity, share, ← mul_sum]
  exact mul_div_mul_left _ _ active

/-- Chance that no order of any kind has come `t` seconds after the last one, while the covariates stay as they are. -/
noncomputable def quiet (activity : ℝ → ℝ) (θ : Kind → Covariate → ℝ) (x : Covariate → ℝ) (t : ℝ) : ℝ :=
  exp (-((∑ k, exp (score θ x k)) * ∫ s in 0..t, activity s))

/-- The next order comes within `T` seconds and is of kind `i`: the sum over all moments of "quiet until then, and then this kind".
Whatever the activity does meanwhile, this is the ratio times the chance that any order comes at all. -/
theorem first_order {activity : ℝ → ℝ} (smooth : Continuous activity) (T : ℝ) (i : Kind) :
    ∫ t in 0..T, intensity (activity t) θ x i * quiet activity θ x t = share θ x i * (1 - quiet activity θ x T) := by
  have total := (total_pos θ x i).ne'
  have slope (t : ℝ) : HasDerivAt (fun t => -share θ x i * quiet activity θ x t) (intensity (activity t) θ x i * quiet activity θ x t) t := by
    have inner : HasDerivAt (fun t => ∫ s in 0..t, activity s) (activity t) t :=
      intervalIntegral.integral_hasDerivAt_right (smooth.intervalIntegrable _ _) (smooth.stronglyMeasurableAtFilter _ _) smooth.continuousAt
    have := ((inner.const_mul (∑ k, exp (score θ x k))).neg.exp).const_mul (-share θ x i)
    refine this.congr_deriv ?_
    simp only [quiet, intensity, share, Pi.neg_apply]
    field_simp
  have cont : Continuous fun t => intensity (activity t) θ x i * quiet activity θ x t := by
    have : Continuous fun t => ∫ s in 0..t, activity s := intervalIntegral.continuous_primitive (fun a b => smooth.intervalIntegrable a b) 0
    unfold intensity quiet
    fun_prop
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => slope t) (cont.intervalIntegrable _ _)]
  simp only [quiet, intervalIntegral.integral_same, mul_zero, neg_zero, exp_zero]
  ring

/-- What the wrong parameters lose at one moment is never negative, and zero only if they give the same ratios (or nothing happens). -/
theorem loss_at {activity : ℝ} (active : 0 ≤ activity) (i₀ : Kind) :
    0 ≤ ∑ i, intensity activity truth x i * (log (share truth x i) - log (share θ x i)) ∧
      (∑ i, intensity activity truth x i * (log (share truth x i) - log (share θ x i)) = 0 →
        activity = 0 ∨ ∀ i, share θ x i = share truth x i) := by
  set total := ∑ k, exp (score truth x k) with htotal
  have pos : 0 < total := total_pos truth x i₀
  have p := share_pos truth x
  have q := share_pos θ x
  have term (i : Kind) : intensity activity truth x i * (log (share truth x i) - log (share θ x i))
      = activity * total * (share truth x i * (log (share truth x i) - log (share θ x i))) := by
    have : exp (score truth x i) = total * share truth x i := by rw [share, ← htotal]; field_simp
    rw [intensity, this]; ring
  have below (i : Kind) : share truth x i - share θ x i ≤ share truth x i * (log (share truth x i) - log (share θ x i)) := by
    have h := log_le_sub_one_of_pos (div_pos (q i) (p i))
    rw [log_div (q i).ne' (p i).ne'] at h
    have := mul_le_mul_of_nonneg_left h (p i).le
    have e : share truth x i * (share θ x i / share truth x i - 1) = share θ x i - share truth x i := by
      have := (p i).ne'
      field_simp
    linarith
  have none : ∑ i, (share truth x i - share θ x i) = 0 := by rw [sum_sub_distrib, share_sum truth x i₀, share_sum θ x i₀, sub_self]
  have gibbs : 0 ≤ ∑ i, share truth x i * (log (share truth x i) - log (share θ x i)) := none ▸ sum_le_sum fun i _ => below i
  simp only [term, ← mul_sum]
  refine ⟨mul_nonneg (mul_nonneg active pos.le) gibbs, fun zero => ?_⟩
  rcases mul_eq_zero.1 zero with h | h
  · exact .inl ((mul_eq_zero.1 h).resolve_right pos.ne')
  · refine .inr fun i => ?_
    by_contra different
    have strict : share truth x i - share θ x i < share truth x i * (log (share truth x i) - log (share θ x i)) := by
      have h := log_lt_sub_one_of_pos (div_pos (q i) (p i)) fun one => different ((div_eq_one_iff_eq (p i).ne').1 one)
      rw [log_div (q i).ne' (p i).ne'] at h
      have := mul_lt_mul_of_pos_left h (p i)
      have e : share truth x i * (share θ x i / share truth x i - 1) = share θ x i - share truth x i := by
        have := (p i).ne'
        field_simp
      linarith
    have := sum_lt_sum (fun i _ => below i) ⟨i, mem_univ i, strict⟩
    rw [none, h] at this
    exact this.false

/-- Equal ratios mean equal differences of the scores. -/
theorem score_of_share {i k : Kind} (same : ∀ i, share θ x i = share truth x i) :
    score θ x i - score θ x k = score truth x i - score truth x k := by
  have l (η : Kind → Covariate → ℝ) (i : Kind) : log (share η x i) = score η x i - log (∑ k, exp (score η x k)) := by
    rw [share, log_div (exp_pos _).ne' (total_pos η x i).ne', log_exp]
  have a := congrArg log (same i)
  have b := congrArg log (same k)
  rw [l, l] at a b
  linarith

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω}

/-- The average per second of the partial likelihood, equation (6): orders of kind `i` come with their true intensity, and each
one adds the logarithm of the ratio that the parameters `θ` gave to its kind. This is what learning maximises. -/
noncomputable def likelihood (μ : Measure Ω) (X : Ω → Covariate → ℝ) (activity : Ω → ℝ) (truth θ : Kind → Covariate → ℝ) : ℝ :=
  ∫ ω, ∑ i, intensity (activity ω) truth (X ω) i * log (share θ (X ω) i) ∂μ

/-- **The unknown activity does not disturb the learning.** For any number of kinds and covariates, any law `μ` of the covariates and any activity,
random and related to the covariates as it may be, no parameters have a higher likelihood on average than the true ones if the orders follow the
model, and those with the same average differ from them only by something that no ratio can show. This is (52) to (55) of the paper, the core of its
Theorem 3.1.

`enough` is its condition [A3]: at active moments the covariates do not all lie in one plane through the origin. -/
theorem truth_wins (X : Ω → Covariate → ℝ) {activity : Ω → ℝ} (active : ∀ ω, 0 ≤ activity ω)
    (finite : ∀ η : Kind → Covariate → ℝ, Integrable (fun ω => ∑ i, intensity (activity ω) truth (X ω) i * log (share η (X ω) i)) μ)
    (enough : ∀ u : Covariate → ℝ, (∀ᵐ ω ∂μ, activity ω = 0 ∨ ∑ j, u j * X ω j = 0) → u = 0) :
    likelihood μ X activity truth θ ≤ likelihood μ X activity truth truth ∧
      (likelihood μ X activity truth θ = likelihood μ X activity truth truth ↔ ∀ i k j, θ i j - θ k j = truth i j - truth k j) := by
  rcases isEmpty_or_nonempty Kind with none | ⟨⟨i₀⟩⟩
  · simp [likelihood]
  let loss ω := ∑ i, intensity (activity ω) truth (X ω) i * (log (share truth (X ω) i) - log (share θ (X ω) i))
  have split : loss = fun ω => (∑ i, intensity (activity ω) truth (X ω) i * log (share truth (X ω) i))
      - ∑ i, intensity (activity ω) truth (X ω) i * log (share θ (X ω) i) := by
    funext ω; simp only [loss, mul_sub, sum_sub_distrib]
  have int : Integrable loss μ := split ▸ (finite truth).sub (finite θ)
  have value : ∫ ω, loss ω ∂μ = likelihood μ X activity truth truth - likelihood μ X activity truth θ := by
    rw [split]; exact integral_sub (finite truth) (finite θ)
  have nonneg : 0 ≤ loss := fun ω => (loss_at θ truth (X ω) (active ω) i₀).1
  refine ⟨by linarith [integral_nonneg nonneg (μ := μ)], fun same i k => ?_, fun same => ?_⟩
  · have zero : ∫ ω, loss ω ∂μ = 0 := by rw [value, same, sub_self]
    have often := (integral_eq_zero_iff_of_nonneg nonneg int).1 zero
    have := enough (fun j => (θ i j - θ k j) - (truth i j - truth k j)) <| often.mono fun ω h => by
      refine ((loss_at θ truth (X ω) (active ω) i₀).2 h).imp id fun h => ?_
      have := score_of_share θ truth (X ω) h (i := i) (k := k)
      simp only [score, sub_mul, sum_sub_distrib] at this ⊢
      linarith
    exact fun j => sub_eq_zero.1 (congrFun this j)
  · have shares (ω : Ω) (i : Kind) : share θ (X ω) i = share truth (X ω) i := by
      have moved (k : Kind) : exp (score θ (X ω) k) = exp (score θ (X ω) i₀ - score truth (X ω) i₀) * exp (score truth (X ω) k) := by
        rw [← exp_add]
        congr 1
        have : score θ (X ω) k - score θ (X ω) i₀ = score truth (X ω) k - score truth (X ω) i₀ := by
          simp only [score, ← sum_sub_distrib, ← sub_mul, same]
        linarith
      simp only [share, moved, ← mul_sum]
      exact mul_div_mul_left _ _ (exp_pos _).ne'
    simp only [likelihood, shares]

/-- The conditions of `truth_wins` can hold together: two sides, a constant and the imbalance as covariates, and a market that is five
times as active when the queue of the buyers is the longer one. -/
example (truth θ : Bool → Bool → ℝ) :
    likelihood .count (fun (longer j : Bool) => if j && !longer then -1 else 1) (fun longer => if longer then 5 else 1) truth θ
      ≤ likelihood .count (fun (longer j : Bool) => if j && !longer then -1 else 1) (fun longer => if longer then 5 else 1) truth truth := by
  refine (truth_wins θ truth _ (fun ω => by split_ifs <;> norm_num) (fun _ => .of_finite) fun u h => ?_).1
  rw [Measure.ae_count_iff] at h
  have a := h true
  have b := h false
  norm_num at a b
  funext j
  cases j <;> simp <;> linarith

/-- With two sides a model gains over any rule of thumb only at the moments when it names the other side. There it gains twice the amount by which the
probability of the side that it names exceeds one half. So a model that never contradicts the rule, or does so without being sure, adds nothing. -/
theorem gain_over_rule [IsFiniteMeasure μ] {p : Ω → Bool → ℝ} (two : ∀ ω, p ω true + p ω false = 1) {model rule : Ω → Bool}
    (model_meas : Measurable model) (rule_meas : Measurable rule) (int : ∀ side, Integrable (fun ω => p ω side) μ) :
    ∫ ω, p ω (model ω) ∂μ - ∫ ω, p ω (rule ω) ∂μ = ∫ ω in {ω | model ω ≠ rule ω}, (2 * p ω (model ω) - 1) ∂μ := by
  have chosen {g : Ω → Bool} (hg : Measurable g) : Integrable (fun ω => p ω (g ω)) μ := by
    have : (fun ω => p ω (g ω)) = fun ω => (g ⁻¹' {true}).indicator (fun ω => p ω true) ω + (g ⁻¹' {false}).indicator (fun ω => p ω false) ω := by
      funext ω; cases h : g ω <;> simp [Set.indicator, h]
    rw [this]
    exact ((int true).indicator (hg (measurableSet_singleton _))).add ((int false).indicator (hg (measurableSet_singleton _)))
  rw [← integral_sub (chosen model_meas) (chosen rule_meas), ← integral_indicator (show MeasurableSet {ω | model ω ≠ rule ω} from (measurableSet_eq_fun model_meas rule_meas).compl)]
  congr 1
  funext ω
  have := two ω
  cases h : model ω <;> cases k : rule ω <;> simp [Set.indicator, h, k] <;> linarith

end Ratio

/-! ## What a hit is worth -/

section Worth

variable {Ω : Type*} {known full : MeasurableSpace Ω} {μ : @Measure Ω full}

/-- The next order comes on the side that the forecast named. A side is `1` for a buyer and `-1` for a seller. -/
def hit (side forecast : Ω → ℝ) : Set Ω := {ω | side ω = forecast ω}

/-- Average move of the price in the direction of the order, over the moments in `B`: what a waiting order hit by it loses, before the
half-spread that it earns. -/
noncomputable def follows (μ : @Measure Ω full) (side move : Ω → ℝ) (B : Set Ω) : ℝ := (∫ ω in B, side ω * move ω ∂μ) / μ.real B

/-- Share of hits among the moments in `A`. -/
noncomputable def hitRate (μ : @Measure Ω full) (side forecast : Ω → ℝ) (A : Set Ω) : ℝ := μ.real (A ∩ hit side forecast) / μ.real A

theorem follows_mul [IsFiniteMeasure μ] (side move : Ω → ℝ) (B : Set Ω) :
    μ.real B * follows μ side move B = ∫ ω in B, side ω * move ω ∂μ := by
  by_cases h : μ.real B = 0
  · rw [h, zero_mul, Measure.restrict_eq_zero.2 ((measureReal_eq_zero_iff).1 h), integral_zero_measure]
  · unfold follows; field_simp

variable [IsProbabilityMeasure μ] {side forecast move : Ω → ℝ} {A : Set Ω}

/-- What a follower of the forecast earns before costs: the moves after the hits less the moves after the misses. -/
theorem follower (side_meas : Measurable[full] side) (forecast_meas : Measurable[full] forecast) (two : ∀ ω, side ω = 1 ∨ side ω = -1)
    (names : ∀ ω, forecast ω = 1 ∨ forecast ω = -1) (int : Integrable move μ) (moments : MeasurableSet[full] A) :
    ∫ ω in A, forecast ω * move ω ∂μ = μ.real (A ∩ hit side forecast) * follows μ side move (A ∩ hit side forecast)
      - μ.real (A \ hit side forecast) * follows μ side move (A \ hit side forecast) := by
  have hits : MeasurableSet (hit side forecast) := measurableSet_eq_fun side_meas forecast_meas
  have int' : Integrable (fun ω => forecast ω * move ω) μ :=
    int.bdd_mul (c := 1) forecast_meas.aestronglyMeasurable (.of_forall fun ω => by rcases names ω with h | h <;> simp [h])
  rw [follows_mul, follows_mul, ← integral_inter_add_sdiff hits int'.integrableOn, sub_eq_add_neg, ← integral_neg]
  congr 1
  · exact setIntegral_congr_fun (moments.inter hits) fun ω h => by simp only [show side ω = forecast ω from h.2]
  · refine setIntegral_congr_fun (moments.diff hits) fun ω h => ?_
    have other : side ω ≠ forecast ω := h.2
    rcases two ω with a | a <;> rcases names ω with b | b <;> simp_all

/-- **A fair price takes back in the misses what it gives in the hits.** `known` is what the forecast is made of, `A` any moments chosen with it, for
example those with a sure forecast, and the price is fair: nothing in `known` foretells its `move`, at whatever horizon. Then the average move after
expected orders times their number equals the average move after unexpected orders times theirs. If the forecast is right more often than wrong and
the price moves in the direction of the orders that it expected, the rarer unexpected orders move the price more. So where expected orders hurt the
waiting orders at least as much as unexpected ones, the price was not fair. For a mid-price this has two causes that the theorem cannot tell apart:
quotes that are slower than the signal, or a coarse price step that keeps the mid-price away from the fair one. -/
theorem fair_price_charges_misses (less : known ≤ full) (side_meas : Measurable[full] side) (forecast_meas : Measurable[known] forecast)
    (two : ∀ ω, side ω = 1 ∨ side ω = -1) (names : ∀ ω, forecast ω = 1 ∨ forecast ω = -1) (int : Integrable move μ)
    (moments : MeasurableSet[known] A) (fair : μ[move | known] =ᵐ[μ] 0) :
    μ.real (A ∩ hit side forecast) * follows μ side move (A ∩ hit side forecast)
        = μ.real (A \ hit side forecast) * follows μ side move (A \ hit side forecast) ∧
      (μ.real (A \ hit side forecast) < μ.real (A ∩ hit side forecast) → 0 < follows μ side move (A ∩ hit side forecast) →
        follows μ side move (A ∩ hit side forecast) < follows μ side move (A \ hit side forecast)) := by
  have int' : Integrable (fun ω => forecast ω * move ω) μ :=
    int.bdd_mul (c := 1) (forecast_meas.mono less le_rfl).aestronglyMeasurable (.of_forall fun ω => by rcases names ω with h | h <;> simp [h])
  have nothing : ∫ ω in A, forecast ω * move ω ∂μ = 0 := by
    rw [← setIntegral_condExp less int' moments]
    refine (setIntegral_congr_ae (less _ moments) ?_).trans (integral_zero _ _)
    filter_upwards [condExp_mul_of_stronglyMeasurable_left (m := known) forecast_meas.stronglyMeasurable int' int, fair] with ω h zero _
    have : (μ[fun ω => forecast ω * move ω | known]) ω = forecast ω * (μ[move | known]) ω := h
    rw [this, zero]; simp
  have equal := (follower side_meas (forecast_meas.mono less le_rfl) two names int (less _ moments)).symm.trans nothing
  refine ⟨by linarith, fun often right => ?_⟩
  by_contra! small
  have some : 0 ≤ μ.real (A \ hit side forecast) := measureReal_nonneg
  nlinarith [mul_le_mul_of_nonneg_left small some, mul_lt_mul_of_pos_right often right]

/-- The conditions can hold together, with a forecast that is right three times out of four: "a buyer". The price rises by 1 after each of the three
buyers and falls by 3 after the seller, so that the follower earns nothing. -/
example : ∃ (μ : Measure (Fin 4)) (_ : IsProbabilityMeasure μ) (side move : Fin 4 → ℝ), (∀ ω, side ω = 1 ∨ side ω = -1) ∧
    μ[move | ⊥] =ᵐ[μ] 0 ∧ hitRate μ side (fun _ => 1) .univ = 3 / 4 ∧
    follows μ side move (.univ ∩ hit side fun _ => 1) = 1 ∧ follows μ side move (.univ \ hit side fun _ => 1) = 3 := by
  let μ : Measure (Fin 4) := (4 : ENNReal)⁻¹ • .count
  have : IsProbabilityMeasure μ := ⟨by simp [μ, ENNReal.inv_mul_cancel]⟩
  have hits : (.univ ∩ hit ![1, 1, 1, -1] fun _ => 1 : Set (Fin 4)) = ({0, 1, 2} : Finset (Fin 4)) := by
    ext i; fin_cases i <;> norm_num [hit]
  have misses : (.univ \ hit ![1, 1, 1, -1] fun _ => 1 : Set (Fin 4)) = ({3} : Finset (Fin 4)) := by
    ext i; fin_cases i <;> norm_num [hit]
  have size (B : Finset (Fin 4)) : μ.real B = B.card / 4 := by
    simp [μ, measureReal_def]; ring
  have sum (B : Finset (Fin 4)) (f : Fin 4 → ℝ) : ∫ ω in B, f ω ∂μ = (∑ ω ∈ B, f ω) / 4 := by
    rw [setIntegral_finset _ Integrable.of_finite.integrableOn]
    simp [μ, measureReal_def, ← mul_sum]; ring
  refine ⟨μ, this, ![1, 1, 1, -1], ![1, 1, 1, -3], fun i => by fin_cases i <;> simp, ?_, ?_, ?_, ?_⟩
  · rw [condExp_bot]
    refine .of_forall fun _ => ?_
    have := sum univ ![1, 1, 1, -3]
    simp only [coe_univ, Measure.restrict_univ, Fin.sum_univ_four] at this
    norm_num [this]
  · rw [hitRate, hits, size, ← coe_univ, size]; norm_num
  · rw [follows, hits, size, sum]; norm_num
  · rw [follows, misses, size, sum]; norm_num

/-- **When the follower gains.** At the moments `A` they trade in the direction of the forecast and pay `cost` for the round trip: spread, depth of the book
and two fees. They gain exactly when their share of hits, times the two moves together, exceeds the move after a miss plus the cost. No fair price
is assumed, and the moves are what happened after their delay. -/
theorem taker_gains_iff (side_meas : Measurable[full] side) (forecast_meas : Measurable[full] forecast) (two : ∀ ω, side ω = 1 ∨ side ω = -1)
    (names : ∀ ω, forecast ω = 1 ∨ forecast ω = -1) (int : Integrable move μ) (moments : MeasurableSet[full] A) (some : 0 < μ.real A) (cost : ℝ) :
    0 < ∫ ω in A, (forecast ω * move ω - cost) ∂μ ↔
      follows μ side move (A \ hit side forecast) + cost
        < hitRate μ side forecast A * (follows μ side move (A ∩ hit side forecast) + follows μ side move (A \ hit side forecast)) := by
  have int' : Integrable (fun ω => forecast ω * move ω) μ :=
    int.bdd_mul (c := 1) forecast_meas.aestronglyMeasurable (.of_forall fun ω => by rcases names ω with h | h <;> simp [h])
  have all : μ.real (A ∩ hit side forecast) + μ.real (A \ hit side forecast) = μ.real A :=
    measureReal_inter_add_sdiff (measurableSet_eq_fun side_meas forecast_meas)
  have hits : μ.real (A ∩ hit side forecast) = hitRate μ side forecast A * μ.real A := by unfold hitRate; field_simp
  have misses : μ.real (A \ hit side forecast) = μ.real A - hitRate μ side forecast A * μ.real A := by linarith
  rw [integral_sub int'.integrableOn (integrable_const _).integrableOn, follower side_meas forecast_meas two names int moments,
    setIntegral_const, smul_eq_mul, misses, hits, ← sub_pos (b := _ + cost)]
  set a := follows μ side move (A ∩ hit side forecast)
  set b := follows μ side move (A \ hit side forecast)
  set p := hitRate μ side forecast A
  rw [show p * μ.real A * a - (μ.real A - p * μ.real A) * b - μ.real A * cost = μ.real A * (p * (a + b) - (b + cost)) by ring]
  exact mul_pos_iff_of_pos_left some

/-- If the price goes less far after a hit than the round trip costs, no forecast is good enough, not even one that is always right. Assumed: the sum
of the two moves is not negative, that is, a hit is worth no less than a miss. -/
theorem no_forecast_is_enough (side_meas : Measurable[full] side) (forecast_meas : Measurable[full] forecast) (two : ∀ ω, side ω = 1 ∨ side ω = -1)
    (names : ∀ ω, forecast ω = 1 ∨ forecast ω = -1) (int : Integrable move μ) (moments : MeasurableSet[full] A) (some : 0 < μ.real A) {cost : ℝ}
    (small : follows μ side move (A ∩ hit side forecast) ≤ cost)
    (better : 0 ≤ follows μ side move (A ∩ hit side forecast) + follows μ side move (A \ hit side forecast)) :
    ∫ ω in A, (forecast ω * move ω - cost) ∂μ ≤ 0 := by
  by_contra! gain
  have needed := (taker_gains_iff side_meas forecast_meas two names int moments some cost).1 gain
  have one : hitRate μ side forecast A ≤ 1 := div_le_one_of_le₀ (measureReal_mono Set.inter_subset_left) measureReal_nonneg
  nlinarith [mul_le_mul_of_nonneg_right one better]

end Worth

end NextTradeSign
