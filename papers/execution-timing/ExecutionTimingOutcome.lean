module

public import Common
public import ExecutionTiming

/-!
# Who gains from a weak forecast? Somebody who gives up nothing by acting on it

The rule of Stoikov and Waeber saved money for a client who has to send a market order within a minute, took money from a client who waits
with a limit order first, and would ruin a trader who need not trade at all. The forecast is the same. What differs is the *hurdle*: what
its user gives up by acting on it.

1. `the_hurdle_decides`: for any price, any rule and any alternative, acting pays exactly when the foreseen fall is larger than the hurdle: the cost
   of the order plus what the alternative brings above the mid-price at the end.
2. `the_client_gains_first`: if a round trip costs something and the fills given up are worth at least a market order at the end, a rule that helps
   one of the others helps the client whose alternative is a market order later too.
3. `waiting_gives_up`: for a client who waits with a limit order, every fill that the rule gives up costs the difference of the two fees as well.
4. `what_we_measured`: our numbers in these conditions.

The seller is described; for a buyer everything is mirrored. All amounts are in basis points of the price at the start of the minute, and a fee is the
same amount for every order (that a fee of 5.5 is taken from a price 10 basis points higher or lower changes it by less than 0.01).
-/

@[expose] public section

open MeasureTheory Finset ExecutionTiming

namespace ExecutionTimingOutcome

variable {Ω : Type*} {m : MeasurableSpace Ω} {P : Measure Ω} {F : Filtration ℕ m} {N : ℕ} {S sell : ℕ → Ω → ℝ}

/-- What a market order brings that comes at the step of the rule `τ`: the mid-price, less what the book takes there, less the fee. -/
def act (S sell : ℕ → Ω → ℝ) (taker : ℝ) (τ : Rule F N) (ω : Ω) : ℝ := at_ S τ ω - at_ sell τ ω - taker

/-- What the market order at the last step brings: the alternative of the client who has to trade and uses market orders only. -/
def later (S sell : ℕ → Ω → ℝ) (N : ℕ) (taker : ℝ) (ω : Ω) : ℝ := S N ω - sell N ω - taker

/-- The alternative of a trader who need not trade is to do nothing. Whoever sells must then buy back, here at the last step, so doing nothing is
worth what that costs: the mid-price, what the book takes from a buyer, and the fee. -/
def idle (S : ℕ → Ω → ℝ) (buy : Ω → ℝ) (N : ℕ) (taker : ℝ) (ω : Ω) : ℝ := S N ω + buy ω + taker

/-- What the user of the rule gives up: the cost of the order, and what the alternative brings above the mid-price at the end. -/
def hurdle (S sell : ℕ → Ω → ℝ) (taker : ℝ) (instead : Ω → ℝ) (τ : Rule F N) (ω : Ω) : ℝ := at_ sell τ ω + taker + (instead ω - S N ω)

/-- The average fall of the mid-price that is foreseen, step by step, after the order. -/
noncomputable def foreseenFall (P : Measure Ω) (S : ℕ → Ω → ℝ) (τ : Rule F N) : ℝ :=
  -∫ ω, ∑ k ∈ range N, {ω | τ.step ω ≤ k}.indicator (foreseen P F S k) ω ∂P

