module

public import Common
public import Mathlib.MeasureTheory.Integral.Average
public import Mathlib.Probability.Martingale.Basic

/-!
# Fil and Kristoufek (2020): what a pair that comes together really earns

The rule subtracts from the price changes of each coin their average in the formation period, divides the result by their standard deviation in that
period, adds these numbers up and compares the two sums. It opens a pair when the sums have drifted apart and closes it when they meet again, with one
dollar on each side. It is said to be neutral: whatever the market does, the gap closes and pays.

The first two theorems take a pair that has come together and say how far this is true. The third does not assume that the two coins meet again. It
splits the gap into parts that tend to close, each at its own pace, and a part that does not, and says what is left for a trader who comes late. All
returns are logarithmic and small, as in the rule itself.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Filter

namespace CryptoPairs

/-- Profit of a dollar long in the coin that fell behind and a dollar short in the other, when these are their returns. -/
def profit (behind ahead : ℝ) : ℝ := behind - ahead

/-- The two sums meet again. Here `ahead` and `behind` are the returns while the pair is open, `m` and `k` are what the coins would have gained in
that time at their average pace of the formation period, `a` and `b` are the standard deviations of their price changes, and `s` is the gap at the
opening, in units of these standard deviations. -/
def Meet (a b m k s ahead behind : ℝ) : Prop := (ahead - m) / a - (behind - k) / b = -s

/-- **A pair that has come together.** The profit before costs is the gap, turned into returns with the standard deviation of the coin that ran ahead,
less the lead that the old trends gave to that coin, plus a bet on the direction of the coin that fell behind. This bet disappears, whatever that
coin does, only if both coins are equally volatile. -/
theorem profit_when_they_meet {a b m k s ahead behind : ℝ} (ha : 0 < a) (hb : 0 < b) (meet : Meet a b m k s ahead behind) :
    profit behind ahead = a * s - (m - k) + (1 - a / b) * (behind - k) := by
  have : ahead = m + a * ((behind - k) / b - s) := by
    unfold Meet at meet
    field_simp at meet ⊢
    linarith
  rw [profit, this]
  field_simp
  ring

