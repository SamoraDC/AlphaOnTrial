module

public import Common
public import Mathlib.Probability.Distributions.Exponential

/-!
# Conrad and Wahal (2020): what a passive trader has left some time after a trade

The realized spread (equation 2 of the paper) is the distance between the price of a trade and the mid-price `τ` seconds later. Here some of
the traders who take the offer know where the price will go, and the quotes learn it after a time that nobody can foresee. The expected
realized spread then falls with the horizon as the paper's curve does, and there is one moment at which the profit of the passive side is
gone. With costs that moment comes sooner, or before the trade has begun.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Real

namespace RealizedSpreadTerm

variable {Ω : Type*} [MeasurableSpace Ω]

/-- One trade between somebody in a hurry and a waiting order. -/
structure Trade (P : Measure Ω) where
  /-- The prevailing mid-price. -/
  mid : ℝ
  /-- Half of the spread that the trader in a hurry pays. -/
  halfSpread : ℝ
  /-- By how much the price will move for those who know. -/
  news : ℝ
  /-- How fast the quotes learn it: the average time is `1 / speed`. -/
  speed : ℝ
  /-- 1 if the trader in a hurry buys, -1 if he sells. -/
  side : Ω → ℝ
  /-- The cases in which he knows something. -/
  informed : Set Ω
  /-- When the quotes have learned it, in seconds after the trade. -/
  learned : Ω → ℝ
  /-- Every other movement of the mid-price up to a horizon. -/
  noise : ℝ → Ω → ℝ
  speed_pos : 0 < speed
  side_sign : ∀ ω, side ω = 1 ∨ side ω = -1
  informed_set : MeasurableSet informed
  learned_measurable : Measurable learned
  /-- The time follows the exponential law: news that is not out yet is as likely as ever to come out in the next moment. -/
  learned_law : P.map learned = expMeasure speed
  /-- The quotes do not know when they face somebody who knows. -/
  unaware : ∀ τ, P.real (informed ∩ {ω | learned ω ≤ τ}) = P.real informed * P.real {ω | learned ω ≤ τ}
  noise_integrable : ∀ τ, Integrable (fun ω => side ω * noise τ ω) P
  /-- The other movements do not favour either side of the trade. -/
  noise_fair : ∀ τ, ∫ ω, side ω * noise τ ω ∂P = 0

namespace Trade

variable {P : Measure Ω} (T : Trade P)

/-- Price of the trade: the mid-price plus the half-spread for a buyer, minus for a seller. -/
def price (ω : Ω) : ℝ := T.mid + T.side ω * T.halfSpread

open Classical in
/-- Mid-price `τ` seconds after the trade. -/
noncomputable def later (τ : ℝ) (ω : Ω) : ℝ :=
  T.mid + (if ω ∈ T.informed ∩ {ω | T.learned ω ≤ τ} then T.side ω * T.news else 0) + T.noise τ ω

/-- Equation (2), in units of money: what the passive side has if it closes at the mid-price after `τ` seconds. -/
noncomputable def realizedSpread (τ : ℝ) (ω : Ω) : ℝ := T.side ω * (T.price ω - T.later τ ω)

/-- What the news costs the passive side on average once the quotes know all of it. -/
noncomputable def loss : ℝ := P.real T.informed * T.news

end Trade

/-- Price impact after `τ` seconds when `loss` is all of it. -/
noncomputable def impact (loss speed τ : ℝ) : ℝ := loss * (1 - exp (-(speed * τ)))

namespace Trade

variable {P : Measure Ω} (T : Trade P)

/-- The cases in which the news has reached the quotes by the horizon. -/
def hit (τ : ℝ) : Set Ω := T.informed ∩ {ω | T.learned ω ≤ τ}

theorem hit_measurable (τ : ℝ) : MeasurableSet (T.hit τ) :=
  T.informed_set.inter (measurableSet_le T.learned_measurable measurable_const)