/-- **The hurdle decides.** `instead` is whatever the user would have had without the signal. On average, acting on it brings the foreseen fall less
the hurdle, so it pays exactly when the fall is larger, and never if nothing is foreseen and the hurdle is not negative. The hurdle is
(a) for a client who sends a market order later: only what the book takes *in addition* at the moment of the rule, whatever the fee;
(b) for a trader who need not trade: both costs of the book and both fees. -/
theorem the_hurdle_decides [IsProbabilityMeasure P] {instead buy : Ω → ℝ} (fine : ∀ k, Integrable (S k) P) (sells : ∀ k, Integrable (sell k) P)
    (known : Integrable instead P) (taker : ℝ) (τ : Rule F N) :
    ∫ ω, (act S sell taker τ ω - instead ω) ∂P = foreseenFall P S τ - ∫ ω, hurdle S sell taker instead τ ω ∂P
      ∧ (0 < ∫ ω, (act S sell taker τ ω - instead ω) ∂P ↔ ∫ ω, hurdle S sell taker instead τ ω ∂P < foreseenFall P S τ)
      ∧ (∀ ω, hurdle S sell taker (later S sell N taker) τ ω = at_ sell τ ω - sell N ω)
      ∧ (∀ ω, hurdle S sell taker (idle S buy N taker) τ ω = at_ sell τ ω + buy ω + 2 * taker) := by
  have p := at_integrable fine τ
  have c := at_integrable sells τ
  have h : Integrable (hurdle S sell taker instead τ) P := (c.add (integrable_const taker)).add (known.sub (fine N))
  have total : ∫ ω, (act S sell taker τ ω - instead ω) ∂P = foreseenFall P S τ - ∫ ω, hurdle S sell taker instead τ ω ∂P := by
    rw [foreseenFall, ← saving_eq fine τ, ← integral_sub (f := fun ω => at_ S τ ω - S N ω) (p.sub (fine N)) h]
    exact integral_congr_ae (.of_forall fun ω => by simp only [act, hurdle]; ring)
  refine ⟨total, by rw [total, sub_pos], fun ω => ?_, fun ω => ?_⟩
  · simp only [hurdle, later]; ring
  · simp only [hurdle, idle]; ring

/-! ## The client who waits first -/

/-- The rule for a client with a limit order in the book: it acts only while the order is not filled. `fill` is the step at which the limit
order would be filled (after `N`: never), and nobody knows it before. On a filled order there is nothing left to do, which is written as step `N`. -/
def unlessFilled (σ : Rule F N) (fill : Ω → ℕ) (seen : ∀ k, MeasurableSet[F k] {ω | fill ω ≤ k}) : Rule F N where
  step ω := if fill ω ≤ σ.step ω then N else σ.step ω
  in_time ω := by split_ifs; exacts [le_rfl, σ.in_time ω]
  known k := by
    by_cases h : N ≤ k
    · convert MeasurableSet.univ using 1
      ext ω
      have := σ.in_time ω
      simp only [Set.mem_ofPred_eq, Set.mem_univ, iff_true]
      split_ifs <;> omega
    · have shape : {ω | (if fill ω ≤ σ.step ω then N else σ.step ω) ≤ k}
          = ⋃ j ∈ Finset.range (k + 1), ({ω | σ.step ω ≤ j} ∩ {ω | fill ω ≤ j}ᶜ) := by
        ext ω
        simp only [Set.mem_ofPred_eq, Set.mem_iUnion, Finset.mem_range, Set.mem_inter_iff, Set.mem_compl_iff, exists_prop]
        constructor
        · intro in_time
          split_ifs at in_time with filled
          · omega
          · exact ⟨σ.step ω, by omega, le_rfl, filled⟩
        · rintro ⟨j, small, before, open_⟩
          rw [ite_eq_right (by omega)]
          omega
      rw [shape]
      exact Finset.measurableSet_biUnion _ fun j hj =>
        F.mono (Nat.lt_succ_iff.mp (Finset.mem_range.mp hj)) _ ((σ.known j).inter (seen j).compl)

/-- The fills that the rule gives up: the order was still open when the rule acted, and would have been filled before the end. -/
def lost (σ : Rule F N) (fill : Ω → ℕ) : Set Ω := {ω | σ.step ω < fill ω ∧ fill ω ≤ N}

/-- Waiting alone: the limit price less the maker's fee if the order is filled in time, otherwise the market order at the end. -/
noncomputable def waiting (S sell : ℕ → Ω → ℝ) (N : ℕ) (taker maker : ℝ) (limit : Ω → ℝ) (fill : Ω → ℕ) (ω : Ω) : ℝ :=
  if fill ω ≤ N then limit ω - maker else later S sell N taker ω

