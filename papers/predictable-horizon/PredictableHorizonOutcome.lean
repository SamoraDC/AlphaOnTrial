module

public import PredictableHorizon

/-!
# Lucchese, Pakkanen and Veraart (2024) after the opening: the book sees the next move, but too little of it

The book still foresees a part of the next move. An order at the market pays the book and two fees for it. How large would that part have to be?

* `share_needed` holds for every rule and every shape of the forecast: whoever trades the same amount in a share `q` of all moments can only gain if the part that is
  foreseen, times the average squared move, is larger than `q` times the squared cost.
* `better_forecast_pays_iff` asks the same for one rule whose gain is known: a forecast of the same shape pays exactly when its share is larger than
  the present share times the square of the ratio of cost to gain.

With the measured numbers the first theorem asks for moves that are hardly ever seen in ten seconds, and the second for more than the whole move.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory PredictableHorizon

namespace PredictableHorizonOutcome

variable {Ω : Type*} {book all : MeasurableSpace Ω} {P : Measure Ω} [IsProbabilityMeasure P]

/-- **What a taker needs.** `position` is decided from the book and is at most one unit, long or short; on average it uses at least the share `q` of
that unit, for example because it trades the whole unit in a tenth of all moments. If it earns anything after its costs, then `q` times the squared cost is
below the squared move that the book foresees: the share foreseen times the average squared move of `n` steps. Nothing is assumed about the shape of the forecast. -/
theorem share_needed (M : Price book P) {cost q : ℝ} (costly : 0 < cost) {position : Ω → ℝ} (measurable : StronglyMeasurable[book] position)
    (limited : ∀ ω, |position ω| ≤ 1) (often : q ≤ ∫ ω, |position ω| ∂P) {n : ℕ} (some_steps : 0 < n) (moves : 0 < M.v)
    (pays : 0 < M.profit cost position n) : q * cost ^ 2 < M.foreseen n * (n * M.v) := by
  have mem : MemLp position 2 P := .of_bound (measurable.mono M.below).aestronglyMeasurable 1 (.of_forall limited)
  have size : Integrable (fun ω => |position ω|) P := (mem.integrable one_le_two).abs
  have pm : Integrable (fun ω => position ω * M.move n ω) P := mem.integrable_mul (M.move_mem n)
  have pk : Integrable (fun ω => position ω * M.known n ω) P := mem.integrable_mul (M.known_mem n)
  have kk : Integrable (fun ω => M.known n ω ^ 2) P := (M.known_mem n).integrable_sq
  -- the share foreseen times the squared move is the average square of the known part
  have seen : M.foreseen n * (n * M.v) = ∫ ω, M.known n ω ^ 2 ∂P := by
    have positive : (0 : ℝ) < n * M.v := mul_pos (Nat.cast_pos.2 some_steps) moves
    have split : ∫ ω, M.gain n ω ∂P = (n * M.v) - ∫ ω, (M.move n ω - M.known n ω) ^ 2 ∂P := by
      rw [← M.move_size n]
      exact integral_sub (M.move_mem n).integrable_sq ((M.move_mem n).sub (M.known_mem n)).integrable_sq
    rw [Price.foreseen, M.move_size, ← M.average_gain, split]
    field_simp
  rw [Price.profit, integral_sub pm (size.const_mul cost), integral_const_mul, M.meets_the_known measurable mem n] at pays
  -- in each state of the book, 2 · cost · position · known is at most cost² · |position| + known²
  have bound : 2 * cost * ∫ ω, position ω * M.known n ω ∂P ≤ cost ^ 2 * (∫ ω, |position ω| ∂P) + ∫ ω, M.known n ω ^ 2 ∂P := by
    rw [← integral_const_mul, ← integral_const_mul, ← integral_add (size.const_mul _) kk]
    refine integral_mono (pk.const_mul _) ((size.const_mul _).add kk) fun ω => ?_
    have small : position ω ^ 2 ≤ |position ω| := by
      rw [← sq_abs]; nlinarith [abs_nonneg (position ω), limited ω]
    change 2 * cost * (position ω * M.known n ω) ≤ cost ^ 2 * |position ω| + M.known n ω ^ 2
    nlinarith [sq_nonneg (cost * position ω - M.known n ω), mul_le_mul_of_nonneg_left small (sq_nonneg cost)]
  rw [seen]
  nlinarith [mul_le_mul_of_nonneg_left often (sq_nonneg cost), mul_pos costly pays]

/-- Average gain of a round trip at mid-prices after the strongest forecasts, when the forecast keeps its shape: it grows with the typical move
`vol` of the horizon and with the root of the share that is foreseen. `strength` says how far the chosen forecasts lie above a typical one. -/
noncomputable def tripGain (strength vol share : ℝ) : ℝ := strength * vol * √share

