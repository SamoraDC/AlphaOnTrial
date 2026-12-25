module

public import ImbalanceMakerTaker

/-!
# Albers, Cucuringu, Howison and Shestopaloff (2025) on later days: the choice of the fills costs more than the rebate brings

Taken together, all orders at the best price are worth about nothing. The market chooses which of them are filled, and it fills the bad ones. The
first theorem splits the result of a maker into these two parts, whatever decides about the fills. The second says what a place nearer to the front of
the queue is worth. The third and the fourth put the measured averages into them. All amounts are in basis points of the price.
-/

@[expose] public section

open MeasureTheory Set

namespace ImbalanceMakerTakerOutcome

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}

/-- Average of `worth` over the cases in `s`. -/
noncomputable def average (P : Measure Ω) (s : Set Ω) (worth : Ω → ℝ) : ℝ := (∫ ω in s, worth ω ∂P) / P.real s

/-- What an order that was sent brings: its worth and what the exchange pays (`pay`, below zero for a fee) if it is filled, else nothing. -/
noncomputable def sent (filled : Set Ω) (worth : Ω → ℝ) (pay : ℝ) (ω : Ω) : ℝ := filled.indicator (fun ω => worth ω + pay) ω

variable [IsProbabilityMeasure P] {worth : Ω → ℝ} {filled : Set Ω}

theorem sum_is_average (s : Set Ω) (worth : Ω → ℝ) : ∫ ω in s, worth ω ∂P = P.real s * average P s worth := by
  by_cases h : P.real s = 0
  · have none : P s = 0 := by
      rw [measureReal_def, ENNReal.toReal_eq_zero_iff] at h
      exact h.resolve_right (measure_ne_top _ _)
    rw [h, zero_mul, setIntegral_measure_zero _ none]
  · rw [average]; field_simp

theorem sent_brings (integrable : Integrable worth P) (measurable : MeasurableSet filled) (pay : ℝ) :
    ∫ ω, sent filled worth pay ω ∂P = P.real filled * (average P filled worth + pay) := by
  have paid : IntegrableOn (fun _ : Ω => pay) filled P := integrableOn_const
  simp only [sent]
  rw [integral_indicator measurable, integral_add integrable.integrableOn paid, setIntegral_const, smul_eq_mul, sum_is_average]
  ring

/-- **The fills decide.** `worth` is what the order would be worth some time later, if it were filled at its price; `filled` is any event, so nothing
is assumed about who is filled or why. (1) An order that was sent brings the chance of a fill times (the average worth of the filled orders plus the
rebate): what the missed orders were worth does not appear. (2) A filled order is worth the average of all orders minus the share of the missed ones
times the lead of the missed over the filled. (3) So the maker earns exactly when their rebate is larger than the average loss after a fill. -/
theorem fills_decide (integrable : Integrable worth P) (measurable : MeasurableSet filled) (some_fills : 0 < P.real filled) (rebate : ℝ) :
    ∫ ω, sent filled worth rebate ω ∂P = P.real filled * (average P filled worth + rebate)
      ∧ average P filled worth = ∫ ω, worth ω ∂P - P.real filledᶜ * (average P filledᶜ worth - average P filled worth)
      ∧ (0 < ∫ ω, sent filled worth rebate ω ∂P ↔ -average P filled worth < rebate) := by
  refine ⟨sent_brings integrable measurable rebate, ?_, ?_⟩
  · have all := integral_add_compl measurable integrable
    rw [sum_is_average, sum_is_average] at all
    have rest : P.real filledᶜ = 1 - P.real filled := probReal_compl_eq_one_sub measurable
    rw [← all, rest]
    ring
  · rw [sent_brings integrable measurable, mul_pos_iff_of_pos_left some_fills]
    constructor <;> intro h <;> linarith

/-- **What a place is worth.** Two orders at the same price, valued at the same later moment. Whenever the one further behind is filled, so is the one
ahead, and a price that has moved against them has filled both. Then the place ahead is worth exactly the fills that only it gets. In none of them has
the price moved against the order, so each brings at least `pay`: half of the spread and the rebate, minus the fee. -/
theorem worth_of_a_place {move : Ω → ℝ} {ahead behind : Set Ω} (integrable : Integrable move P) (first : MeasurableSet ahead)
    (last : MeasurableSet behind) (sooner : behind ⊆ ahead) (passes : ∀ ω, move ω < 0 → ω ∈ behind) (pay : ℝ) :
    ∫ ω, sent ahead move pay ω ∂P - ∫ ω, sent behind move pay ω ∂P = ∫ ω in ahead \ behind, (move ω + pay) ∂P
      ∧ pay * P.real (ahead \ behind) ≤ ∫ ω, sent ahead move pay ω ∂P - ∫ ω, sent behind move pay ω ∂P := by
  have both : Integrable (fun ω => move ω + pay) P := integrable.add (integrable_const pay)
  have same : ∫ ω, sent ahead move pay ω ∂P - ∫ ω, sent behind move pay ω ∂P = ∫ ω in ahead \ behind, (move ω + pay) ∂P := by
    simp only [sent]
    rw [integral_indicator first, integral_indicator last, setIntegral_sdiff last both.integrableOn sooner]
  refine ⟨same, ?_⟩
  rw [same]
  have low : ∫ _ω in ahead \ behind, pay ∂P ≤ ∫ ω in ahead \ behind, (move ω + pay) ∂P := by
    refine setIntegral_mono_on (integrable_const pay).integrableOn both.integrableOn (first.diff last) fun ω h => ?_
    have : 0 ≤ move ω := not_lt.1 fun bad => h.2 (passes ω bad)
    linarith
  rw [setIntegral_const, smul_eq_mul] at low
  linarith

