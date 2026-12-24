module

public import Mathlib.Probability.ConditionalExpectation
public import Mathlib.Probability.Process.Filtration

/-!
# Corsi (2009), section 2.3: why three averages, and how long their memory lasts

Traders with a daily, a weekly and a monthly horizon each cause a part of the volatility, and each
group reacts to what it expects of the group with the next longer horizon. Then the best forecast of
tomorrow's volatility is a regression on its averages over one day, one week and one month: equations
(6) to (8). Such a forecast forgets much more slowly than one that knows yesterday alone, yet in the
end it does forget: the model only looks like long memory.
-/

@[expose] public section

open MeasureTheory Finset Filter Topology

namespace Har

variable {Ω : Type*} [m0 : MeasurableSpace Ω]

/-- Average of the last `n` days, equation (4). -/
noncomputable def average (n : ℕ) (x : ℤ → Ω → ℝ) (t : ℤ) (ω : Ω) : ℝ := (∑ i ∈ range n, x (t - i) ω) / n

/-- The market of section 2.3. `D`, `W` and `M` stand for the daily, weekly and monthly traders. -/
structure Market (Ω : Type*) [m0 : MeasurableSpace Ω] where
  /-- the constants `c` of the three equations -/
  (cD cW cM : ℝ)
  /-- reaction to the realised volatility seen at the own horizon, `φ` in the paper -/
  (φD φW φM : ℝ)
  /-- reaction to what is expected of the next longer horizon, `γ` in the paper -/
  (γD γW : ℝ)
  /-- what is known at the end of a day -/
  known : Filtration ℤ m0
  /-- realised volatility of a day -/
  rv : ℤ → Ω → ℝ
  /-- news that changes the volatility caused by each group -/
  (newsD newsW newsM : ℤ → Ω → ℝ)
  /-- measurement error of the realised volatility of day `t + 1`, `ω` in equation (7) -/
  error : ℤ → Ω → ℝ

namespace Market

variable (P : Measure Ω) (M : Market Ω)

/-- Volatility caused by the monthly traders over the month after day `t`. -/
noncomputable def nextMonth (t : ℤ) (ω : Ω) : ℝ := M.cM + M.φM * average 22 M.rv t ω + M.newsM t ω

/-- Volatility caused by the weekly traders, who also look at the month ahead. -/
noncomputable def nextWeek (t : ℤ) (ω : Ω) : ℝ :=
  M.cW + M.φW * average 5 M.rv t ω + M.γW * (P[M.nextMonth t | M.known t]) ω + M.newsW t ω

/-- Volatility caused by the daily traders, who also look at the week ahead: the volatility of the next day. -/
noncomputable def nextDay (t : ℤ) (ω : Ω) : ℝ :=
  M.cD + M.φD * M.rv t ω + M.γD * (P[M.nextWeek P t | M.known t]) ω + M.newsD t ω

/-- The constant and the three weights of equation (6). -/
def constant : ℝ := M.cD + M.γD * M.cW + M.γD * M.γW * M.cM
def βD : ℝ := M.φD
def βW : ℝ := M.γD * M.φW
def βM : ℝ := M.γD * M.γW * M.φM

/-- The sum of the weights. -/
def total : ℝ := M.βD + M.βW + M.βM

/-- The volatility to which the forecast returns. -/
noncomputable def mean : ℝ := M.constant / (1 - M.total)

/-- What the regression of equation (8) says on day `t` about the next day. -/
noncomputable def regression (t : ℤ) (ω : Ω) : ℝ :=
  M.constant + M.βD * M.rv t ω + M.βW * average 5 M.rv t ω + M.βM * average 22 M.rv t ω

/-- What is expected on day `t` of the volatility of day `s`. -/
noncomputable def forecast (t s : ℤ) : Ω → ℝ := P[M.rv s | M.known t]

/-- The weight of each of the last 22 days: a function with three steps. -/
noncomputable def weight (i : ℕ) : ℝ := (if i = 0 then M.βD else 0) + (if i < 5 then M.βW / 5 else 0) + M.βM / 22

end Market

