module

public import Common

/-!
# Conrad and Wahal (2020) on another market: the passive side loses, and waiting is still the cheaper way to trade

A resting order that is filled earns its distance from the mid-price and then stands on the wrong side of the move that follows. The first theorem
says when that earns money, for any distribution of the two. The second puts the average dollar traded at Bybit into it. The third asks another
question: somebody has to buy anyway. Is it cheaper to wait in the book than to buy at the market, although good moments are missed and filled orders
are the unlucky ones, and how large a rise must this buyer expect before hurrying is better? The fourth puts our simulated orders into it. All amounts
are in basis points of the price.
-/

@[expose] public section

open MeasureTheory

namespace RealizedSpreadTermOutcome

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}

/-- **When resting orders earn money.** `P` picks one of the dollars that were traded against them. It `earned` the distance to the mid-price at the
fill, the price then moved by `move` against it, and every fill gets the same `rebate` (a fee is a negative one). There is a profit on average exactly
when the rebate is more than the average move exceeds what was earned. Nothing is assumed about how the two are distributed or related. -/
theorem resting_pays_iff [IsProbabilityMeasure P] {earned move : Ω → ℝ} (earned_int : Integrable earned P) (move_int : Integrable move P)
    (rebate : ℝ) :
    0 < ∫ ω, (earned ω - move ω + rebate) ∂P ↔ ∫ ω, move ω ∂P < ∫ ω, earned ω ∂P + rebate := by
  have split : ∫ ω, (earned ω - move ω + rebate) ∂P = ∫ ω, earned ω ∂P - ∫ ω, move ω ∂P + rebate := by
    rw [integral_add (f := fun ω => earned ω - move ω) (earned_int.sub move_int) (integrable_const _), integral_sub earned_int move_int]
    simp
  rw [split]
  constructor <;> intro h <;> linarith

-- measured: curve[Seconds = 0][All together]
/-- What the average dollar earned at the fill: the effective spread against the mid-price before the order, from a book up to 0.1 second old. -/
noncomputable def earnedAtFill : ℝ := 1.16632
-- measured: curve[Seconds = 1][All together]
/-- What was left of it one second later. -/
noncomputable def left : ℝ := -0.629076
/-- What Bybit pays its largest market makers in the most traded contracts by its own table of 7 December 2026: 0.005%, not a measurement
(https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program). In August 2025 it was 0.0025%. A regular client
pays a fee of 2 instead, and the largest clients without such a contract pay nothing. -/
noncomputable def topRebate : ℝ := 0.5

/-- **The average dollar.** If the averages are the two that we measured, the price moved 1.795396 basis points against the passive side, half as much
again as it had earned. Both of these numbers are rough by the same amount, because they use the book before the order; what was left is not rough.
Then only a rebate above 0.629076 makes a profit, and the highest one for these contracts does not. -/
theorem the_average_dollar_loses [IsProbabilityMeasure P] {earned move : Ω → ℝ} (earned_int : Integrable earned P)
    (move_int : Integrable move P) (at_fill : ∫ ω, earned ω ∂P = earnedAtFill) (later : ∫ ω, (earned ω - move ω) ∂P = left) :
    ∫ ω, move ω ∂P = 1.795396 ∧ 1.5 * ∫ ω, earned ω ∂P < ∫ ω, move ω ∂P
      ∧ (∀ rebate : ℝ, 0 < ∫ ω, (earned ω - move ω + rebate) ∂P ↔ 0.629076 < rebate)
      ∧ ∀ rebate ≤ topRebate, ¬ 0 < ∫ ω, (earned ω - move ω + rebate) ∂P := by
  rw [integral_sub earned_int move_int, at_fill] at later
  have moved : ∫ ω, move ω ∂P = 1.795396 := by
    have : ∫ ω, move ω ∂P = earnedAtFill - left := by linarith
    rw [this]; norm_num [earnedAtFill, left]
  have even : ∀ rebate : ℝ, 0 < ∫ ω, (earned ω - move ω + rebate) ∂P ↔ 0.629076 < rebate := fun rebate => by
    rw [resting_pays_iff earned_int move_int, moved, at_fill, earnedAtFill]
    constructor <;> intro h <;> linarith
  refine ⟨moved, ?_, even, fun rebate small => ?_⟩
  · rw [moved, at_fill]; norm_num [earnedAtFill]
  · rw [even]
    have : topRebate < 0.629076 := by norm_num [topRebate]
    linarith