/-- The assumptions can be met whatever the price does: the last order is filled only when the price falls, the first one always. -/
example {move : Ω → ℝ} (measurable : Measurable move) : ∃ ahead behind : Set Ω, MeasurableSet ahead ∧ MeasurableSet behind ∧ behind ⊆ ahead
    ∧ ∀ ω, move ω < 0 → ω ∈ behind :=
  ⟨univ, {ω | move ω < 0}, .univ, measurableSet_lt measurable measurable_const, subset_univ _, fun _ h => h⟩

/-! ## The measured numbers: Bitcoin on Bybit, 28 February 2024 to 14 December 2026, five seconds after an order was filled or cancelled -/

-- measured: makers_bybit[Maker = Orders that are filled, %][Filled: middle]
/-- Orders that are filled in the estimated place in the queue, percent. -/
noncomputable def share : ℝ := 56.1347
-- measured: makers_bybit[Maker = Price five seconds after a fill, bp][Filled: middle]
/-- Worth of an order after a fill: the mid-price against its own price, so the half-spread is already in it. -/
noncomputable def afterFill : ℝ := -0.871447
-- measured: makers_bybit[Maker = … after an order that was not filled][Filled: middle]
noncomputable def afterMiss : ℝ := 1.04454
-- measured: makers_bybit[Maker = Price five seconds after a fill, bp][Filled: front]
/-- The same after a fill of the first in the queue. -/
noncomputable def afterFirstFill : ℝ := -0.281794

/-- Fees are not measurements. The paper's best tier of 2024 (its section 2): a rebate for the maker, a fee for the taker. -/
noncomputable def paperRebate : ℝ := 0.5
noncomputable def paperFee : ℝ := 1.5
/-- What a regular client of Bybit pays in 2026, and the best public tier of December 2026 (catalogue/fees.csv, with sources). -/
noncomputable def regularMaker : ℝ := 2
noncomputable def regularTaker : ℝ := 5.5
noncomputable def bestMaker : ℝ := 0
noncomputable def bestTaker : ℝ := 1.25

/-- **What went wrong for the maker.** In every market with the measured share of fills and the two measured averages, (1) all orders together are
worth about nothing; (2) so a test whose fills know nothing about the price, as if a coin decided (`blind`), shows a gain with the paper's rebate; (3)
the orders that the market fills lose even with this rebate; (4) a rebate would have been enough exactly if it had been above 0.871447. -/
theorem the_choice_of_fills_ate_the_rebate (integrable : Integrable worth P) (measurable : MeasurableSet filled)
    (chance : P.real filled = share / 100) (fill : average P filled worth = afterFill) (miss : average P filledᶜ worth = afterMiss) :
    |∫ ω, worth ω ∂P| < 0.04
      ∧ (∀ coin, MeasurableSet coin → 0 < P.real coin → (blind : ∫ ω in coin, worth ω ∂P = P.real coin * ∫ ω, worth ω ∂P) →
        0 < ∫ ω, sent coin worth paperRebate ω ∂P)
      ∧ ∫ ω, sent filled worth paperRebate ω ∂P < 0
      ∧ ∀ rebate, 0 < ∫ ω, sent filled worth rebate ω ∂P ↔ 0.871447 < rebate := by
  have some_fills : 0 < P.real filled := by rw [chance]; norm_num [share]
  have rest : P.real filledᶜ = 1 - share / 100 := by rw [probReal_compl_eq_one_sub measurable, chance]
  have all : ∫ ω, worth ω ∂P = afterFill + (1 - share / 100) * (afterMiss - afterFill) := by
    have := (fills_decide integrable measurable some_fills 0).2.1
    rw [fill, miss, rest] at this
    linarith
  refine ⟨?_, fun coin known some blind => ?_, ?_, fun rebate => ?_⟩
  · rw [all, abs_lt]
    norm_num [share, afterFill, afterMiss]
  · rw [sum_is_average] at blind
    have : average P coin worth = ∫ ω, worth ω ∂P := mul_left_cancel₀ some.ne' blind
    rw [sent_brings integrable known, this, all]
    exact mul_pos some (by norm_num [share, afterFill, afterMiss, paperRebate])
  · rw [sent_brings integrable measurable, chance, fill]
    norm_num [share, afterFill, paperRebate]
  · rw [(fills_decide integrable measurable some_fills rebate).2.2, fill]
    norm_num [afterFill]

