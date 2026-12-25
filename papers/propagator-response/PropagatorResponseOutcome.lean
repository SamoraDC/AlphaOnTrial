module

public import Common
public import PropagatorResponse

/-!
# Bouchaud, Gefen, Potters and Wyart (2004) on crypto futures: who would earn if impact did not fade?

The paper says that the impact of old trades fades just fast enough to hide that buyers follow buyers. Somebody must see to it. Two traders can
notice when it does not: one who runs after each order and pays for a round trip, and one who waits in the book and is run over.

1. The growth of the response after the first trade is exactly what a trader earns, before costs, by trading in the direction of every order, from
   just before the next trade on.
   So if nobody who knows the past can earn, the response grows by no more than the cost of the cheapest trader (`growth_is_the_prize`).
2. Then the fading has to follow the persistence of the orders, whatever its size and shape, up to that cost (`fading_must_follow_persistence`).
3. If impact stayed, the follower would notice only above the cost, the waiting side from the first step on (`who_would_notice`).

The last theorem puts the measured numbers in. Orders may depend on their past in any way and impact may have any form. Amounts are in basis points.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset PropagatorResponse

namespace PropagatorResponseOutcome

variable {Ω : Type*} [m₀ : MeasurableSpace Ω] {P : Measure Ω} (M : Market P)

/-- What a follower earns on average: they trade in the direction of trade `n` just before the next one, close `ℓ` trades after trade `n` and pay
`cost` for the round trip. -/
noncomputable def follow (n ℓ : ℕ) (cost : ℝ) : ℝ := gain P (M.flow n) (fun ω => M.price (n + ℓ) ω - M.price (n + 1) ω) cost

/-- What the waiting side of trade `n` keeps on average, measured `ℓ` trades later: half of the spread, less the move of the price against it, before
fees and rebates. Equation (26) of the paper has the same idea in another count: the whole spread, less the move after the first impact. -/
noncomputable def keeps (n ℓ : ℕ) (half : ℝ) : ℝ := ∫ ω, (half - (M.price (n + ℓ) ω - M.price n ω) * M.flow n ω) ∂P

/-- How many of the next trades, up to `ℓ` trades after trade `n`, go the same way as trade `n` on balance: the sum of the correlations of the signs. -/
noncomputable def partners (n ℓ : ℕ) : ℝ := ∑ j ∈ Ico 1 ℓ, ∫ ω, M.flow (n + j) ω * M.flow n ω ∂P

/-- How much of the impact of all old trades disappears in the direction of trade `n` between the next trade and `ℓ` trades after it. -/
noncomputable def faded (n ℓ : ℕ) : ℝ := ∑ j ∈ Ico 1 ℓ, ∫ ω, M.givenBack (n + j) ω * M.flow n ω ∂P

theorem move_square (n ℓ : ℕ) : MemLp (fun ω => M.price (n + ℓ) ω - M.price n ω) 2 P := by
  simp only [M.price_add n ℓ]
  exact memLp_finsetSum _ fun j _ => M.change_square _

variable [IsProbabilityMeasure P]

/-- The rule that goes with the order earns the growth of the response less the cost. -/
theorem follow_eq {n : ℕ} (signs : ∀ ω, |M.flow n ω| = 1) (ℓ : ℕ) (cost : ℝ) :
    follow M n ℓ cost = M.response n ℓ - M.response n 1 - cost := by
  have a : Integrable (fun ω => (M.price (n + ℓ) ω - M.price n ω) * M.flow n ω) P := (move_square M n ℓ).integrable_mul (M.flow_square n)
  have b : Integrable (fun ω => (M.price (n + 1) ω - M.price n ω) * M.flow n ω) P := (move_square M n 1).integrable_mul (M.flow_square n)
  have shape : ∀ ω, M.flow n ω * (M.price (n + ℓ) ω - M.price (n + 1) ω) - cost * |M.flow n ω|
      = (M.price (n + ℓ) ω - M.price n ω) * M.flow n ω - (M.price (n + 1) ω - M.price n ω) * M.flow n ω - cost := fun ω => by
    rw [signs]; ring
  have ab : Integrable (fun ω => (M.price (n + ℓ) ω - M.price n ω) * M.flow n ω - (M.price (n + 1) ω - M.price n ω) * M.flow n ω) P := a.sub b
  unfold follow gain Market.response
  simp only [shape]
  rw [integral_sub ab (integrable_const cost), integral_sub a b]
  simp