/-- What buyers pay above the mid-price of the start if they first wait at the bid and, where nobody sold to them, buy at the market when their time
is over. `move` is the rise of the mid-price until then, `taker` all that a market order pays beyond the half-spread: the fee and, for a large order,
the way deeper into the book. -/
noncomputable def waitThenTake (filled : Set Ω) (move : Ω → ℝ) (half maker taker : ℝ) (ω : Ω) : ℝ :=
  open Classical in if ω ∈ filled then maker - half else move ω + half + taker

/-- What a filled order has lost on average when the time is over: the fall of the price since the start, less the half-spread that it earned. -/
noncomputable def lossPerFill (P : Measure Ω) (filled : Set Ω) (move : Ω → ℝ) (half : ℝ) : ℝ :=
  (∫ ω in filled, -move ω ∂P) / P.real filled - half

/-- **Why somebody waits although waiting loses, and who should not.** In the cases without a fill the price rose, averaged over all cases, by the
rise that the buyer expects plus exactly what the price takes from the filled orders, before the half-spread that they earn. Buyers who wait save the
chance of a fill times the difference between a market order and a filled one, and pay the rise that they expect. So they should hurry only if they
expect a rise larger than that saving. If they know nothing about the next move (`∫ move = 0`), the chance of a fill decides how much they save, but
not whether they save: waiting is cheaper exactly when the loss per fill and the maker's fee are less than the half-spread and the taker's fee.

Nothing is assumed about how fills and moves are related. Assumed is that a market order costs the same at the end of the wait as at its start; after
a run of the price the book may be thinner. -/
theorem waiting_is_cheaper_iff [IsProbabilityMeasure P] {filled : Set Ω} {move : Ω → ℝ} (filled_set : MeasurableSet filled)
    (move_int : Integrable move P) (some_fills : 0 < P.real filled) (half maker taker : ℝ) :
    ∫ ω in filledᶜ, move ω ∂P = ∫ ω, move ω ∂P + P.real filled * (lossPerFill P filled move half + half)
      ∧ ∫ ω, waitThenTake filled move half maker taker ω ∂P
        = half + taker + ∫ ω, move ω ∂P - P.real filled * (half + taker - (lossPerFill P filled move half + maker))
      ∧ (∫ ω, waitThenTake filled move half maker taker ω ∂P < half + taker
        ↔ ∫ ω, move ω ∂P < P.real filled * (half + taker - (lossPerFill P filled move half + maker)))
      ∧ (∫ ω, move ω ∂P = 0 → (∫ ω, waitThenTake filled move half maker taker ω ∂P < half + taker
        ↔ lossPerFill P filled move half + maker < half + taker)) := by
  classical
  have shape : waitThenTake filled move half maker taker
      = fun ω => (move ω + (half + taker)) + filled.indicator (fun ω => -move ω + (maker - 2 * half - taker)) ω := by
    funext ω
    by_cases h : ω ∈ filled
    · simp [waitThenTake, h]; ring
    · simp [waitThenTake, h]; ring
  have part : Integrable (fun ω => -move ω + (maker - 2 * half - taker)) P := move_int.neg.add (integrable_const _)
  have cost : ∫ ω, waitThenTake filled move half maker taker ω ∂P
      = half + taker + ∫ ω, move ω ∂P + ((∫ ω in filled, -move ω ∂P) + P.real filled * (maker - 2 * half - taker)) := by
    rw [shape, integral_add (f := fun ω => move ω + (half + taker)) (move_int.add (integrable_const _)) (part.indicator filled_set),
      integral_add move_int (integrable_const _), integral_indicator filled_set,
      integral_add (f := fun ω => -move ω) move_int.neg.integrableOn (integrable_const _)]
    simp
    ring
  have share : ∫ ω in filled, -move ω ∂P = P.real filled * (lossPerFill P filled move half + half) := by
    rw [lossPerFill]; field_simp; ring
  have missed : ∫ ω in filledᶜ, move ω ∂P = ∫ ω, move ω ∂P + ∫ ω in filled, -move ω ∂P := by
    rw [integral_neg, ← integral_add_compl filled_set move_int]
    ring
  have total : ∫ ω, waitThenTake filled move half maker taker ω ∂P
      = half + taker + ∫ ω, move ω ∂P - P.real filled * (half + taker - (lossPerFill P filled move half + maker)) := by
    rw [cost, share]; ring
  have cheaper : ∫ ω, waitThenTake filled move half maker taker ω ∂P < half + taker
      ↔ ∫ ω, move ω ∂P < P.real filled * (half + taker - (lossPerFill P filled move half + maker)) := by
    rw [total]
    constructor <;> intro h <;> linarith
  exact ⟨by rw [missed, share], total, cheaper, fun no_view => by rw [cheaper, no_view, mul_pos_iff_of_pos_left some_fills, sub_pos]⟩