/-- The assumptions of the paper. News and errors cannot be foreseen; news that is independent of the
past and has mean zero, as in the paper, has this property (`unforeseen_of_independent`). The paper also
cuts off bad news so that volatility stays positive; nothing below needs that. -/
structure Cascade (P : Measure Ω) (M : Market Ω) : Prop where
  seen : ∀ t, StronglyMeasurable[M.known t] (M.rv t)
  rv_int : ∀ t, Integrable (M.rv t) P
  newsD_int : ∀ t, Integrable (M.newsD t) P
  newsW_int : ∀ t, Integrable (M.newsW t) P
  newsM_int : ∀ t, Integrable (M.newsM t) P
  error_int : ∀ t, Integrable (M.error t) P
  newsD_unforeseen : ∀ t, P[M.newsD t | M.known t] =ᵐ[P] 0
  newsW_unforeseen : ∀ t, P[M.newsW t | M.known t] =ᵐ[P] 0
  newsM_unforeseen : ∀ t, P[M.newsM t | M.known t] =ᵐ[P] 0
  error_unforeseen : ∀ t, P[M.error t | M.known t] =ᵐ[P] 0
  /-- equation (7): realised volatility is the true one up to an error -/
  measured : ∀ t, M.rv (t + 1) =ᵐ[P] fun ω => M.nextDay P t ω - M.error t ω

/-- Independent news with mean zero cannot be foreseen. -/
theorem unforeseen_of_independent {P : Measure Ω} [IsProbabilityMeasure P] {news : Ω → ℝ} (measurable : Measurable news)
    (zero : ∫ ω, news ω ∂P = 0) {past : MeasurableSpace Ω} (le : past ≤ m0)
    (independent : ProbabilityTheory.Indep (MeasurableSpace.comap news Real.measurableSpace) past P) :
    P[news | past] =ᵐ[P] 0 := by
  filter_upwards [condExp_indep_eq measurable.comap_le le (comap_measurable news).stronglyMeasurable independent] with ω e
  simpa [zero] using e

/-! ### From the cascade to the regression -/

section Regression

variable {P : Measure Ω} [IsProbabilityMeasure P] {M : Market Ω}

/-- What is known stays, what cannot be foreseen drops out. -/
theorem expect_known_plus_news {past : MeasurableSpace Ω} (le : past ≤ m0) {f news : Ω → ℝ}
    (known : StronglyMeasurable[past] f) (f_int : Integrable f P) (news_int : Integrable news P)
    (unforeseen : P[news | past] =ᵐ[P] 0) : P[fun ω => f ω + news ω | past] =ᵐ[P] f := by
  change P[f + news | past] =ᵐ[P] f
  filter_upwards [condExp_add f_int news_int past, unforeseen] with ω h₁ h₂
  simp [h₁, h₂, condExp_of_stronglyMeasurable le known f_int]

omit [IsProbabilityMeasure P] in
theorem average_known (h : Cascade P M) (n : ℕ) (t : ℤ) : StronglyMeasurable[M.known t] (average n M.rv t) := by
  unfold average
  simp only [div_eq_mul_inv]
  refine StronglyMeasurable.mul_const (Finset.stronglyMeasurable_fun_sum _ fun i _ => ?_) _
  exact (h.seen (t - i)).mono (M.known.mono (by omega))

omit [IsProbabilityMeasure P] in
theorem average_int (h : Cascade P M) (n : ℕ) (t : ℤ) : Integrable (average n M.rv t) P := by
  unfold average
  exact (integrable_finsetSum _ fun (i : ℕ) _ => h.rv_int (t - i)).div_const _

theorem expect_month (h : Cascade P M) (t : ℤ) :
    P[M.nextMonth t | M.known t] =ᵐ[P] fun ω => M.cM + M.φM * average 22 M.rv t ω :=
  expect_known_plus_news (M.known.le t) (stronglyMeasurable_const.add ((average_known h 22 t).const_mul _))
    ((integrable_const _).add ((average_int h 22 t).const_mul _)) (h.newsM_int t) (h.newsM_unforeseen t)