/-- What the waiting side keeps is half of the spread less the response. -/
theorem keeps_eq (n ℓ : ℕ) (half : ℝ) : keeps M n ℓ half = half - M.response n ℓ := by
  have a : Integrable (fun ω => (M.price (n + ℓ) ω - M.price n ω) * M.flow n ω) P := (move_square M n ℓ).integrable_mul (M.flow_square n)
  unfold keeps Market.response
  rw [integral_sub (integrable_const half) a]
  simp

/-- **The growth of the response is a prize.** Orders are buys (1) or sells (-1).

1. Whoever trades in the direction of every order, starting just before the next trade, earns exactly the later growth of the response, less the cost.
2. So if nobody who knows the past earns anything at this cost, the response grows, or shrinks, by no more than the cost, over any number of trades
   and however persistent the orders are. The bound is the cost of the cheapest trader who can still act in time. -/
theorem growth_is_the_prize {n : ℕ} (signs : ∀ ω, |M.flow n ω| = 1) (ℓ : ℕ) (cost : ℝ) :
    follow M n ℓ cost = M.response n ℓ - M.response n 1 - cost ∧
      (¬ Pays P (M.known (n + 1)) (fun ω => M.price (n + ℓ) ω - M.price (n + 1) ω) cost → |M.response n ℓ - M.response n 1| ≤ cost) := by
  refine ⟨follow_eq M signs ℓ cost, fun nobody => ?_⟩
  have with_it : follow M n ℓ cost ≤ 0 := not_lt.1 fun wins => nobody ⟨M.flow n, M.flow_seen n, fun ω => (signs ω).le, wins⟩
  have against : gain P (fun ω => -M.flow n ω) (fun ω => M.price (n + ℓ) ω - M.price (n + 1) ω) cost ≤ 0 :=
    not_lt.1 fun wins => nobody ⟨fun ω => -M.flow n ω, (M.flow_seen n).neg, fun ω => by rw [abs_neg]; exact (signs ω).le, wins⟩
  have mirror : gain P (fun ω => -M.flow n ω) (fun ω => M.price (n + ℓ) ω - M.price (n + 1) ω) cost = -follow M n ℓ (-cost) := by
    unfold follow gain
    rw [← integral_neg]
    refine integral_congr_ae (.of_forall fun ω => ?_)
    simp only [abs_neg]
    ring
  rw [mirror, follow_eq M signs] at against
  rw [follow_eq M signs] at with_it
  rw [abs_le]
  constructor <;> linarith

/-- News that nobody can forecast has nothing to do with an earlier trade. -/
theorem news_apart {n k : ℕ} (later : n < k) : ∫ ω, M.news k ω * M.flow n ω ∂P = 0 := by
  have both : Integrable (M.news k * M.flow n) P := (M.news_square k).integrable_mul (M.flow_square n)
  have pull := condExp_mul_of_stronglyMeasurable_right (M.flow_known later) both ((M.news_square k).integrable one_le_two)
  calc ∫ ω, M.news k ω * M.flow n ω ∂P = ∫ ω, (P[M.news k * M.flow n | M.known k]) ω ∂P := (integral_condExp (M.known.le k)).symm
    _ = ∫ _, (0 : ℝ) ∂P := integral_congr_ae (by
        filter_upwards [pull, M.news_fair k] with ω p f
        rw [p, Pi.mul_apply, f, Pi.zero_apply, zero_mul])
    _ = 0 := integral_zero _ _