-- measured: maker[Price steps = fine; Filled = back][After 1 s]
/-- A simulated order at the end of the queue, contracts with fine price steps: profit per fill after one second. -/
noncomputable def fineSecond : ℝ := -1.07429
-- measured: maker[Price steps = fine; Filled = back][After 60 s]
noncomputable def fineMinute : ℝ := -1.35131
-- measured: maker[Price steps = fine; Filled = back][Two maker fees off]
noncomputable def fineTwoFees : ℝ := -5.07429
-- measured: maker[Price steps = fine; Filled = back][Out at the market]
/-- The same after the maker's fee, the way through the book for 10,000 dollars and the taker's fee. -/
noncomputable def fineOut : ℝ := -10.5889
-- measured: maker[Price steps = coarse; Filled = back][After 1 s]
noncomputable def coarseSecond : ℝ := -2.03867
-- measured: maker[Price steps = coarse; Filled = back][After 60 s]
noncomputable def coarseMinute : ℝ := -2.32309
-- measured: maker[Price steps = coarse; Filled = back][Out at the market]
noncomputable def coarseOut : ℝ := -18.2969
-- measured: maker[Price steps = fine; Filled = back][% filled]
/-- How many of a hundred orders at the end of the queue were filled within ten seconds; for the others the buyer has to go to the market. -/
noncomputable def fineFilled : ℝ := 51.1439
-- measured: maker[Price steps = coarse; Filled = back][% filled]
noncomputable def coarseFilled : ℝ := 33.4228

/-- The maker's fee of a regular client. -/
noncomputable def makerFee : ℝ := (fineSecond - fineTwoFees) / 2
/-- What a market order costs this client: the way through the book and the taker's fee. -/
noncomputable def fineMarket : ℝ := fineSecond - makerFee - fineOut
noncomputable def coarseMarket : ℝ := coarseSecond - makerFee - coarseOut

/-- What this client saves by waiting first if no move is expected, and so the rise that the client must expect before hurrying is better. -/
noncomputable def fineSaving : ℝ := fineFilled / 100 * (fineMarket - (-fineMinute + makerFee))
noncomputable def coarseSaving : ℝ := coarseFilled / 100 * (coarseMarket - (-coarseMinute + makerFee))

-- measured: horizon[Seconds = 60][Move after an event, bp]
/-- By how much the price goes on, within a minute, after an unusual amount of market orders. No other horizon of the table has more. -/
noncomputable def signal : ℝ := 0.627673

/-- **For a regular client who has to trade, waiting was the cheaper way, even with our signal.** Take any buyer who is filled as often as our orders
and whose filled orders lose what ours lost after a minute, the larger of our two losses with these rules. This buyer does better by hurrying only
when expecting a rise of more than 2.1 basis points with fine price steps and 3.3 with coarse ones, more than three times what our signal predicts on
average. Without a view this buyer pays between 70% and 80% of what a market order costs, the missed orders included.