theorem expect_week (h : Cascade P M) (t : ℤ) :
    P[M.nextWeek P t | M.known t] =ᵐ[P] fun ω =>
      M.cW + M.φW * average 5 M.rv t ω + M.γW * (M.cM + M.φM * average 22 M.rv t ω) := by
  have week := expect_known_plus_news
    (f := fun ω => M.cW + M.φW * average 5 M.rv t ω + M.γW * (P[M.nextMonth t | M.known t]) ω) (M.known.le t)
    ((stronglyMeasurable_const.add ((average_known h 5 t).const_mul _)).add (stronglyMeasurable_condExp.const_mul _))
    (((integrable_const _).add ((average_int h 5 t).const_mul _)).add (integrable_condExp.const_mul _))
    (h.newsW_int t) (h.newsW_unforeseen t)
  filter_upwards [week, expect_month h t] with ω h₁ h₂
  rw [← h₂]
  exact h₁

/-- **Equations (6) and (8).** Realised volatility is the regression on its three averages plus noise. -/
theorem equation_eight (h : Cascade P M) (t : ℤ) :
    M.rv (t + 1) =ᵐ[P] fun ω => M.regression t ω + (M.newsD t ω - M.error t ω) := by
  filter_upwards [h.measured t, expect_week h t] with ω h₁ h₂
  rw [h₁, Market.nextDay, h₂]
  simp only [Market.regression, Market.constant, Market.βD, Market.βW, Market.βM]
  ring

/-- **The cascade is a regression.** Among everything known on day `t`, the best forecast of tomorrow's
volatility needs only its averages over the last day, week and month. -/
theorem cascade_is_a_regression (h : Cascade P M) (t : ℤ) : M.forecast P t (t + 1) =ᵐ[P] M.regression t := by
  have noise : P[fun ω => M.newsD t ω - M.error t ω | M.known t] =ᵐ[P] 0 := by
    change P[M.newsD t - M.error t | M.known t] =ᵐ[P] 0
    filter_upwards [condExp_sub (h.newsD_int t) (h.error_int t) (M.known t), h.newsD_unforeseen t, h.error_unforeseen t]
      with ω h₁ h₂ h₃
    simp [h₁, h₂, h₃]
  refine (condExp_congr_ae (equation_eight h t)).trans ?_
  exact expect_known_plus_news (M.known.le t)
    (((stronglyMeasurable_const.add ((h.seen t).const_mul _)).add ((average_known h 5 t).const_mul _)).add
      ((average_known h 22 t).const_mul _))
    ((((integrable_const _).add ((h.rv_int t).const_mul _)).add ((average_int h 5 t).const_mul _)).add
      ((average_int h 22 t).const_mul _))
    ((h.newsD_int t).sub (h.error_int t)) noise

end Regression

/-! ### How long the memory lasts -/

section Memory

/-- A path in which every step is a weighted sum of the last 22 values, with weights that add up to `s`. -/
structure Path (w : ℕ → ℝ) (s : ℝ) (g : ℤ → ℝ) : Prop where
  nonneg : ∀ i, 0 ≤ w i
  sum : ∑ i ∈ range 22, w i = s
  le_one : s ≤ 1
  step : ∀ h : ℕ, g (h + 1) = ∑ i ∈ range 22, w i * g (h - i)

variable {w : ℕ → ℝ} {s : ℝ} {g : ℤ → ℝ}

theorem Path.sum_nonneg (p : Path w s g) : 0 ≤ s := p.sum ▸ Finset.sum_nonneg fun i _ => p.nonneg i