/-- The growth of the response is what the followers of the order bring less what fades, for any orders and any impact. -/
theorem growth_eq (n : ℕ) {ℓ : ℕ} (some : 1 ≤ ℓ) :
    M.response n ℓ - M.response n 1 = M.impact 1 * partners M n ℓ - faded M n ℓ := by
  have sum : ∀ k, M.response n k = ∑ j ∈ range k, ∫ ω, M.change (n + j) ω * M.flow n ω ∂P := fun k => by
    unfold Market.response
    simp only [M.price_add, sum_mul]
    exact integral_finsetSum _ fun j _ => (M.change_square _).integrable_mul (M.flow_square n)
  rw [sum, sum, ← sum_Ico_eq_sub _ some, partners, faded, mul_sum, ← sum_sub_distrib]
  refine sum_congr rfl fun j hj => ?_
  have later : n < n + j := by have := (mem_Ico.1 hj).1; omega
  have a : Integrable (fun ω => M.impact 1 * (M.flow (n + j) ω * M.flow n ω)) P :=
    ((M.flow_square _).integrable_mul (M.flow_square n)).const_mul _
  have b : Integrable (fun ω => M.givenBack (n + j) ω * M.flow n ω) P := (M.givenBack_square _).integrable_mul (M.flow_square n)
  have c : Integrable (fun ω => M.news (n + j) ω * M.flow n ω) P := (M.news_square _).integrable_mul (M.flow_square n)
  have ab : Integrable (fun ω => M.impact 1 * (M.flow (n + j) ω * M.flow n ω) - M.givenBack (n + j) ω * M.flow n ω) P := a.sub b
  have shape : ∀ ω, M.change (n + j) ω * M.flow n ω
      = M.impact 1 * (M.flow (n + j) ω * M.flow n ω) - M.givenBack (n + j) ω * M.flow n ω + M.news (n + j) ω * M.flow n ω := fun ω => by
    rw [M.change_eq]; ring
  simp only [shape]
  rw [integral_add ab c, integral_sub a b, integral_const_mul, news_apart M later, add_zero]

/-- **The fading has to follow the persistence.** `impact 1 * partners` is what the later trades on the side of trade `n` would add to the price, and
`faded` what the old trades give back meanwhile. If nobody who knows the past earns after `cost`, the two are equal up to the cost, over any number of
trades. So where orders come to repeat more, or less, the fading must change by as much, or somebody earns. -/
theorem fading_must_follow_persistence {n : ℕ} (signs : ∀ ω, |M.flow n ω| = 1) {ℓ : ℕ} (some : 1 ≤ ℓ) {cost : ℝ}
    (nobody : ¬ Pays P (M.known (n + 1)) (fun ω => M.price (n + ℓ) ω - M.price (n + 1) ω) cost) :
    |M.impact 1 * partners M n ℓ - faded M n ℓ| ≤ cost := by
  rw [← growth_eq M n some]
  exact (growth_is_the_prize M signs ℓ cost).2 nobody

/-- "Nobody earns" is possible at any cost, even at none: it holds in every balanced market, and `PropagatorResponse.lean` has one in which all
orders of a day are on one side. -/
example (balance : M.Balanced) (n k : ℕ) {cost : ℝ} (costly : 0 ≤ cost) :
    ¬ Pays P (M.known (n + 1)) (fun ω => M.price (n + (k + 1)) ω - M.price (n + 1) ω) cost := by
  rw [show n + (k + 1) = n + 1 + k by omega]
  exact M.balanced_leaves_nothing balance (n + 1) k costly

/-- **Who would notice if impact stayed.** The follower earns exactly when the later trades on the same side move the price by more than the cost of a
round trip. The waiting side loses as soon as half of the spread is less than the first move and all that follows: no cost protects it. -/
theorem who_would_notice (stays : ∀ k, 1 ≤ k → M.impact k = M.impact 1) {n : ℕ} (signs : ∀ ω, |M.flow n ω| = 1) {ℓ : ℕ} (some : 1 ≤ ℓ) :
    (∀ cost, 0 < follow M n ℓ cost ↔ cost < M.impact 1 * partners M n ℓ) ∧
      ∀ half, keeps M n ℓ half < 0 ↔ half < M.response n 1 + M.impact 1 * partners M n ℓ := by
  have none : faded M n ℓ = 0 := sum_eq_zero fun j _ => by
    have zero : ∀ ω, M.givenBack (n + j) ω = 0 := fun ω => sum_eq_zero fun i hi => by
      have := mem_range.1 hi
      rw [stays (n + j - i) (by omega), stays (n + j + 1 - i) (by omega), sub_self, zero_mul]
    simp [zero]
  have growth := growth_eq M n some
  rw [none, sub_zero] at growth
  refine ⟨fun cost => ?_, fun half => ?_⟩
  · rw [follow_eq M signs, growth, sub_pos]
  · rw [keeps_eq, ← growth]
    constructor <;> intro h <;> linarith

