module

public import Common
public import Mathlib.Probability.Martingale.Basic

/-!
# Avellaneda and Stoikov (2008) on a real market: why the profit became a loss

In the model an order that reaches a quote knows nothing about the price, so the dealer keeps the whole distance between the quote and the market
price. The first theorem splits the profit of any dealer in any market into two parts: where the price stands at the end of the step of the fill, and
where it goes from there. Only the first part is left when the price has no drift. The second theorem puts the measured numbers in: both parts were
losses. The third asks why the loss exploded over the years, and the fourth why no year could have paid a regular fee.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory

namespace MarketMakingOutcome

section TwoParts

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}

/-- Average profit of all trades up to step `N`, valued at the price of step `N`. In step `n` the dealer's
purchases minus sales are `trade n` shares, and payments minus receipts are `spent n` dollars. Both quotes may be hit in the same step: then
`trade n = 0` and `spent n` is minus the spread. `S n` is the market price at the end of that step. -/
noncomputable def profit (P : Measure Ω) (S spent trade : ℕ → Ω → ℝ) (N : ℕ) : ℝ :=
  ∫ ω, ∑ n ∈ Finset.range (N + 1), (trade n ω * S N ω - spent n ω) ∂P

/-- The same with every trade valued at the end of its own step. -/
noncomputable def atTheFill (P : Measure Ω) (S spent trade : ℕ → Ω → ℝ) (N : ℕ) : ℝ :=
  ∫ ω, ∑ n ∈ Finset.range (N + 1), (trade n ω * S n ω - spent n ω) ∂P

/-- What the price adds after the steps of the fills. -/
noncomputable def afterwards (P : Measure Ω) (S trade : ℕ → Ω → ℝ) (N : ℕ) : ℝ :=
  ∫ ω, ∑ n ∈ Finset.range (N + 1), trade n ω * (S N ω - S n ω) ∂P