/-- If the last 22 values are at least `δ`, the value after `h` steps is at least `s ^ h * δ`. -/
theorem Path.floor (p : Path w s g) {δ : ℝ} (pos : 0 ≤ δ) (start : ∀ i < 22, δ ≤ g (-(i : ℕ))) (h : ℕ) :
    s ^ h * δ ≤ g h := by
  induction h using Nat.strong_induction_on with
  | _ h ih =>
    rcases h with _ | h
    · simpa using start 0 (by norm_num)
    · have each : ∀ i ∈ range 22, w i * (s ^ h * δ) ≤ w i * g (h - i) := fun i hi => by
        refine mul_le_mul_of_nonneg_left ?_ (p.nonneg i)
        rcases le_or_gt i h with le | gt
        · have := ih (h - i) (by omega)
          rw [Nat.cast_sub le] at this
          exact (mul_le_mul_of_nonneg_right
            (pow_le_pow_of_le_one p.sum_nonneg p.le_one (Nat.sub_le h i)) pos).trans this
        · have := start (i - h) (by have := mem_range.mp hi; omega)
          rw [Nat.cast_sub gt.le, neg_sub] at this
          exact (mul_le_of_le_one_left pos (pow_le_one₀ p.sum_nonneg p.le_one)).trans this
      have total := Finset.sum_le_sum each
      rw [← Finset.sum_mul, p.sum] at total
      rw [Nat.cast_succ, p.step, pow_succ']
      linarith

/-- If the last 22 values are at most `δ`, the value after `h` steps is at most `s ^ ⌈h / 22⌉ * δ`. -/
theorem Path.ceiling (p : Path w s g) {δ : ℝ} (pos : 0 ≤ δ) (start : ∀ i < 22, g (-(i : ℕ)) ≤ δ) (h : ℕ) :
    g h ≤ s ^ ((h + 21) / 22) * δ := by
  induction h using Nat.strong_induction_on with
  | _ h ih =>
    rcases h with _ | h
    · simpa using start 0 (by norm_num)
    · have each : ∀ i ∈ range 22, w i * g (h - i) ≤ w i * (s ^ (h / 22) * δ) := fun i hi => by
        have small := mem_range.mp hi
        refine mul_le_mul_of_nonneg_left ?_ (p.nonneg i)
        rcases le_or_gt i h with le | gt
        · have := ih (h - i) (by omega)
          rw [Nat.cast_sub le] at this
          exact this.trans (mul_le_mul_of_nonneg_right
            (pow_le_pow_of_le_one p.sum_nonneg p.le_one (by omega)) pos)
        · have := start (i - h) (by omega)
          rw [Nat.cast_sub gt.le, neg_sub] at this
          rwa [Nat.div_eq_of_lt (by omega), pow_zero, one_mul]
      have total := Finset.sum_le_sum each
      rw [← Finset.sum_mul, p.sum] at total
      rw [Nat.cast_succ, p.step, show (h + 1 + 21) / 22 = h / 22 + 1 by omega, pow_succ']
      linarith

variable {P : Measure Ω} [IsProbabilityMeasure P] {M : Market Ω}

/-- **An autoregression with three steps.** The regression weights each of the last 22 days by `Market.weight`. -/
theorem regression_eq_sum (M : Market Ω) (t : ℤ) (ω : Ω) :
    M.regression t ω = M.constant + ∑ i ∈ range 22, M.weight i * M.rv (t - i) ω := by
  simp [Market.regression, average, Market.weight, Finset.sum_range_succ]
  ring

theorem weight_sum (M : Market Ω) : ∑ i ∈ range 22, M.weight i = M.total := by
  simp [Market.weight, Market.total, Finset.sum_range_succ]
  ring

/-- The forecast for `h + 1` days is the regression on the forecasts for the days before. -/
theorem forecast_step (h : Cascade P M) (t : ℤ) (k : ℕ) :
    M.forecast P t (t + (k + 1)) =ᵐ[P] fun ω =>
      M.constant + ∑ i ∈ range 22, M.weight i * M.forecast P t (t + (k - i)) ω := by
  have tower := condExp_condExp_of_le (μ := P) (f := M.rv (t + k + 1))
    (M.known.mono (show t ≤ t + k by omega)) (M.known.le (t + k))
  have inner : P[P[M.rv (t + k + 1) | M.known (t + k)] | M.known t]
      =ᵐ[P] P[(fun _ => M.constant) + ∑ i ∈ range 22, M.weight i • M.rv (t + k - i) | M.known t] := by
    refine condExp_congr_ae ((cascade_is_a_regression h (t + k)).trans (ae_of_all _ fun ω => ?_))
    simp [regression_eq_sum]
  have sum_int : ∀ i ∈ range 22, Integrable (M.weight i • M.rv (t + k - i)) P := fun i _ => (h.rv_int _).smul _
  have each : ∀ᵐ ω ∂P, ∀ i : ℕ,
      (P[M.weight i • M.rv (t + k - i) | M.known t]) ω = M.weight i * (P[M.rv (t + k - i) | M.known t]) ω := by
    rw [ae_all_iff]
    intro i
    filter_upwards [condExp_smul (μ := P) (M.weight i) (M.rv (t + k - i)) (M.known t)] with ω e
    simpa using e
  filter_upwards [tower, inner, condExp_add (integrable_const M.constant) (integrable_finsetSum' _ sum_int) (M.known t),
    condExp_finsetSum sum_int (M.known t), each] with ω h₁ h₂ h₃ h₄ h₅
  rw [Market.forecast, show t + ((k : ℤ) + 1) = t + k + 1 by ring, ← h₁, h₂, h₃, Pi.add_apply, h₄,
    condExp_const (M.known.le t)]
  simp only [Finset.sum_apply, h₅, Market.forecast]
  refine congrArg _ (Finset.sum_congr rfl fun i _ => ?_)
  rw [show t + ((k : ℤ) - i) = t + k - i by ring]

/-- Distance of the forecast from the mean, day after day. -/
theorem forecast_path (h : Cascade P M) (nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM) (stable : M.total < 1) (t : ℤ) :
    ∀ᵐ ω ∂P, Path M.weight M.total fun k => M.forecast P t (t + k) ω - M.mean := by
  have all : ∀ᵐ ω ∂P, ∀ k : ℕ, M.forecast P t (t + (k + 1)) ω
      = M.constant + ∑ i ∈ range 22, M.weight i * M.forecast P t (t + (k - i)) ω := by
    rw [ae_all_iff]
    exact fun k => forecast_step h t k
  filter_upwards [all] with ω step
  refine ⟨fun i => ?_, weight_sum M, stable.le, fun k => ?_⟩
  · obtain ⟨d, w, m⟩ := nonneg
    unfold Market.weight
    positivity
  · have fixed : M.constant = M.mean * (1 - M.total) := by
      rw [Market.mean, div_mul_cancel₀ _ (by linarith)]
    simp only [step k, mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul, weight_sum, fixed]
    ring

/-- What has already happened is known. -/
theorem forecast_past (h : Cascade P M) (t : ℤ) (i : ℕ) : M.forecast P t (t + -(i : ℤ)) = M.rv (t - i) := by
  rw [Market.forecast, ← sub_eq_add_neg]
  exact condExp_of_stronglyMeasurable (M.known.le t) ((h.seen _).mono (M.known.mono (by omega))) (h.rv_int _)

/-- **Long but finite memory.** Let `s < 1` be the sum of the three weights. If volatility was between
`near` and `far` above its mean on each of the last 22 days, the forecast for `k` days ahead is still at least
`s ^ k * near` and at most `s ^ ⌈k / 22⌉ * far` above it. So the model forgets no faster than an
autoregression that puts the whole weight `s` on yesterday, and at most 22 times more slowly. -/
theorem memory_between_two_bounds (h : Cascade P M) (nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM)
    (stable : M.total < 1) (t : ℤ) :
    ∀ᵐ ω ∂P, ∀ near far : ℝ, 0 ≤ near →
      (∀ i : ℕ, i < 22 → near ≤ M.rv (t - i) ω - M.mean ∧ M.rv (t - i) ω - M.mean ≤ far) →
      ∀ k : ℕ, M.total ^ k * near ≤ M.forecast P t (t + k) ω - M.mean ∧
        M.forecast P t (t + k) ω - M.mean ≤ M.total ^ ((k + 21) / 22) * far := by
  filter_upwards [forecast_path h nonneg stable t] with ω path near far pos start k
  have far_pos : 0 ≤ far := pos.trans ((start 0 (by norm_num)).1.trans (start 0 (by norm_num)).2)
  exact ⟨path.floor pos (fun i hi => by simpa only [forecast_past h] using (start i hi).1) k,
    path.ceiling far_pos (fun i hi => by simpa only [forecast_past h] using (start i hi).2) k⟩

/-- **No true long memory.** Whatever happened, the distance of the forecast from the mean shrinks at least
like a power of `s`, so the forecast returns to the mean. A true long-memory model has no such bound. -/
theorem memory_ends (h : Cascade P M) (nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM) (stable : M.total < 1) (t : ℤ) :
    ∀ᵐ ω ∂P, (∃ far : ℝ, ∀ k : ℕ, |M.forecast P t (t + k) ω - M.mean| ≤ M.total ^ ((k + 21) / 22) * far) ∧
      Tendsto (fun k : ℕ => M.forecast P t (t + k) ω) atTop (𝓝 M.mean) := by
  filter_upwards [forecast_path h nonneg stable t] with ω path
  set g : ℤ → ℝ := fun k => M.forecast P t (t + k) ω - M.mean with g_def
  let far : ℝ := ∑ i ∈ range 22, |g (-(i : ℕ))|
  have far_pos : 0 ≤ far := Finset.sum_nonneg fun i _ => abs_nonneg _
  have start : ∀ i < 22, |g (-(i : ℕ))| ≤ far := fun i hi =>
    Finset.single_le_sum (f := fun i : ℕ => |g (-(i : ℕ))|) (fun _ _ => abs_nonneg _) (mem_range.mpr hi)
  have mirrored : Path M.weight M.total fun k => -g k :=
    ⟨path.nonneg, path.sum, path.le_one, fun k => by rw [path.step k, ← Finset.sum_neg_distrib]; simp⟩
  have bound (k : ℕ) : |g k| ≤ M.total ^ ((k + 21) / 22) * far :=
    abs_le'.mpr ⟨path.ceiling far_pos (fun i hi => (le_abs_self _).trans (start i hi)) k,
      mirrored.ceiling far_pos (fun i hi => (neg_le_abs _).trans (start i hi)) k⟩
  have rate : Tendsto (fun k : ℕ => M.total ^ ((k + 21) / 22) * far) atTop (𝓝 0) := by
    have power := (tendsto_pow_atTop_nhds_zero_of_lt_one path.sum_nonneg stable).comp
      ((Nat.tendsto_div_const_atTop (n := 22) (by norm_num)).comp (tendsto_add_atTop_nat 21))
    simpa using power.mul_const far
  refine ⟨⟨far, bound⟩, ?_⟩
  simpa [g_def] using (squeeze_zero_norm bound rate).add_const M.mean

/-- **Yesterday alone forgets fast.** If the daily traders ignore the others, the model is the first-order
autoregression, and after `k` days exactly the share `φ ^ k` of a distance from the mean is left. -/
theorem yesterday_alone_forgets (h : Cascade P M) (alone : M.γD = 0) (stable : M.φD ≠ 1) (t : ℤ) :
    ∀ᵐ ω ∂P, ∀ k : ℕ, M.forecast P t (t + k) ω - M.mean = M.φD ^ k * (M.rv t ω - M.mean) := by
  have all : ∀ᵐ ω ∂P, ∀ k : ℕ, M.forecast P t (t + (k + 1)) ω
      = M.constant + ∑ i ∈ range 22, M.weight i * M.forecast P t (t + (k - i)) ω := by
    rw [ae_all_iff]
    exact fun k => forecast_step h t k
  filter_upwards [all] with ω step k
  have fixed : M.constant = M.mean * (1 - M.φD) := by
    have total : M.total = M.φD := by simp [Market.total, Market.βD, Market.βW, Market.βM, alone]
    rw [Market.mean, total, div_mul_cancel₀ _ (sub_ne_zero.mpr stable.symm)]
  induction k with
  | zero => simpa using congrArg (fun f => f ω - M.mean) (forecast_past h t 0)
  | succ k ih =>
    have one := step k
    simp only [Market.weight, Market.βD, Market.βW, Market.βM, alone, zero_mul, zero_div, ite_self, add_zero, ite_mul,
      Finset.sum_ite_eq', mem_range, Nat.ofNat_pos, ite_true, Nat.cast_zero, sub_zero] at one
    rw [Nat.cast_succ, one, fixed, pow_succ', mul_assoc, ← ih]
    ring

end Memory

/-! ### The assumptions are possible together -/

/-- Volatility that was high and comes down: every day half of its distance from the mean is left. -/
noncomputable def calm (t : ℤ) : ℝ := 1 / (1 - (1 / 6 + 5 / 186 + 22 / 25165818)) + (1 / 2) ^ t

/-- A market with this volatility in which all three groups of traders matter: each keeps one sixth of the
distance from the mean, together one half. The odd fractions undo the averages over 5 and 22 days. -/
noncomputable def calmMarket (Ω : Type*) [m0 : MeasurableSpace Ω] : Market Ω where
  cD := 1
  cW := 0
  cM := 0
  φD := 1 / 6
  φW := 5 / 186
  φM := 22 / 25165818
  γD := 1
  γW := 1
  known := Filtration.const ℤ m0 le_rfl
  rv t _ := calm t
  newsD _ _ := 0
  newsW _ _ := 0
  newsM _ _ := 0
  error _ _ := 0

theorem calm_sum (n : ℕ) (t : ℤ) :
    ∑ i ∈ range n, calm (t - i) = n * (1 / (1 - (1 / 6 + 5 / 186 + 22 / 25165818))) + (1 / 2) ^ t * (2 ^ n - 1) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih, calm, zpow_sub₀ (by norm_num), zpow_natCast]
    simp only [one_div, inv_pow, div_inv_eq_mul, Nat.cast_succ]
    ring

/-- The assumptions hold in this market, every group has a positive weight, the weights add up to less
than one and volatility is above its mean on every day: the theorems speak of something. -/
theorem assumptions_are_possible (P : Measure Ω) [IsProbabilityMeasure P] :
    Cascade P (calmMarket Ω) ∧ (0 < (calmMarket Ω).βD ∧ 0 < (calmMarket Ω).βW ∧ 0 < (calmMarket Ω).βM) ∧
      (calmMarket Ω).total < 1 ∧ ∀ t ω, (calmMarket Ω).mean < (calmMarket Ω).rv t ω := by
  have constant (c : ℝ) (t : ℤ) : P[fun _ => c | (calmMarket Ω).known t] = fun _ => c :=
    condExp_const ((calmMarket Ω).known.le t) c
  have zero (t : ℤ) : P[(fun _ => 0 : Ω → ℝ) | (calmMarket Ω).known t] =ᵐ[P] 0 := by rw [constant]; rfl
  have month (t : ℤ) : (calmMarket Ω).nextMonth t = fun _ =>
      0 + 22 / 25165818 * ((∑ i ∈ range 22, calm (t - i)) / (22 : ℕ)) + 0 := rfl
  have week (t : ℤ) : (calmMarket Ω).nextWeek P t = fun _ => 0 + 5 / 186 * ((∑ i ∈ range 5, calm (t - i)) / (5 : ℕ))
      + 1 * (0 + 22 / 25165818 * ((∑ i ∈ range 22, calm (t - i)) / (22 : ℕ)) + 0) + 0 := by
    funext ω
    rw [Market.nextWeek, month, constant]
    rfl
  have finite (c : ℝ) : Integrable (fun _ => c : Ω → ℝ) P := integrable_const c
  refine ⟨⟨fun _ => stronglyMeasurable_const, fun _ => finite _, fun _ => finite _, fun _ => finite _, fun _ => finite _,
    fun _ => finite _, zero, zero, zero, zero, fun t => ae_of_all _ fun ω => ?_⟩,
    ⟨?_, ?_, ?_⟩, ?_, fun t ω => ?_⟩
  · simp only [Market.nextDay, week, constant]
    change calm (t + 1) = 1 + 1 / 6 * calm t + 1 * _ + 0 - 0
    rw [calm_sum, calm_sum, calm, calm, zpow_add₀ (by norm_num)]
    norm_num
    ring
  · norm_num [Market.βD, calmMarket]
  · norm_num [Market.βW, calmMarket]
  · norm_num [Market.βM, calmMarket]
  · norm_num [Market.total, Market.βD, Market.βW, Market.βM, calmMarket]
  · have positive : (0 : ℝ) < (1 / 2) ^ t := by positivity
    norm_num [Market.mean, Market.constant, Market.total, Market.βD, Market.βW, Market.βM, calmMarket, calm] at positive ⊢
    linarith

end Har