/-! ## Such a market exists -/

/-- A day on which a coin decides whether everybody buys or everybody sells, and every trade moves the price by one for good. -/
noncomputable def trendingDay : Market coin where
  impact _ := 1
  known := seen
  flow _ side := if side then 1 else -1
  news _ _ := 0
  flow_square _ := oneSidedDay.flow_square 0
  news_square _ := MemLp.zero'
  flow_seen n := oneSidedDay.flow_seen n
  news_seen _ := stronglyMeasurable_const
  news_fair _ := Filter.EventuallyEq.of_eq condExp_zero

theorem trendingDay_signs (n : ℕ) (side : Bool) : |trendingDay.flow n side| = 1 := by cases side <;> simp [trendingDay]

/-- Whoever goes with the first order for `ℓ` trades at a cost of 3 earns there exactly when more than four trades come. -/
example {ℓ : ℕ} (some : 1 ≤ ℓ) : 0 < follow trendingDay 0 ℓ 3 ↔ 4 < ℓ := by
  have one : ∀ j, ∫ side, trendingDay.flow (0 + j) side * trendingDay.flow 0 side ∂coin = 1 := fun j => by
    have same : (fun side => trendingDay.flow (0 + j) side * trendingDay.flow 0 side) = fun _ => 1 := by
      funext side; cases side <;> simp [trendingDay]
    rw [same, integral_const, probReal_univ, one_smul]
  have count : partners trendingDay 0 ℓ = ℓ - 1 := by
    unfold partners
    rw [sum_congr rfl fun j _ => one j]
    simp [Nat.cast_sub some]
  rw [(who_would_notice trendingDay (fun _ _ => rfl) (trendingDay_signs 0) some).1 3, count, show trendingDay.impact 1 = 1 from rfl, one_mul,
    lt_sub_iff_add_lt]
  norm_num

/-! ## The later days, June 2023 to December 2026, averages of the contracts, 100 trades after an order -/

-- measured: payers[Market = All contracts][Orders on the likelier side %]
noncomputable def likely : ℝ := 72.3906
-- measured: foreseen[Trades ahead = 1][Move after an expected order, bp]
noncomputable def expectedFirst : ℝ := 0.717875
-- measured: foreseen[Trades ahead = 1][after a surprise, bp]
noncomputable def surpriseFirst : ℝ := 0.782777
-- measured: payers[Market = All contracts][Move 100 trades after an expected order]
noncomputable def expectedLater : ℝ := 1.80994
-- measured: payers[Market = All contracts][after a surprise]
noncomputable def surpriseLater : ℝ := 1.28026
-- measured: payers[Market = All contracts][Half-spread, bp]
noncomputable def halfSpread : ℝ := 0.819195
-- measured: curve[Trades = 100][… if impact stayed]
/-- Response after 100 trades if impact stayed, as a multiple of the first: one and the `partners`. -/
noncomputable def ifStayed : ℝ := 8.89297
-- measured: follow.after_sample.estimate
noncomputable def signalGain : ℝ := 0.47916
-- measured: follow.after_sample.net.estimate
noncomputable def signalNet : ℝ := -16.3079
-- measured: payers[Market = Bitcoin][Orders on the likelier side %]
noncomputable def bitcoinLikely : ℝ := 75.4544
-- measured: payers[Market = Bitcoin][Move 100 trades after an expected order]
noncomputable def bitcoinExpected : ℝ := 0.737653
-- measured: payers[Market = Bitcoin][after a surprise]
noncomputable def bitcoinSurprise : ℝ := 0.0329596
-- measured: payers[Market = Bitcoin][Half-spread, bp]
noncomputable def bitcoinHalf : ℝ := 0.0265207
-- measured: curve_bitcoin[Trades = 100][Response]
/-- Response after 100 trades as a multiple of the first. -/
noncomputable def bitcoinGrowth : ℝ := 14.5869
-- measured: rules[Signal = Side of the next orders, Bitcoin][At mid-prices, bp]
noncomputable def bitcoinGain : ℝ := 0.521795
-- measured: rules[Signal = Side of the next orders, Bitcoin][After regular fees]
noncomputable def bitcoinNet : ℝ := -10.622