/-- Such a market exists: one order in two cases, filled and missed, with the measured chances and averages. -/
example : ∃ (P : Measure Bool) (worth : Bool → ℝ) (filled : Set Bool), IsProbabilityMeasure P ∧ Integrable worth P ∧ MeasurableSet filled
    ∧ P.real filled = share / 100 ∧ average P filled worth = afterFill ∧ average P filledᶜ worth = afterMiss := by
  let P : Measure Bool := ENNReal.ofReal (share / 100) • Measure.dirac true + ENNReal.ofReal (1 - share / 100) • Measure.dirac false
  have a : (0 : ℝ) ≤ share / 100 := by norm_num [share]
  have b : (0 : ℝ) ≤ 1 - share / 100 := by norm_num [share]
  have prob : IsProbabilityMeasure P := ⟨by simp [P, ← ENNReal.ofReal_add a b]⟩
  have yes : P.real {true} = share / 100 := by simp [P, measureReal_def, a]
  have no : P.real {true}ᶜ = 1 - share / 100 := by rw [probReal_compl_eq_one_sub (measurableSet_singleton _), yes]
  have other : ({true} : Set Bool)ᶜ = {false} := by ext x; cases x <;> simp
  refine ⟨P, fun x => if x then afterFill else afterMiss, {true}, prob, .of_finite, measurableSet_singleton _, yes, ?_, ?_⟩
  · rw [average, integral_singleton, yes]
    norm_num [share]
  · have : P.real {false} = 1 - share / 100 := by rw [← other, no]
    rw [average, other, integral_singleton, this]
    norm_num [share]

/-- Both sides of a trade lose on average: the maker and the taker of `ImbalanceMakerTaker.both_lose_iff`. -/
def BothLose (P : Measure Ω) (drift : Ω → ℝ) (half rebate fee : ℝ) : Prop :=
  ∫ ω, (half + rebate - drift ω) ∂P < 0 ∧ ∫ ω, (drift ω - half - fee) ∂P < 0

/-- **Who loses at which fees.** `middle` and `first` are the moves of the price against orders in the estimated place and in the first place of the
queue, with the measured averages beyond the half-spread. (1) In the middle maker and taker both lose, with the paper's fees, with those of
regular clients and with those of the best public tier. (2) The first in the queue gains with the paper's rebate and loses without it. -/
theorem who_loses_at_which_fees {middle first : Ω → ℝ} (integrable : Integrable middle P) (too : Integrable first P) (half : ℝ)
    (average_move : ∫ ω, middle ω ∂P - half = -afterFill) (first_move : ∫ ω, first ω ∂P - half = -afterFirstFill) :
    (BothLose P middle half paperRebate paperFee ∧ BothLose P middle half (-regularMaker) regularTaker ∧ BothLose P middle half (-bestMaker) bestTaker)
      ∧ 0 < ∫ ω, (half + paperRebate - first ω) ∂P ∧ ∫ ω, (half - first ω) ∂P < 0 := by
  have gap : ∀ rebate fee : ℝ, rebate < -afterFill → -afterFill < fee → BothLose P middle half rebate fee := fun rebate fee low high =>
    (ImbalanceMakerTaker.both_lose_iff middle integrable half rebate fee).2.2 ⟨by linarith, by linarith⟩
  have value : ∀ c : ℝ, ∫ ω, (c - first ω) ∂P = c - ∫ ω, first ω ∂P := fun c => by
    rw [integral_sub (integrable_const _) too]; simp
  refine ⟨⟨gap _ _ ?_ ?_, gap _ _ ?_ ?_, gap _ _ ?_ ?_⟩, ?_, ?_⟩
  · norm_num [paperRebate, afterFill]
  · norm_num [paperFee, afterFill]
  · norm_num [regularMaker, afterFill]
  · norm_num [regularTaker, afterFill]
  · norm_num [bestMaker, afterFill]
  · norm_num [bestTaker, afterFill]
  · rw [value]
    have : -afterFirstFill < paperRebate := by norm_num [afterFirstFill, paperRebate]
    linarith
  · rw [value]
    have : 0 < -afterFirstFill := by norm_num [afterFirstFill]
    linarith

/-- Prices that always move by the measured averages meet the assumptions, for any half-spread. -/
example (half : ℝ) : ∃ middle first : Ω → ℝ, Integrable middle P ∧ Integrable first P
    ∧ ∫ ω, middle ω ∂P - half = -afterFill ∧ ∫ ω, first ω ∂P - half = -afterFirstFill :=
  ⟨fun _ => half - afterFill, fun _ => half - afterFirstFill, integrable_const _, integrable_const _, by simp, by simp⟩

end ImbalanceMakerTakerOutcome