/-- **When is it neutral?** The gain before costs is sure, whatever the prices do, exactly when the two coins are equally volatile and the gap,
turned into returns, is wider than the difference of the old trends. Otherwise a pair can come together and earn nothing or lose, even before costs.
Two real coins hardly ever have the same standard deviation, so the sure gain is an exception and the bet is the normal case. -/
theorem sure_iff_equally_restless {a b m k s : ℝ} (ha : 0 < a) (hb : 0 < b) :
    (∀ ahead behind : ℝ, Meet a b m k s ahead behind → 0 < profit behind ahead) ↔ a = b ∧ m - k < a * s := by
  constructor
  · intro sure
    have equal : a = b := by
      by_contra unequal
      have slope : 1 - a / b ≠ 0 := by
        intro h
        apply unequal
        field_simp at h
        linarith
      -- a market move that eats the gap
      let move := -(a * s - (m - k)) / (1 - a / b)
      have meet : Meet a b m k s (m + a * (move / b - s)) (k + move) := by
        unfold Meet
        field_simp
        ring
      have gain := sure _ _ meet
      rw [profit_when_they_meet ha hb meet, add_sub_cancel_left, mul_div_cancel₀ _ slope] at gain
      linarith
    subst equal
    have meet : Meet a a m k s (m - a * s) k := by
      unfold Meet
      field_simp
      ring
    have gain := sure _ _ meet
    rw [profit] at gain
    exact ⟨rfl, by linarith⟩
  · rintro ⟨rfl, wide⟩ ahead behind meet
    rw [profit_when_they_meet ha ha meet, div_self ha.ne']
    linarith

/-- The gap between two coins, in returns, at each look at the prices: how far a dollar in the coin that ran ahead and a dollar in the other have
drifted apart. It has parts that tend to close, such as the price pressure of a trader in a hurry (which closes quickly) and a gap between two linked
coins (which closes slowly), and a part that does not, such as news about one coin. -/
structure Gap {Ω : Type*} [m : MeasurableSpace Ω] (P : Measure Ω) (Part : Type*) where
  /-- What is known at each look. -/
  known : Filtration ℕ m
  /-- The parts of the gap that tend to close. -/
  closing : Part → ℕ → Ω → ℝ
  /-- The share of each part that is still open one look later, on average. -/
  left : Part → ℝ
  /-- The part of the gap that does not close. -/
  lasting : ℕ → Ω → ℝ
  left_nonneg : ∀ i, 0 ≤ left i
  left_lt_one : ∀ i, left i < 1
  integrable : ∀ i t, Integrable (closing i t) P
  /-- **Coming back together.** Whatever is known, each closing part is expected to shrink by the same share from look to look. -/
  shrinks : ∀ i t, P[closing i (t + 1) | known t] =ᵐ[P] fun ω => left i * closing i t ω
  /-- The rest is a fair game: whatever is known, it is expected to stay as wide as it is. -/
  fair : Martingale lasting known P

namespace Gap

variable {Ω Part : Type*} [MeasurableSpace Ω] [Fintype Part] {P : Measure Ω} (G : Gap P Part)

/-- The whole gap. -/
def width (t : ℕ) (ω : Ω) : ℝ := G.lasting t ω + ∑ i, G.closing i t ω

/-- Profit after costs, with a dollar on each side, of a pair signalled at look `t`, opened `late` looks after the signal and closed `held` looks after that. -/
def net (cost : ℝ) (t late held : ℕ) (ω : Ω) : ℝ := G.width (t + late) ω - G.width (t + late + held) ω - cost

/-- What a trader who comes `late` looks after the signal can still earn on average before costs: the closing parts that are left at that moment.
`signal` holds the cases in which the rule opens a pair; it can be any rule that uses only what is known at that look. -/
noncomputable def worth (signal : Set Ω) (t late : ℕ) : ℝ := ∑ i, G.left i ^ late * ⨍ ω in signal, G.closing i t ω ∂P

omit [Fintype Part] in
theorem closing_later [IsFiniteMeasure P] {signal : Set Ω} {t : ℕ} (seen : MeasurableSet[G.known t] signal) (i : Part) (n : ℕ) :
    ⨍ ω in signal, G.closing i (t + n) ω ∂P = G.left i ^ n * ⨍ ω in signal, G.closing i t ω ∂P := by
  induction n with
  | zero => simp
  | succ n before =>
    have still : MeasurableSet[G.known (t + n)] signal := G.known.mono (Nat.le_add_right t n) _ seen
    rw [pow_succ', mul_assoc, ← before]
    simp only [setAverage_eq, smul_eq_mul]
    rw [← add_assoc, ← setIntegral_condExp (G.known.le (t + n)) (G.integrable i (t + n + 1)) still,
      setIntegral_congr_ae (G.known.le _ _ still) ((G.shrinks i (t + n)).mono fun ω h _ => h), integral_const_mul]
    ring

/-- The average gain of a trade that comes late and is closed after a time fixed in advance. The lasting part brings nothing. -/
theorem average_net [IsFiniteMeasure P] {signal : Set Ω} {t : ℕ} (seen : MeasurableSet[G.known t] signal) (happens : P signal ≠ 0)
    (cost : ℝ) (late held : ℕ) :
    ⨍ ω in signal, G.net cost t late held ω ∂P = G.worth signal t late - G.worth signal t (late + held) - cost := by
  have parts : ∀ n, ⨍ ω in signal, G.width (t + n) ω ∂P = (⨍ ω in signal, G.lasting t ω ∂P) + G.worth signal t n := fun n => by
    have same : ⨍ ω in signal, G.lasting t ω ∂P = ⨍ ω in signal, G.lasting (t + n) ω ∂P := by
      simp only [setAverage_eq, G.fair.setIntegral_eq (Nat.le_add_right t n) seen]
    have total : ∫ ω in signal, G.width (t + n) ω ∂P
        = (∫ ω in signal, G.lasting (t + n) ω ∂P) + ∑ i, ∫ ω in signal, G.closing i (t + n) ω ∂P := by
      unfold width
      rw [integral_add (G.fair.integrable _).integrableOn (integrable_finsetSum _ fun i _ => (G.integrable i _).integrableOn),
        integral_finsetSum _ fun i _ => (G.integrable i _).integrableOn]
    simp only [worth, ← G.closing_later seen]
    rw [same]
    simp only [setAverage_eq, smul_eq_mul, total, mul_add, Finset.mul_sum]
  have whole : ∀ n, Integrable (G.width n) P := fun n =>
    (G.fair.integrable _).add (integrable_finsetSum _ fun i _ => G.integrable i _)
  have split : ⨍ ω in signal, G.net cost t late held ω ∂P
      = (⨍ ω in signal, G.width (t + late) ω ∂P) - (⨍ ω in signal, G.width (t + (late + held)) ω ∂P) - ⨍ _ in signal, cost ∂P := by
    have all : ∀ n, Integrable (fun ω => G.width n ω) (P.restrict signal) := fun n => (whole n).integrableOn
    simp only [setAverage_eq, smul_eq_mul, net, add_assoc]
    rw [integral_sub (f := fun ω => G.width (t + late) ω - G.width (t + (late + held)) ω) ((all _).sub (all _)) (integrable_const _),
      integral_sub (all _) (all _)]
    ring
  rw [split, parts, parts, setAverage_const happens (measure_ne_top _ _)]
  ring

/-- With the same holding time, whoever comes later does not earn more on average. -/
theorem later_earns_no_more [IsFiniteMeasure P] {signal : Set Ω} {t : ℕ} (seen : MeasurableSet[G.known t] signal) (happens : P signal ≠ 0)
    (open_ : ∀ i, 0 ≤ ⨍ ω in signal, G.closing i t ω ∂P) (cost : ℝ) (held : ℕ) :
    Antitone fun late => ⨍ ω in signal, G.net cost t late held ω ∂P := fun a b h => by
  have shape : ∀ late, G.worth signal t late - G.worth signal t (late + held)
      = ∑ i, G.left i ^ late * ((1 - G.left i ^ held) * ⨍ ω in signal, G.closing i t ω ∂P) := fun late => by
    rw [worth, worth, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl fun i _ => by ring
  simp only [G.average_net seen happens, shape]
  refine sub_le_sub_right (Finset.sum_le_sum fun i _ => ?_) _
  have closed : 0 ≤ 1 - G.left i ^ held := sub_nonneg.2 (pow_le_one₀ (G.left_nonneg i) (G.left_lt_one i).le)
  exact mul_le_mul_of_nonneg_right (pow_le_pow_of_le_one (G.left_nonneg i) (G.left_lt_one i).le h) (mul_nonneg closed (open_ i))

end Gap

/-- **Coming back together is not enough: the trader must be in time.** Assume that on average the closing parts are open at the signal (`open_`).
Then there is a holding time that pays on average exactly when the closing parts still open when the trader arrives exceed the cost. This is true up
to one last delay, if at all, and never after it. Holding the pair for longer cannot make up for coming late, and a gap that was opened only by news
pays nobody. The holding time is fixed in advance; that a trader could wait for a lucky swing is not covered. -/
theorem only_the_early_are_paid {Ω Part : Type*} [MeasurableSpace Ω] [Fintype Part] {P : Measure Ω} [IsFiniteMeasure P] (G : Gap P Part)
    {signal : Set Ω} {t : ℕ} (seen : MeasurableSet[G.known t] signal) (happens : P signal ≠ 0)
    (open_ : ∀ i, 0 ≤ ⨍ ω in signal, G.closing i t ω ∂P) {cost : ℝ} (costly : 0 < cost) :
    (∀ late, (∃ held, 0 < ⨍ ω in signal, G.net cost t late held ω ∂P) ↔ cost < G.worth signal t late)
      ∧ ∃ last, ∀ late, (∃ held, 0 < ⨍ ω in signal, G.net cost t late held ω ∂P) ↔ late < last := by
  have fades : Tendsto (G.worth signal t) atTop (nhds 0) := by
    have := tendsto_finsetSum Finset.univ fun i _ =>
      (tendsto_pow_atTop_nhds_zero_of_lt_one (G.left_nonneg i) (G.left_lt_one i)).mul_const (⨍ ω in signal, G.closing i t ω ∂P)
    simp only [zero_mul, Finset.sum_const_zero] at this
    exact this
  have falls : Antitone (G.worth signal t) := fun a b h => Finset.sum_le_sum fun i _ =>
    mul_le_mul_of_nonneg_right (pow_le_pow_of_le_one (G.left_nonneg i) (G.left_lt_one i).le h) (open_ i)
  have some_left : ∀ n, 0 ≤ G.worth signal t n := fun n => Finset.sum_nonneg fun i _ => mul_nonneg (pow_nonneg (G.left_nonneg i) n) (open_ i)
  have pays : ∀ late, (∃ held, 0 < ⨍ ω in signal, G.net cost t late held ω ∂P) ↔ cost < G.worth signal t late := fun late => by
    simp only [G.average_net seen happens]
    constructor
    · rintro ⟨held, h⟩
      linarith [some_left (late + held)]
    · intro h
      obtain ⟨held, small⟩ := ((fades.comp (tendsto_add_atTop_nat late)).eventually (gt_mem_nhds (sub_pos.2 h))).exists
      refine ⟨held, ?_⟩
      simp only [Function.comp_apply, add_comm held late] at small
      linarith
  have over : ∃ n, G.worth signal t n ≤ cost := (fades.eventually (ge_mem_nhds costly)).exists
  classical
  refine ⟨pays, Nat.find over, fun late => ?_⟩
  rw [pays]
  constructor
  · intro h
    by_contra after
    exact absurd ((falls (not_lt.1 after)).trans (Nat.find_spec over)) (not_le.2 h)
  · intro h
    exact not_le.1 (Nat.find_min over h)

/-- The hypotheses can hold together: a gap of three units closes because the coin that ran ahead falls by three. -/
example : Meet 1 1 0 0 3 (-3) 0 ∧ profit 0 (-3) = 3 := by
  unfold Meet profit
  norm_num

/-- The hypotheses of the third theorem can hold together, and a single look can decide. A gap of three units halves at every look, and a round trip
costs two: there is a profit for whoever comes at once and none for whoever comes one look later. -/
example : ∃ G : Gap (Measure.dirac (0 : ℝ)) (Fin 1),
    (∃ held, 0 < ⨍ ω in Set.univ, G.net 2 0 0 held ω ∂(Measure.dirac 0))
      ∧ ¬ ∃ held, 0 < ⨍ ω in Set.univ, G.net 2 0 1 held ω ∂(Measure.dirac 0) := by
  let G : Gap (Measure.dirac (0 : ℝ)) (Fin 1) :=
    { known := ⊤
      closing := fun _ t _ => 3 * (1 / 2) ^ t
      left := fun _ => 1 / 2
      lasting := fun _ _ => 0
      left_nonneg := fun _ => by norm_num
      left_lt_one := fun _ => by norm_num
      integrable := fun _ _ => integrable_const _
      shrinks := fun _ t => by
        rw [condExp_const (Filtration.le _ _)]
        exact Eventually.of_forall fun _ => by simp only [pow_succ]; ring
      fair := martingale_const _ _ 0 }
  have pays := (only_the_early_are_paid G (signal := Set.univ) (t := 0) MeasurableSet.univ (by simp)
    (fun _ => by simp [G]) (cost := 2) (by norm_num)).1
  refine ⟨G, (pays 0).2 ?_, fun h => absurd ((pays 1).1 h) ?_⟩ <;> norm_num [Gap.worth, G]

end CryptoPairs