/-- **How much better must it be?** If the share `now` brings the gain `gain`, another share pays for the round trip exactly when it is larger than
`now` times the square of the ratio of cost to gain. Twenty times the gain needs four hundred times the share. -/
theorem better_forecast_pays_iff {strength vol now gain cost share : ℝ} (seen : 0 < now) (earns : 0 < gain) (costly : 0 < cost)
    (measured : tripGain strength vol now = gain) : cost < tripGain strength vol share ↔ now * (cost / gain) ^ 2 < share := by
  have root : 0 < √now := Real.sqrt_pos.2 seen
  have scale : strength * vol = gain / √now := by rw [eq_div_iff root.ne']; exact measured
  rw [tripGain, scale, div_mul_eq_mul_div, lt_div_iff₀ root, mul_comm gain, ← div_lt_iff₀ earns,
    Real.lt_sqrt (by positivity), div_pow, mul_pow, Real.sq_sqrt seen.le, div_pow]
  rw [show cost ^ 2 * now / gain ^ 2 = now * (cost ^ 2 / gain ^ 2) by ring]

-- measured: curve[Seconds = 10][All predictors %]
/-- Share of the squared moves of the next ten seconds that the book foresees, average contract and day, in percent. -/
noncomputable def foreseenPercent : ℝ := 3.52183
-- measured: taker.after_sample.estimate
/-- Gain of a round trip at mid-prices, a tenth of a second late, after the strongest forecasts; basis points. -/
noncomputable def gain : ℝ := 1.03188
-- measured: taker.after_sample.net.estimate
/-- The same after the book and two fees. -/
noncomputable def net : ℝ := -21.8327
-- measured: limits[Contract = BTCUSDT][of 10 s %]
/-- The same three for Bitcoin, the cheapest contract. -/
noncomputable def bitcoinPercent : ℝ := 3.85684
-- measured: contracts[Contract = BTCUSDT][Move after a forecast, bp]
noncomputable def bitcoinGain : ℝ := 0.688702
-- measured: contracts[Contract = BTCUSDT][After regular fees, bp]
noncomputable def bitcoinNet : ℝ := -10.6126

/-- What lies between the gain and the result: the way through the book and two fees. For Bitcoin also what the first tenth of a second takes. -/
noncomputable def cost : ℝ := gain - net
noncomputable def bitcoinCost : ℝ := bitcoinGain - bitcoinNet

/-- **What would have to be true.** Where the book foresees the measured share of ten seconds and a round trip costs the measured cost, a rule that trades
the same amount in at least a tenth of all moments can only gain if the typical move of ten seconds is above 38 basis points. -/
theorem move_needed (M : Price book P) {position : Ω → ℝ} (measurable : StronglyMeasurable[book] position) (limited : ∀ ω, |position ω| ≤ 1)
    (often : 1 / 10 ≤ ∫ ω, |position ω| ∂P) {n : ℕ} (some_steps : 0 < n) (moves : 0 < M.v) (seen : M.foreseen n = foreseenPercent / 100)
    (pays : 0 < M.profit cost position n) : 38 ^ 2 < n * M.v := by
  have needed := share_needed M (by norm_num [cost, gain, net]) measurable limited often some_steps moves pays
  rw [seen] at needed
  norm_num [cost, gain, net, foreseenPercent] at needed
  linarith

/-- **No forecast of this shape is enough.** The measured gain, scaled up to a book that foresees the whole move, stays below 6 basis points, and the
round trip costs more than 22. For Bitcoin it is below 4 against more than 11. -/
theorem even_the_whole_move_is_too_small {strength vol share : ℝ} (whole : share ≤ 1) :
    (tripGain strength vol (foreseenPercent / 100) = gain → tripGain strength vol share < 6 ∧ 22 < cost) ∧
      (tripGain strength vol (bitcoinPercent / 100) = bitcoinGain → tripGain strength vol share < 4 ∧ 11 < bitcoinCost) := by
  have key {percent g top : ℝ} (seen : 0 < percent / 100) (earns : 0 < g) (goal : 0 < top) (enough : 1 ≤ percent / 100 * (top * (999 / 1000) / g) ^ 2)
      (measured : tripGain strength vol (percent / 100) = g) : tripGain strength vol share < top := by
    have := (better_forecast_pays_iff (share := share) seen earns (show 0 < top * (999 / 1000) by linarith) measured).not.2 (by linarith)
    linarith
  constructor <;> intro measured
  · exact ⟨key (by norm_num [foreseenPercent]) (by norm_num [gain]) (by norm_num) (by norm_num [foreseenPercent, gain]) measured,
      by norm_num [cost, gain, net]⟩
  · exact ⟨key (by norm_num [bitcoinPercent]) (by norm_num [bitcoinGain]) (by norm_num) (by norm_num [bitcoinPercent, bitcoinGain]) measured,
      by norm_num [bitcoinCost, bitcoinGain, bitcoinNet]⟩

end PredictableHorizonOutcome