/-- Trade by trade: the half-spread, minus the news if it is out, minus the other movements. -/
theorem realizedSpread_eq (τ : ℝ) :
    T.realizedSpread τ = fun ω => (T.halfSpread - (T.hit τ).indicator (fun _ => T.news) ω) - T.side ω * T.noise τ ω := by
  classical
  funext ω
  have square : T.side ω * T.side ω = 1 := by rcases T.side_sign ω with h | h <;> rw [h] <;> norm_num
  by_cases h : ω ∈ T.informed ∩ {ω | T.learned ω ≤ τ}
  · have h' : ω ∈ T.hit τ := h
    simp only [realizedSpread, price, later, ite_eq_left h, Set.indicator_of_mem h']
    linear_combination (T.halfSpread - T.news) * square
  · have h' : ω ∉ T.hit τ := h
    simp only [realizedSpread, price, later, ite_eq_right h, Set.indicator_of_notMem h']
    linear_combination T.halfSpread * square

theorem integrable_known [IsFiniteMeasure P] (τ : ℝ) :
    Integrable (fun ω => T.halfSpread - (T.hit τ).indicator (fun _ => T.news) ω) P :=
  (integrable_const _).sub ((integrable_const _).indicator (T.hit_measurable τ))

theorem integrable_realizedSpread [IsFiniteMeasure P] (τ : ℝ) : Integrable (T.realizedSpread τ) P := by
  rw [realizedSpread_eq]
  exact (T.integrable_known τ).sub (T.noise_integrable τ)

end Trade

/-- **The falling curve of the paper.** The expected realized spread is the half-spread minus an impact that grows with the horizon. -/
theorem expected_realized_spread {P : Measure Ω} [IsProbabilityMeasure P] (T : Trade P) {τ : ℝ} (after : 0 ≤ τ) :
    ∫ ω, T.realizedSpread τ ω ∂P = T.halfSpread - impact T.loss T.speed τ := by
  have chance : P.real {ω | T.learned ω ≤ τ} = 1 - exp (-(T.speed * τ)) := by
    have law := cdf_expMeasure_eq T.speed_pos τ
    have := isProbabilityMeasure_expMeasure T.speed_pos
    rw [ite_eq_left after, cdf_eq_real, ← T.learned_law, map_measureReal_apply T.learned_measurable measurableSet_Iic] at law
    exact law
  have known : Integrable ((T.hit τ).indicator fun _ => T.news) P := (integrable_const _).indicator (T.hit_measurable τ)
  rw [T.realizedSpread_eq, integral_sub (T.integrable_known τ) (T.noise_integrable τ), integral_sub (integrable_const _) known,
    T.noise_fair, integral_indicator_const _ (T.hit_measurable τ), Trade.hit, T.unaware, chance]
  simp only [integral_const, probReal_univ, smul_eq_mul, one_mul, sub_zero, impact, Trade.loss]
  ring

/-- The zero-profit horizon: the time after which the impact is as large as `margin`. -/
noncomputable def horizon (loss speed margin : ℝ) : ℝ := log (loss / (loss - margin)) / speed

/-- The impact stays below a margin exactly up to its horizon. -/
theorem below_iff {loss speed margin τ : ℝ} (fast : 0 < speed) (positive : 0 < margin) (less : margin < loss) :
    impact loss speed τ < margin ↔ τ < horizon loss speed margin := by
  have rest : 0 < loss - margin := by linarith
  have all : 0 < loss := by linarith
  rw [horizon, lt_div_iff₀ fast, lt_log_iff_exp_lt (by positivity), lt_div_iff₀ rest, impact]
  have split : exp (-(speed * τ)) * exp (τ * speed) = 1 := by rw [← exp_add]; simp [mul_comm]
  have up := exp_pos (τ * speed)
  constructor <;> intro h
  · nlinarith [mul_lt_mul_of_pos_right (show loss - margin < loss * exp (-(speed * τ)) by linarith) up]
  · have : (loss - margin) * exp (τ * speed) < loss * exp (-(speed * τ)) * exp (τ * speed) := by
      rw [mul_assoc, split]; linarith
    linarith [lt_of_mul_lt_mul_right this up.le]

/-- **The zero-profit horizon.** If those who know take more in the end than the half-spread, the passive side has a profit before one moment,
nothing at it and a loss after it. Quotes that learn `k` times as fast bring that moment `k` times as near. -/
theorem zero_profit_horizon {P : Measure Ω} [IsProbabilityMeasure P] (T : Trade P) (spread : 0 < T.halfSpread)
    (harmful : T.halfSpread < T.loss) :
    0 < horizon T.loss T.speed T.halfSpread
      ∧ (∀ τ, 0 ≤ τ → (0 < ∫ ω, T.realizedSpread τ ω ∂P ↔ τ < horizon T.loss T.speed T.halfSpread))
      ∧ ∫ ω, T.realizedSpread (horizon T.loss T.speed T.halfSpread) ω ∂P = 0
      ∧ ∀ k, 0 < k → horizon T.loss (k * T.speed) T.halfSpread = horizon T.loss T.speed T.halfSpread / k := by
  have rest : 0 < T.loss - T.halfSpread := by linarith
  have all : 0 < T.loss := by linarith
  have speed := T.speed_pos
  have positive : 0 < horizon T.loss T.speed T.halfSpread :=
    (below_iff speed spread harmful).1 (by simpa [impact] using spread)
  refine ⟨positive, fun τ after => ?_, ?_, fun k hk => ?_⟩
  · rw [expected_realized_spread T after, sub_pos, below_iff speed spread harmful]
  · rw [expected_realized_spread T positive.le, impact, horizon, mul_div_cancel₀ _ speed.ne', exp_neg, exp_log (by positivity), inv_div]
    field_simp
    ring
  · unfold horizon
    field_simp

/-- **When does a waiting order earn money?** `cost` is all that the round trip pays: the maker fee, the way out and its fee. An order
closed after `τ` seconds has a profit on average exactly when the half-spread exceeds the cost and either the news takes no more than the
difference, or the order is closed before the horizon of the difference. If the cost is larger than the half-spread, no speed helps. -/
theorem waiting_order_earns_iff {P : Measure Ω} [IsProbabilityMeasure P] (T : Trade P) {cost τ : ℝ} (news : 0 ≤ T.loss) (after : 0 ≤ τ) :
    0 < ∫ ω, (T.realizedSpread τ ω - cost) ∂P
      ↔ cost < T.halfSpread ∧ (T.loss ≤ T.halfSpread - cost ∨ τ < horizon T.loss T.speed (T.halfSpread - cost)) := by
  have expected := expected_realized_spread T after
  rw [integral_sub (T.integrable_realizedSpread τ) (integrable_const _), expected]
  simp only [integral_const, probReal_univ, smul_eq_mul, one_mul]
  have fading : exp (-(T.speed * τ)) ≤ 1 := exp_le_one_iff.2 (by nlinarith [T.speed_pos])
  have left := exp_pos (-(T.speed * τ))
  have lost : 0 ≤ impact T.loss T.speed τ := mul_nonneg news (by linarith)
  constructor
  · intro gain
    refine ⟨by linarith, ?_⟩
    rcases le_or_gt T.loss (T.halfSpread - cost) with h | h
    · exact .inl h
    · exact .inr ((below_iff T.speed_pos (by linarith) h).1 (by linarith))
  · rintro ⟨margin, small | soon⟩
    · have : impact T.loss T.speed τ < T.halfSpread - cost := by
        unfold impact
        rcases news.eq_or_lt with h | h
        · rw [← h]; linarith
        · nlinarith
      linarith
    · rcases le_or_gt T.loss (T.halfSpread - cost) with h | h
      · have : impact T.loss T.speed τ < T.halfSpread - cost := by
          unfold impact
          rcases news.eq_or_lt with h' | h'
          · rw [← h']; linarith
          · nlinarith
        linarith
      · linarith [(below_iff T.speed_pos (by linarith) h).2 soon]

/-- The assumptions can hold: everybody knows, the news is worth three half-spreads and comes out after two seconds on average. -/
noncomputable def example_trade : Trade (expMeasure 0.5) where
  mid := 100
  halfSpread := 1
  news := 3
  speed := 0.5
  side _ := 1
  informed := Set.univ
  learned := id
  noise _ _ := 0
  speed_pos := by norm_num
  side_sign _ := .inl rfl
  informed_set := MeasurableSet.univ
  learned_measurable := measurable_id
  learned_law := Measure.map_id
  unaware τ := by
    have := isProbabilityMeasure_expMeasure (show (0 : ℝ) < 0.5 by norm_num)
    simp
  noise_integrable _ := by simp
  noise_fair _ := by simp

/-- There the passive side has a profit for less than a second and a loss after it. -/
example : 0 < example_trade.halfSpread ∧ example_trade.halfSpread < example_trade.loss := by
  have := isProbabilityMeasure_expMeasure (show (0 : ℝ) < 0.5 by norm_num)
  have loss : example_trade.loss = 3 := by
    change (expMeasure 0.5).real Set.univ * 3 = 3
    rw [probReal_univ, one_mul]
  rw [loss]
  norm_num [example_trade]

end RealizedSpreadTerm