/-- Waiting with the rule: the same, but as soon as the rule says so the order still open is withdrawn and sent to the market. -/
noncomputable def waitingWithRule (S sell : ℕ → Ω → ℝ) (taker maker : ℝ) (limit : Ω → ℝ) (fill : Ω → ℕ) (σ : Rule F N) (ω : Ω) : ℝ :=
  if fill ω ≤ σ.step ω then limit ω - maker else act S sell taker σ ω

/-- What a fill brings more than the market order at the end. -/
def worth (S sell : ℕ → Ω → ℝ) (N : ℕ) (taker maker : ℝ) (limit : Ω → ℝ) (ω : Ω) : ℝ := limit ω - maker - later S sell N taker ω

theorem lost_measurable (σ : Rule F N) {fill : Ω → ℕ} (seen : ∀ k, MeasurableSet[F k] {ω | fill ω ≤ k}) : MeasurableSet (lost σ fill) := by
  have shape : lost σ fill = (⋃ j ∈ Finset.range N, ({ω | σ.step ω ≤ j} ∩ {ω | fill ω ≤ j}ᶜ)) ∩ {ω | fill ω ≤ N} := by
    ext ω
    simp only [lost, Set.mem_ofPred_eq, Set.mem_iUnion, Finset.mem_range, Set.mem_inter_iff, Set.mem_compl_iff, exists_prop]
    constructor
    · rintro ⟨before, filled⟩
      exact ⟨⟨σ.step ω, by omega, le_rfl, by omega⟩, filled⟩
    · rintro ⟨⟨j, _, before, open_⟩, filled⟩
      exact ⟨by omega, filled⟩
  rw [shape]
  exact (Finset.measurableSet_biUnion _ fun j _ => (F.le j _ (σ.known j)).inter (F.le j _ (seen j)).compl).inter (F.le N _ (seen N))

/-- In every single case: the rule adds to waiting what it brings to a client without a limit order, less the worth of a fill that it gives up. -/
theorem adds (σ : Rule F N) {fill : Ω → ℕ} (seen : ∀ k, MeasurableSet[F k] {ω | fill ω ≤ k}) (taker maker : ℝ) (limit : Ω → ℝ) (ω : Ω) :
    waitingWithRule S sell taker maker limit fill σ ω - waiting S sell N taker maker limit fill ω
      = act S sell taker (unlessFilled σ fill seen) ω - later S sell N taker ω
        - (lost σ fill).indicator (worth S sell N taker maker limit) ω := by
  have := σ.in_time ω
  by_cases early : fill ω ≤ σ.step ω
  · have no : ω ∉ lost σ fill := fun h => by have := h.1; omega
    have whole : fill ω ≤ N := by omega
    simp [waitingWithRule, waiting, early, whole, no, act, later, at_, unlessFilled]
  · by_cases whole : fill ω ≤ N
    · have yes : ω ∈ lost σ fill := ⟨by omega, whole⟩
      simp [waitingWithRule, waiting, early, whole, yes, act, at_, unlessFilled, worth]
    · have no : ω ∉ lost σ fill := fun h => whole h.2
      simp [waitingWithRule, waiting, early, whole, no, act, at_, unlessFilled]