/-- The average order: expected and surprising ones in their shares. -/
noncomputable def mixed (share a b : ℝ) : ℝ := share / 100 * a + (1 - share / 100) * b

/-- The book for 10,000 dollars and two fees of a regular client: what the traded signal lost between mid-prices and the end. -/
noncomputable def clientCost : ℝ := signalGain - signalNet
noncomputable def bitcoinCost : ℝ := bitcoinGain - bitcoinNet

/-- **Our numbers.** Take any market with these averages, and follow every order for 100 trades.

1. As measured, this loses more than 0.7 basis points even for somebody who pays only the spread and no fee.
2. If impact stayed, it would bring that trader more than 4, but a regular client would still lose more than 10.
3. The waiting side loses more than 0.8 per order as it is, and would lose more than 5.7 if impact stayed.
4. In Bitcoin the response grows by more than the spread: without a fee the rule would earn more than 0.4. A regular client loses more than 10. -/
theorem our_market {n : ℕ} (signs : ∀ ω, |M.flow n ω| = 1) :
    (M.response n 1 = mixed likely expectedFirst surpriseFirst → M.response n 100 = mixed likely expectedLater surpriseLater →
      follow M n 100 (2 * halfSpread) < -0.7 ∧ keeps M n 100 halfSpread < -0.8) ∧
    ((∀ k, 1 ≤ k → M.impact k = M.impact 1) → M.response n 1 = mixed likely expectedFirst surpriseFirst → M.impact 1 = M.response n 1 →
      partners M n 100 = ifStayed - 1 →
      4 < follow M n 100 (2 * halfSpread) ∧ follow M n 100 clientCost < -10 ∧ keeps M n 100 halfSpread < -5.7) ∧
    (M.response n 100 = mixed bitcoinLikely bitcoinExpected bitcoinSurprise → M.response n 100 = bitcoinGrowth * M.response n 1 →
      0.4 < follow M n 100 (2 * bitcoinHalf) ∧ follow M n 100 bitcoinCost < -10) := by
  refine ⟨fun a b => ?_, fun stays a same more => ?_, fun a b => ?_⟩
  · rw [follow_eq M signs, keeps_eq, a, b]
    constructor <;> norm_num [mixed, likely, expectedFirst, surpriseFirst, expectedLater, surpriseLater, halfSpread]
  · have none : faded M n 100 = 0 := sum_eq_zero fun j _ => by
      have zero : ∀ ω, M.givenBack (n + j) ω = 0 := fun ω => sum_eq_zero fun i hi => by
        have := mem_range.1 hi
        rw [stays (n + j - i) (by omega), stays (n + j + 1 - i) (by omega), sub_self, zero_mul]
      simp [zero]
    have growth := growth_eq M n (ℓ := 100) (by norm_num)
    rw [none, sub_zero, same, more, a] at growth
    have total : M.response n 100 = mixed likely expectedFirst surpriseFirst * ifStayed := by linarith
    rw [follow_eq M signs, follow_eq M signs, keeps_eq, a, total]
    refine ⟨?_, ?_, ?_⟩ <;>
      norm_num [mixed, likely, expectedFirst, surpriseFirst, ifStayed, halfSpread, clientCost, signalGain, signalNet]
  · have first : M.response n 1 = mixed bitcoinLikely bitcoinExpected bitcoinSurprise / bitcoinGrowth := by
      rw [eq_div_iff (by norm_num [bitcoinGrowth]), ← a, b]; ring
    rw [follow_eq M signs, follow_eq M signs, first, a]
    constructor <;> norm_num [mixed, bitcoinLikely, bitcoinExpected, bitcoinSurprise, bitcoinGrowth, bitcoinHalf, bitcoinCost, bitcoinGain, bitcoinNet]

end PropagatorResponseOutcome