/-- **A fair price decides at the fill.** Whatever the quotes, the orders and the price are, the profit is the sum of the two parts. If the price has
no drift given what is known (a martingale, as in the paper), the second is zero, whatever the dealer holds and however long. The loss is then exactly
what the price has run beyond the quotes when the step of the fill ends. Real prices may break this assumption, and the next theorem shows that ours
did. -/
theorem a_fair_price_decides_at_the_fill [IsFiniteMeasure P] {ℱ : Filtration ℕ ‹MeasurableSpace Ω›} {S spent trade : ℕ → Ω → ℝ} {most : ℝ}
    (known : ∀ n, StronglyMeasurable[ℱ n] (trade n)) (bounded : ∀ n ω, |trade n ω| ≤ most)
    (price : ∀ n, Integrable (S n) P) (spent_int : ∀ n, Integrable (spent n) P) (N : ℕ) :
    profit P S spent trade N = atTheFill P S spent trade N + afterwards P S trade N ∧ (Martingale S ℱ P → afterwards P S trade N = 0) := by
  have times {f : Ω → ℝ} (h : Integrable f P) (n : ℕ) : Integrable (fun ω => trade n ω * f ω) P :=
    h.bdd_mul (c := most) ((known n).mono (ℱ.le n)).aestronglyMeasurable (.of_forall fun ω => by simpa using bounded n ω)
  have marked (n : ℕ) : Integrable (fun ω => trade n ω * S n ω - spent n ω) P := (times (price n) n).sub (spent_int n)
  have later (n : ℕ) : Integrable (fun ω => trade n ω * (S N ω - S n ω)) P := times ((price N).sub (price n)) n
  constructor
  · unfold profit atTheFill afterwards
    rw [← integral_add (integrable_finsetSum _ fun n _ => marked n)
      (integrable_finsetSum _ fun n _ => later n)]
    congr 1
    funext ω
    rw [← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun n _ => by ring
  · intro fair
    unfold afterwards
    rw [integral_finsetSum _ fun n _ => later n]
    refine Finset.sum_eq_zero fun n small => ?_
    have early : n ≤ N := Nat.lt_succ_iff.1 (Finset.mem_range.1 small)
    have forecast : P[fun ω => S N ω - S n ω | ℱ n] =ᵐ[P] 0 := by
      filter_upwards [condExp_sub (fair.integrable N) (fair.integrable n) (ℱ n), fair.condExp_ae_eq early, fair.condExp_ae_eq (le_refl n)] with ω a b c
      calc _ = (P[S N | ℱ n]) ω - (P[S n | ℱ n]) ω := a
        _ = 0 := by rw [b, c, sub_self]
    rw [← integral_condExp (ℱ.le n)]
    refine (integral_congr_ae (g := fun _ => (0 : ℝ)) ?_).trans (by simp)
    filter_upwards [condExp_mul_of_stronglyMeasurable_left (known n) (later n) ((price N).sub (price n)), forecast]
      with ω a b
    calc _ = trade n ω * (P[fun ω => S N ω - S n ω | ℱ n]) ω := a
      _ = 0 := by rw [b]; simp

-- measured: after_the_trade[Trade valued = at the end of the same second][Kept per trade %]
/-- What a trade of symmetric quotes has left of its half-spread when the second of the fill ends, in percent. -/
noncomputable def keptAtOnce : ℝ := -203.425
-- measured: after_the_trade[Trade valued = at the end of the session][Kept per trade %]
/-- The same at the end of the session of 200 seconds. -/
noncomputable def keptAtTheEnd : ℝ := -354.083

/-- **Both parts were losses.** Take a dealer of the first theorem whose trades, `count` shares on average, have left the two measured parts of the
half-spread `half`. Then (1) the price took another one and a half half-spreads per share after the step of the fill; (2) so the price did have a
drift, and it went against the dealer; (3) without any fee the dealer needs a rebate of more than three and a half half-spreads per share, and of more
than two even if every trade could be closed at the end of its own second at the market price. So neither patience nor closing at once would have
saved the dealer. -/
theorem lost_at_once_and_afterwards [IsFiniteMeasure P] {ℱ : Filtration ℕ ‹MeasurableSpace Ω›} {S spent trade : ℕ → Ω → ℝ} {most : ℝ}
    (known : ∀ n, StronglyMeasurable[ℱ n] (trade n)) (bounded : ∀ n ω, |trade n ω| ≤ most)
    (price : ∀ n, Integrable (S n) P) (spent_int : ∀ n, Integrable (spent n) P) {N : ℕ} {half count : ℝ} (spread : 0 < half) (trades : 0 < count)
    (at_once : atTheFill P S spent trade N = keptAtOnce / 100 * half * count) (at_the_end : profit P S spent trade N = keptAtTheEnd / 100 * half * count) :
    afterwards P S trade N < -(1.5 * half * count) ∧ ¬ Martingale S ℱ P
      ∧ (∀ rebate, 0 ≤ profit P S spent trade N + rebate * count → 3.5 * half < rebate)
      ∧ ∀ rebate, 0 ≤ atTheFill P S spent trade N + rebate * count → 2 * half < rebate := by
  obtain ⟨sum, fair⟩ := a_fair_price_decides_at_the_fill known bounded price spent_int N
  have size : 0 < half * count := mul_pos spread trades
  have more : afterwards P S trade N < -(1.5 * half * count) := by
    rw [at_once, at_the_end, keptAtOnce, keptAtTheEnd] at sum
    linarith
  refine ⟨more, fun h => ?_, fun rebate even => ?_, fun rebate even => ?_⟩
  · rw [fair h] at more
    linarith
  · rw [at_the_end, keptAtTheEnd] at even
    have : 0 < (rebate - 3.5 * half) * count := by linarith
    linarith [pos_of_mul_pos_left this trades.le]
  · rw [at_once, keptAtOnce] at even
    have : 0 < (rebate - 2 * half) * count := by linarith
    linarith [pos_of_mul_pos_left this trades.le]

/-- The assumptions can hold together: one share bought at 0, and a price that stands two units below at the end of the step and falls on. There is only
one course of events here, so every quantity is known and has an average. -/
example : ∃ S spent trade : ℕ → Unit → ℝ, (∀ n ω, |trade n ω| ≤ 1)
    ∧ atTheFill (Measure.dirac ()) S spent trade 1 = keptAtOnce / 100 * 1 * 1 ∧ profit (Measure.dirac ()) S spent trade 1 = keptAtTheEnd / 100 * 1 * 1 :=
  ⟨fun n _ => if n = 0 then keptAtOnce / 100 else keptAtTheEnd / 100, fun _ _ => 0, fun n _ => if n = 0 then 1 else 0,
    fun n _ => by dsimp only; split_ifs <;> simp, by simp [atTheFill, Finset.sum_range_succ], by simp [profit]⟩

end TwoParts

section Years

/-- The part of the half-spread `half` that is left on an average fill, when the price has moved by `against` in the direction that hurts
between the quote and the moment at which the trade is valued. -/
noncomputable def keptShare {Ω : Type*} [MeasurableSpace Ω] (P : Measure Ω) (filled : Set Ω) (against : Ω → ℝ) (half : ℝ) : ℝ :=
  (∫ ω in filled, (half - against ω) ∂P) / P.real filled / half

-- measured: by_year[Year = 2019][Half-spread (bp)]
noncomputable def half2019 : ℝ := 1.90894
-- measured: by_year[Year = 2019][Kept per trade %]
noncomputable def kept2019 : ℝ := 6.82121
-- measured: by_year[Year = 2026][Half-spread (bp)]
noncomputable def half2026 : ℝ := 0.238865
-- measured: by_year[Year = 2026][Kept per trade %]
noncomputable def kept2026 : ℝ := -839.88

/-- What is left is one minus the average move against the fills, counted in half-spreads. -/
theorem keptShare_eq {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsFiniteMeasure P] {filled : Set Ω} {against : Ω → ℝ} {half : ℝ}
    (move : IntegrableOn against filled P) (some_fills : 0 < P.real filled) (spread : 0 < half) :
    keptShare P filled against half = 1 - (∫ ω in filled, against ω ∂P) / P.real filled / half := by
  rw [keptShare, integral_sub (integrable_const _) move, setIntegral_const, smul_eq_mul]
  field_simp

/-- **The spread shrank and the move did not.** Take the fills of 2019 (`P`) and those of 2026 (`P'`), each like the average of its year. Our half-spread fell
to about an eighth. The fills of 2019 with the half-spread of 2026 would have lost more than six half-spreads each. The
fills of 2026 with the half-spread of 2019 would have lost less than a fifth of one. So the narrower quotes, and not wilder prices, turned a small gain into
a loss of eight half-spreads. This holds for the same fills: a wider quote would have been filled less often, and after larger moves. -/
theorem the_narrow_spread_multiplied_the_loss {Ω Ω' : Type*} [MeasurableSpace Ω] [MeasurableSpace Ω'] {P : Measure Ω} {P' : Measure Ω'}
    [IsFiniteMeasure P] [IsFiniteMeasure P'] {filled : Set Ω} {filled' : Set Ω'} {against : Ω → ℝ} {against' : Ω' → ℝ}
    (move : IntegrableOn against filled P) (move' : IntegrableOn against' filled' P') (some_fills : 0 < P.real filled) (some_fills' : 0 < P'.real filled')
    (early : keptShare P filled against half2019 = kept2019 / 100) (late : keptShare P' filled' against' half2026 = kept2026 / 100) :
    7.9 * half2026 < half2019 ∧ keptShare P filled against half2026 < -6 ∧ -0.2 < keptShare P' filled' against' half2019 := by
  have a : 0 < half2019 := by norm_num [half2019]
  have b : 0 < half2026 := by norm_num [half2026]
  rw [keptShare_eq move some_fills a, sub_eq_iff_eq_add] at early
  rw [keptShare_eq move' some_fills' b, sub_eq_iff_eq_add] at late
  rw [keptShare_eq move some_fills b, keptShare_eq move' some_fills' a]
  set m := (∫ ω in filled, against ω ∂P) / P.real filled
  set m' := (∫ ω in filled', against' ω ∂P') / P'.real filled'
  have x : m = (1 - kept2019 / 100) * half2019 := by rw [← div_eq_iff a.ne']; linarith
  have y : m' = (1 - kept2026 / 100) * half2026 := by rw [← div_eq_iff b.ne']; linarith
  refine ⟨by norm_num [half2019, half2026], ?_, ?_⟩
  · rw [x]; norm_num [half2019, half2026, kept2019]
  · rw [y]; norm_num [half2019, half2026, kept2026]

-- measured: by_year[Year = 2018][Half-spread (bp)]
/-- Average distance of the quotes in 2018, the widest of all years, in basis points of the price. -/
noncomputable def widest : ℝ := 5.13582
/-- What a regular customer of Binance pays per trade, 0.1%, in basis points. Not a measurement: the source is in `study.toml`. -/
noncomputable def regularFee : ℝ := 10

/-- **No year pays the regular fee.** `r` is the price move after the quote, in favour of the dealer, and `fill r` the chance of a fill before such a move. If the
price has no drift over all moments, filled or not, and a fill is not more likely before a good move than before a bad one, a filled quote keeps on
average at most its distance less the fee. At the distance of our widest year that is a loss, however harmless the orders. The second assumption is
the usual one for a waiting order; a dealer who sees where the price will go and quotes only then would break it. -/
theorem no_year_pays_the_regular_fee (move : Measure ℝ) [IsProbabilityMeasure move] {fill : ℝ → ℝ} (falling : Antitone fill)
    (move_int : Integrable (fun r => r) move) (fill_int : Integrable fill move) (both_int : Integrable (fun r => r * fill r) move)
    (some_fills : 0 < ∫ r, fill r ∂move) (no_drift : ∫ r, r ∂move = 0) :
    let kept (distance fee : ℝ) : ℝ := distance + (∫ r, r * fill r ∂move) / (∫ r, fill r ∂move) - fee
    (∀ distance fee, kept distance fee ≤ distance - fee) ∧ ∀ distance ≤ widest, kept distance regularFee < 0 := by
  intro kept
  have bound : ∀ distance fee, kept distance fee ≤ distance - fee := fun distance fee => by
    have := Common.filled_orders_earn_less move falling move_int fill_int both_int some_fills
    simp only [kept]
    linarith
  refine ⟨bound, fun distance year => ?_⟩
  have := bound distance regularFee
  have : widest < regularFee := by norm_num [widest, regularFee]
  linarith

end Years

end MarketMakingOutcome