The chance and the loss are averages over days and contracts, so this is an average buyer and no real one. Our orders knew nothing; those of a buyer
who follows a signal would probably be filled less often, and that we did not measure. -/
theorem waiting_was_cheaper :
    makerFee = 2 ∧ 2.1 < fineSaving ∧ 3.3 < coarseSaving ∧ 3 * signal < fineSaving
      ∧ ∀ {Ω : Type} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P] {filled : Set Ω} {move : Ω → ℝ} {half taker saving : ℝ},
        MeasurableSet filled → Integrable move P
        → (lossPerFill P filled move half = -fineMinute ∧ half + taker = fineMarket ∧ P.real filled = fineFilled / 100 ∧ saving = fineSaving
          ∨ lossPerFill P filled move half = -coarseMinute ∧ half + taker = coarseMarket ∧ P.real filled = coarseFilled / 100
            ∧ saving = coarseSaving)
        → (∫ ω, waitThenTake filled move half makerFee taker ω ∂P < half + taker ↔ ∫ ω, move ω ∂P < saving)
          ∧ (∫ ω, move ω ∂P = 0 → 0.7 * (half + taker) < ∫ ω, waitThenTake filled move half makerFee taker ω ∂P
            ∧ ∫ ω, waitThenTake filled move half makerFee taker ω ∂P < 0.8 * (half + taker)) := by
  refine ⟨by norm_num [makerFee, fineSecond, fineTwoFees],
    by norm_num [fineSaving, makerFee, fineMarket, fineSecond, fineTwoFees, fineOut, fineMinute, fineFilled],
    by norm_num [coarseSaving, makerFee, coarseMarket, fineSecond, fineTwoFees, coarseSecond, coarseOut, coarseMinute, coarseFilled],
    by norm_num [signal, fineSaving, makerFee, fineMarket, fineSecond, fineTwoFees, fineOut, fineMinute, fineFilled], ?_⟩
  intro Ω _ P _ filled move half taker saving filled_set move_int averages
  have some_fills : 0 < P.real filled := by
    rcases averages with ⟨_, _, share, _⟩ | ⟨_, _, share, _⟩ <;> rw [share]
    · norm_num [fineFilled]
    · norm_num [coarseFilled]
  obtain ⟨-, total, cheaper, -⟩ := waiting_is_cheaper_iff filled_set move_int some_fills half makerFee taker
  refine ⟨?_, fun no_view => ?_⟩
  · rw [cheaper]
    rcases averages with ⟨loss, market, share, rfl⟩ | ⟨loss, market, share, rfl⟩ <;> rw [loss, market, share] <;> rfl
  · rw [total, no_view]
    rcases averages with ⟨loss, market, share, -⟩ | ⟨loss, market, share, -⟩ <;> rw [loss, market, share]
    · norm_num [makerFee, fineMarket, fineSecond, fineTwoFees, fineOut, fineMinute, fineFilled]
    · norm_num [makerFee, coarseMarket, fineSecond, fineTwoFees, coarseSecond, coarseOut, coarseMinute, coarseFilled]

/-- The assumptions of the third theorem can hold, with filled orders that lose: the price goes up or down by `size`, each half of the time, and the
order is filled only when it falls. -/
example {size half : ℝ} (moves : 0 < size) :
    let P : Measure ℝ := (1 / 2 : ENNReal) • Measure.dirac (-size) + (1 / 2 : ENNReal) • Measure.dirac size
    P Set.univ = 1 ∧ ∫ x, x ∂P = 0 ∧ P.real (Set.Iio 0) = 1 / 2 ∧ lossPerFill P (Set.Iio 0) (fun x => x) half = size - half := by
  intro P
  have finite (a : ℝ) : Integrable (fun x : ℝ => x) ((1 / 2 : ENNReal) • Measure.dirac a) :=
    (integrable_dirac (by simp)).smul_measure (by simp)
  have weight : P.real (Set.Iio 0) = 1 / 2 := by
    simp [P, measureReal_def, moves, not_lt.2 moves.le]
  have fallen : P.restrict (Set.Iio 0) = (1 / 2 : ENNReal) • Measure.dirac (-size) := by
    simp [P, Measure.restrict_add, Measure.restrict_smul, restrict_dirac' (measurableSet_Iio (a := (0 : ℝ))), moves, not_lt.2 moves.le]
  refine ⟨?_, ?_, weight, ?_⟩
  · simp [P, ENNReal.inv_two_add_inv_two]
  · rw [integral_add_measure (finite _) (finite _)]
    simp
  · rw [lossPerFill, weight, fallen]
    simp
    ring

end RealizedSpreadTermOutcome