/-- **The client with market orders gains first.** (a) If a round trip has a cost, acting brings a trader who need not trade less than it brings
this client. (b) If the fills that the rule gives up were on average worth at least a market order at the end, it adds less to waiting than it brings
to this client, who uses the rule only in the cases in which the limit order would still be open (`unlessFilled`). So a rule that is of use to either
of the others is of use to this client: the same rule in (a), the one with that addition in (b). The converse fails: see the example at the end. -/
theorem the_client_gains_first [IsProbabilityMeasure P] {buy limit : Ω → ℝ} {fill : Ω → ℕ} {taker maker : ℝ} (fine : ∀ k, Integrable (S k) P)
    (sells : ∀ k, Integrable (sell k) P) (buys : Integrable buy P) (offered : Integrable limit P)
    (seen : ∀ k, MeasurableSet[F k] {ω | fill ω ≤ k}) (costly : 0 ≤ ∫ ω, sell N ω ∂P + ∫ ω, buy ω ∂P + 2 * taker) (σ : Rule F N)
    (worthy : 0 ≤ ∫ ω in lost σ fill, worth S sell N taker maker limit ω ∂P) :
    (∫ ω, (act S sell taker σ ω - idle S buy N taker ω) ∂P ≤ ∫ ω, (act S sell taker σ ω - later S sell N taker ω) ∂P) ∧
    ∫ ω, (waitingWithRule S sell taker maker limit fill σ ω - waiting S sell N taker maker limit fill ω) ∂P
      ≤ ∫ ω, (act S sell taker (unlessFilled σ fill seen) ω - later S sell N taker ω) ∂P := by
  have acts : ∀ τ : Rule F N, Integrable (act S sell taker τ) P := fun τ =>
    ((at_integrable fine τ).sub (at_integrable sells τ)).sub (integrable_const _)
  have last : Integrable (later S sell N taker) P := ((fine N).sub (sells N)).sub (integrable_const _)
  have still : Integrable (idle S buy N taker) P := ((fine N).add buys).add (integrable_const _)
  have value : Integrable (worth S sell N taker maker limit) P := (offered.sub (integrable_const _)).sub last
  constructor
  · have gap : ∫ ω, (idle S buy N taker ω - later S sell N taker ω) ∂P = ∫ ω, sell N ω ∂P + ∫ ω, buy ω ∂P + 2 * taker := by
      have shape : (fun ω => idle S buy N taker ω - later S sell N taker ω) = fun ω => (sell N ω + buy ω) + 2 * taker := by
        funext ω; simp only [idle, later]; ring
      rw [shape, integral_add (f := fun ω => sell N ω + buy ω) ((sells N).add buys) (integrable_const _), integral_add (sells N) buys]
      simp
    rw [integral_sub still last] at gap
    rw [integral_sub (acts σ) still, integral_sub (acts σ) last]
    linarith
  · have set := lost_measurable σ seen
    simp only [adds σ seen]
    rw [integral_sub (f := fun ω => act S sell taker (unlessFilled σ fill seen) ω - later S sell N taker ω) ((acts _).sub last)
      (value.indicator set), integral_indicator set]
    linarith

/-- **Every fill given up costs the difference of the fees as well.** What the rule adds to waiting is what it would add without any fee, less the
taker's fee above the maker's times the share of orders whose fill is given up; that share is what the rule takes from the chance of a fill. So if the
rule adds nothing before fees, it helps under no fee table in which a market order costs at least as much as a filled limit order. -/
theorem waiting_gives_up [IsProbabilityMeasure P] {limit : Ω → ℝ} {fill : Ω → ℕ} (fine : ∀ k, Integrable (S k) P)
    (sells : ∀ k, Integrable (sell k) P) (offered : Integrable limit P) (seen : ∀ k, MeasurableSet[F k] {ω | fill ω ≤ k}) (σ : Rule F N)
    (taker maker : ℝ) :
    let adds := fun taker maker => ∫ ω, (waitingWithRule S sell taker maker limit fill σ ω - waiting S sell N taker maker limit fill ω) ∂P
    adds taker maker = adds 0 0 - (taker - maker) * P.real (lost σ fill)
      ∧ P.real (lost σ fill) = P.real {ω | fill ω ≤ N} - P.real {ω | fill ω ≤ σ.step ω}
      ∧ (adds 0 0 ≤ 0 → maker ≤ taker → adds taker maker ≤ 0) := by
  intro adds'
  have set := lost_measurable σ seen
  have acts : ∀ τ : Rule F N, ∀ fee, Integrable (act S sell fee τ) P := fun τ fee =>
    ((at_integrable fine τ).sub (at_integrable sells τ)).sub (integrable_const _)
  have last : ∀ fee, Integrable (later S sell N fee) P := fun fee => ((fine N).sub (sells N)).sub (integrable_const _)
  have value : Integrable (worth S sell N 0 0 limit) P := (offered.sub (integrable_const _)).sub (last 0)
  have shape : ∀ ω, waitingWithRule S sell taker maker limit fill σ ω - waiting S sell N taker maker limit fill ω
      = (waitingWithRule S sell 0 0 limit fill σ ω - waiting S sell N 0 0 limit fill ω)
        - (lost σ fill).indicator (fun _ => taker - maker) ω := by
    intro ω
    rw [adds σ seen, adds σ seen]
    by_cases h : ω ∈ lost σ fill
    · simp [h, act, later, worth]; ring
    · simp [h, act, later]
  have free : Integrable (fun ω => waitingWithRule S sell 0 0 limit fill σ ω - waiting S sell N 0 0 limit fill ω) P := by
    simp only [adds σ seen]
    exact ((acts _ 0).sub (last 0)).sub (value.indicator set)
  have total : adds' taker maker = adds' 0 0 - (taker - maker) * P.real (lost σ fill) := by
    simp only [adds', shape]
    rw [integral_sub free ((integrable_const _).indicator set), integral_indicator_const _ set, smul_eq_mul, mul_comm]
  refine ⟨total, ?_, fun nothing dearer => ?_⟩
  · have inside : {ω | fill ω ≤ σ.step ω} ⊆ {ω | fill ω ≤ N} := fun ω h => le_trans h (σ.in_time ω)
    have rest : lost σ fill = {ω | fill ω ≤ N} \ {ω | fill ω ≤ σ.step ω} := by
      ext ω; simp only [lost, Set.mem_ofPred_eq, Set.mem_sdiff, not_le]; exact and_comm
    have whole : MeasurableSet {ω | fill ω ≤ N} := F.le N _ (seen N)
    have early : MeasurableSet {ω | fill ω ≤ σ.step ω} := by
      have : {ω | fill ω ≤ σ.step ω} = {ω | fill ω ≤ N} \ lost σ fill := by
        rw [rest, Set.sdiff_sdiff_cancel_left inside]
      rw [this]; exact whole.diff set
    rw [rest, measureReal_sdiff inside early]
  · rw [total]
    have := mul_nonneg (sub_nonneg.mpr dearer) (measureReal_nonneg (μ := P) (s := lost σ fill))
    linarith

/-! ## What we measured -/

-- measured: must_trade.after_sample.estimate
/-- What the rule saves the client at the best price, 0.1 second late: the foreseen fall and the change of the spread. -/
noncomputable def atBestPrice : ℝ := 0.90191
-- measured: must_trade.after_sample.net.estimate
/-- The same for 10,000 dollars that walk through the book, after fees. -/
noncomputable def saved : ℝ := 0.31294
-- measured: delay[Delay, s = 0.1][At mid-prices]
/-- What a trader who need not trade gains at mid-prices in the minute after a strong imbalance. -/
noncomputable def idleGain : ℝ := 1.47519
-- measured: delay[Delay, s = 0.1][Through the book]
/-- What the book takes from their round trip of 10,000 dollars. -/
noncomputable def idleBook : ℝ := 11.3078
-- measured: waiting[Place in the queue = back][… before fees, bp]
/-- What the rule adds to waiting at the end of the queue, before fees. -/
noncomputable def addedFree : ℝ := -0.442083
-- measured: waiting[Place in the queue = back][Filled, waiting %]
noncomputable def filledWaiting : ℝ := 67.2712
-- measured: waiting[Place in the queue = back][Filled, with the rule %]
noncomputable def filledWithRule : ℝ := 40.662

/-- By how much a filled limit order would have to be dearer than a market order, in fees, before the rule helps a client who waits. -/
noncomputable def breakEven : ℝ := -addedFree / ((filledWaiting - filledWithRule) / 100)

/-- **The three users in our numbers.** (a) The client with market orders meets a deeper book that takes back between 65% and 66% of the saving, and
keeps the rest. (b) Take any market in which the rule adds to waiting before fees, and takes from the chance of a fill, what we measured at the end of
the queue. Then it helps the waiting client exactly if a filled limit order pays a fee at least 1.66 basis points *above* that of a
market order, so under no fee table where market orders are the dearer ones. (c) For a trader who need not trade the book alone takes more than
seven times the gain, before any fee. -/
theorem what_we_measured :
    (0 < saved ∧ 0.65 * atBestPrice < atBestPrice - saved ∧ atBestPrice - saved < 0.66 * atBestPrice) ∧ 7 * idleGain < idleBook ∧
    (1.66 < breakEven ∧ breakEven < 1.67) ∧
    ∀ {Ω : Type} {m : MeasurableSpace Ω} {P : Measure Ω} [IsProbabilityMeasure P] {F : Filtration ℕ m} {N : ℕ} {S sell : ℕ → Ω → ℝ}
      {limit : Ω → ℝ} {fill : Ω → ℕ} (σ : Rule F N), (∀ k, Integrable (S k) P) → (∀ k, Integrable (sell k) P) → Integrable limit P
      → (∀ k, MeasurableSet[F k] {ω | fill ω ≤ k})
      → ∫ ω, (waitingWithRule S sell 0 0 limit fill σ ω - waiting S sell N 0 0 limit fill ω) ∂P = addedFree
      → P.real {ω | fill ω ≤ N} = filledWaiting / 100 → P.real {ω | fill ω ≤ σ.step ω} = filledWithRule / 100
      → ∀ taker maker : ℝ,
        0 < ∫ ω, (waitingWithRule S sell taker maker limit fill σ ω - waiting S sell N taker maker limit fill ω) ∂P
          ↔ breakEven < maker - taker := by
  refine ⟨⟨by norm_num [saved], by norm_num [saved, atBestPrice], by norm_num [saved, atBestPrice]⟩, by norm_num [idleGain, idleBook],
    ⟨by norm_num [breakEven, addedFree, filledWaiting, filledWithRule], by norm_num [breakEven, addedFree, filledWaiting, filledWithRule]⟩, ?_⟩
  intro Ω m P _ F N S sell limit fill σ fine sells offered seen free all rule taker maker
  obtain ⟨total, share, -⟩ := waiting_gives_up fine sells offered seen σ taker maker
  simp only at total
  rw [total, free, share, all, rule, breakEven, div_lt_iff₀ (by norm_num [filledWaiting, filledWithRule])]
  constructor <;> intro h <;> linarith

/-- The hypotheses can hold together, and the first user can be the only one who gains: a price that falls by 1 for certain, a book that takes 1/2
from every market order, a taker's fee of 1/2, none for makers, and a limit order 1/2 above the first price that is filled at the last step. The client
who has to trade gains 1 by selling at once, the one who waits loses 3/2, the trader who need not trade loses 1. -/
example : ∃ (F : Filtration ℕ (inferInstance : MeasurableSpace Unit)) (σ : Rule F 1),
    let P : Measure Unit := Measure.dirac ()
    let S : ℕ → Unit → ℝ := fun k _ => if k = 0 then 1 else 0
    let half : ℕ → Unit → ℝ := fun _ _ => 1 / 2
    let limit : Unit → ℝ := fun _ => 3 / 2
    (∀ k, MeasurableSet[F k] {ω : Unit | (fun _ => 1) ω ≤ k}) ∧ 0 ≤ ∫ ω in lost σ (fun _ => 1), worth S half 1 (1 / 2) 0 limit ω ∂P
      ∧ ∫ ω, (act S half (1 / 2) σ ω - later S half 1 (1 / 2) ω) ∂P = 1
      ∧ ∫ ω, (waitingWithRule S half (1 / 2) 0 limit (fun _ => 1) σ ω - waiting S half 1 (1 / 2) 0 limit (fun _ => 1) ω) ∂P = -(3 / 2)
      ∧ ∫ ω, (act S half (1 / 2) σ ω - idle S (half 1) 1 (1 / 2) ω) ∂P = -1 := by
  refine ⟨⊤, ⟨fun _ => 0, fun _ => Nat.zero_le _, fun _ => trivial⟩, fun _ => trivial, ?_, ?_, ?_, ?_⟩
  · exact integral_nonneg fun ω => by norm_num [worth, later]
  · norm_num [act, later, at_]
  · norm_num [waitingWithRule, waiting, act, at_]
  · norm_num [act, idle, at_]

end ExecutionTimingOutcome
