module

public import Common
public import Mathlib.Probability.Process.Filtration
public import Mathlib.Probability.Notation
public import Mathlib.MeasureTheory.Function.ConditionalExpectation.Real
public import Mathlib.Probability.ConditionalExpectation
public import Mathlib.Probability.Independence.Basic

/-!
# Stoikov and Waeber (2016): what is the right moment of an order worth?

A client has to sell one lot within `N` steps. A schedule sells at the last step. A rule looks at the book and may sell earlier.

1. `saving_is_the_forecast`: whatever the rule and the price, the average saving is the fall of the price that was foreseen, step by step, after
   the order arrived. An order that comes `L` steps late loses what was foreseen for these steps. Without a forecast no rule saves anything.
2. `the_rule_is_best`: the authors minimise the *imbalance* at the sale, not the price. That is right when price plus `β` times imbalance is a
   fair game and the imbalance alone tells its own future. Then their dynamic program saves the most of all rules, also when every order
   needs `L` steps to arrive, and a slower order never saves more.
3. `who_can_use_the_forecast`: a client who has to trade gains when the forecast exceeds the *additional* cost of the book at that moment, whatever
   the fee. A trader who does not have to trade needs a forecast above both half-spreads and both fees.
-/

@[expose] public section

open MeasureTheory Finset
open scoped ProbabilityTheory
open ProbabilityTheory (Indep indepFun_prod)

namespace ExecutionTiming

variable {Ω : Type*} {m : MeasurableSpace Ω}

/-- A rule for the moment of an order: a step not after `N`, chosen with what is known at that step and nothing later. -/
structure Rule (F : Filtration ℕ m) (N : ℕ) where
  step : Ω → ℕ
  in_time : ∀ ω, step ω ≤ N
  known : ∀ k, MeasurableSet[F k] {ω | step ω ≤ k}

/-- The same rule when every order arrives `L` steps after the decision. At step `N` the client trades in any case. -/
def Rule.late {F : Filtration ℕ m} {N : ℕ} (σ : Rule F N) (L : ℕ) : Rule F N where
  step ω := min (σ.step ω + L) N
  in_time _ := min_le_right _ _
  known k := by
    by_cases h : N ≤ k
    · convert MeasurableSet.univ using 1
      ext ω; simp [h]
    · by_cases l : L ≤ k
      · have : {ω | min (σ.step ω + L) N ≤ k} = {ω | σ.step ω ≤ k - L} := by
          ext ω; simp only [Set.mem_ofPred_eq]; omega
        rw [this]
        exact F.mono (Nat.sub_le k L) _ (σ.known (k - L))
      · convert MeasurableSet.empty using 1
        ext ω; simp only [Set.mem_ofPred_eq, Set.mem_empty_iff_false, iff_false]; omega

/-- The order of a rule that decides within `M` steps, when the order needs exactly `L` steps to arrive and everything is over by step `N`. -/
def Rule.arrives {F : Filtration ℕ m} {M N : ℕ} (σ : Rule F M) (L : ℕ) (whole : M + L ≤ N) : Rule F N where
  step ω := σ.step ω + L
  in_time ω := (Nat.add_le_add_right (σ.in_time ω) L).trans whole
  known k := by
    by_cases l : L ≤ k
    · have : {ω | σ.step ω + L ≤ k} = {ω | σ.step ω ≤ k - L} := by
        ext ω; simp only [Set.mem_ofPred_eq]; omega
      rw [this]
      exact F.mono (Nat.sub_le k L) _ (σ.known (k - L))
    · convert MeasurableSet.empty using 1
      ext ω; simp only [Set.mem_ofPred_eq, Set.mem_empty_iff_false, iff_false]; omega

/-- The change of `S` in the next step that can be foreseen with everything known at step `k`. -/
noncomputable def foreseen (P : Measure Ω) (F : Filtration ℕ m) (S : ℕ → Ω → ℝ) (k : ℕ) : Ω → ℝ := P[S (k + 1) - S k | F k]

/-- The value of `S` at the step of the rule. -/
def at_ {F : Filtration ℕ m} {N : ℕ} (S : ℕ → Ω → ℝ) (σ : Rule F N) (ω : Ω) : ℝ := S (σ.step ω) ω

section Telescope

theorem changes_after (x : ℕ → ℝ) {t N : ℕ} (h : t ≤ N) : ∑ k ∈ range N, (if t ≤ k then x (k + 1) - x k else 0) = x N - x t := by
  induction N, h using Nat.le_induction with
  | base => simpa using sum_eq_zero fun k hk => ite_eq_right (by simpa using hk)
  | succ n hn ih => rw [sum_range_succ, ih, ite_eq_left hn]; ring

theorem changes_before (x : ℕ → ℝ) {t N : ℕ} (h : t ≤ N) : ∑ k ∈ range N, (if t ≤ k then 0 else x (k + 1) - x k) = x t - x 0 := by
  have all : ∑ k ∈ range N, (x (k + 1) - x k) = x N - x 0 := sum_range_sub x N
  have split : ∀ k, (if t ≤ k then 0 else x (k + 1) - x k) = (x (k + 1) - x k) - (if t ≤ k then x (k + 1) - x k else 0) := by
    intro k; split_ifs <;> ring
  simp only [split, sum_sub_distrib, changes_after x h, all]; ring

end Telescope

variable {P : Measure Ω} {F : Filtration ℕ m} {N : ℕ} {S : ℕ → Ω → ℝ}

theorem foreseen_integrable (k : ℕ) : Integrable (foreseen P F S k) P := integrable_condExp

variable [IsProbabilityMeasure P]

/-- On everything that is known at step `k`, the change and the foreseen change have the same average. -/
theorem average_on_known (fine : ∀ k, Integrable (S k) P) (k : ℕ) {A : Set Ω} (known : MeasurableSet[F k] A) :
    ∫ ω, A.indicator (S (k + 1) - S k) ω ∂P = ∫ ω, A.indicator (foreseen P F S k) ω ∂P := by
  rw [integral_indicator (F.le k _ known), integral_indicator (F.le k _ known)]
  exact (setIntegral_condExp (F.le k) ((fine (k + 1)).sub (fine k)) known).symm

omit [IsProbabilityMeasure P] in
theorem at_integrable (fine : ∀ k, Integrable (S k) P) (σ : Rule F N) : Integrable (at_ S σ) P := by
  have shape : at_ S σ = fun ω => S N ω - ∑ k ∈ range N, {ω | σ.step ω ≤ k}.indicator (S (k + 1) - S k) ω := by
    funext ω
    have := changes_after (fun k => S k ω) (σ.in_time ω)
    simp only [Set.indicator_apply, Set.mem_ofPred_eq, Pi.sub_apply, this, at_]; ring
  rw [shape]
  exact (fine N).sub (integrable_finsetSum _ fun k _ => ((fine (k + 1)).sub (fine k)).indicator (F.le k _ (σ.known k)))

/-- **The saving is the forecast.** For every price process and every rule, what a seller gets on average beyond the price of the last step is exactly the
sum of the falls that were foreseen after the order. -/
theorem saving_eq (fine : ∀ k, Integrable (S k) P) (σ : Rule F N) :
    ∫ ω, (at_ S σ ω - S N ω) ∂P = -∫ ω, ∑ k ∈ range N, {ω | σ.step ω ≤ k}.indicator (foreseen P F S k) ω ∂P := by
  have shape : (fun ω => at_ S σ ω - S N ω) = fun ω => -∑ k ∈ range N, {ω | σ.step ω ≤ k}.indicator (S (k + 1) - S k) ω := by
    funext ω
    have := changes_after (fun k => S k ω) (σ.in_time ω)
    simp only [Set.indicator_apply, Set.mem_ofPred_eq, Pi.sub_apply, this, at_]; ring
  rw [shape, integral_neg, integral_finsetSum _ fun k _ => ((fine (k + 1)).sub (fine k)).indicator (F.le k _ (σ.known k)),
    integral_finsetSum _ fun k _ => (foreseen_integrable k).indicator (F.le k _ (σ.known k))]
  exact congrArg _ (sum_congr rfl fun k _ => average_on_known fine k (σ.known k))

/-- What was foreseen between the start and the step of the rule is the average change until then. -/
theorem change_until (fine : ∀ k, Integrable (S k) P) (σ : Rule F N) :
    ∫ ω, (at_ S σ ω - S 0 ω) ∂P = ∫ ω, ∑ k ∈ range N, {ω | σ.step ω ≤ k}ᶜ.indicator (foreseen P F S k) ω ∂P := by
  have shape : (fun ω => at_ S σ ω - S 0 ω) = fun ω => ∑ k ∈ range N, {ω | σ.step ω ≤ k}ᶜ.indicator (S (k + 1) - S k) ω := by
    funext ω
    have := changes_before (fun k => S k ω) (σ.in_time ω)
    simp only [Set.indicator_apply, Set.mem_compl_iff, Set.mem_ofPred_eq, Pi.sub_apply, ite_not, this, at_]
  have there (k : ℕ) := (F.le k _ (σ.known k)).compl
  rw [shape, integral_finsetSum _ fun k _ => ((fine (k + 1)).sub (fine k)).indicator (there k),
    integral_finsetSum _ fun k _ => (foreseen_integrable k).indicator (there k)]
  exact sum_congr rfl fun k _ => average_on_known fine k (σ.known k).compl

/-- **What an order that comes `L` steps late is worth.** (a) Its average saving, against a sale at the last step and at mid-prices, is the fall
foreseen after its *arrival*. (b) The delay costs the fall foreseen between decision and arrival. (c) No rule saves more than all foreseen falls
together. (d) If nothing is foreseen, no rule saves anything, at any speed. -/
theorem saving_is_the_forecast (fine : ∀ k, Integrable (S k) P) (σ : Rule F N) (L : ℕ) :
    (∫ ω, (at_ S (σ.late L) ω - S N ω) ∂P = -∫ ω, ∑ k ∈ range N, {ω | σ.step ω + L ≤ k}.indicator (foreseen P F S k) ω ∂P) ∧
    (∫ ω, (at_ S σ ω - at_ S (σ.late L) ω) ∂P
      = -∫ ω, ∑ k ∈ range N, {ω | σ.step ω ≤ k ∧ k < σ.step ω + L}.indicator (foreseen P F S k) ω ∂P) ∧
    (∫ ω, (at_ S (σ.late L) ω - S N ω) ∂P ≤ ∑ k ∈ range N, ∫ ω, max (-foreseen P F S k ω) 0 ∂P) ∧
    ((∀ k < N, foreseen P F S k =ᵐ[P] 0) → ∫ ω, (at_ S (σ.late L) ω - S N ω) ∂P = 0) := by
  have arrival : ∀ k ∈ range N, {ω | (σ.late L).step ω ≤ k} = {ω | σ.step ω + L ≤ k} := by
    intro k hk
    have : k < N := by simpa using hk
    ext ω; simp only [Rule.late, Set.mem_ofPred_eq]; omega
  have first : ∫ ω, (at_ S (σ.late L) ω - S N ω) ∂P = -∫ ω, ∑ k ∈ range N, {ω | σ.step ω + L ≤ k}.indicator (foreseen P F S k) ω ∂P := by
    rw [saving_eq fine]
    congr 1
    refine integral_congr_ae (.of_forall fun ω => sum_congr rfl fun k hk => ?_)
    simp only [arrival k hk]
  have measurable (k : ℕ) (hk : k ∈ range N) : MeasurableSet {ω | σ.step ω + L ≤ k} := by
    rw [← arrival k hk]; exact F.le k _ ((σ.late L).known k)
  have part (k : ℕ) (hk : k ∈ range N) : Integrable ({ω | σ.step ω + L ≤ k}.indicator (foreseen P F S k)) P :=
    (foreseen_integrable k).indicator (measurable k hk)
  refine ⟨first, ?_, ?_, ?_⟩
  · have both : ∫ ω, (at_ S σ ω - at_ S (σ.late L) ω) ∂P
        = ∫ ω, (at_ S σ ω - S N ω) ∂P - ∫ ω, (at_ S (σ.late L) ω - S N ω) ∂P := by
      have a : Integrable (fun ω => at_ S σ ω - S N ω) P := (at_integrable fine σ).sub (fine N)
      have b : Integrable (fun ω => at_ S (σ.late L) ω - S N ω) P := (at_integrable fine (σ.late L)).sub (fine N)
      rw [← integral_sub a b]
      exact integral_congr_ae (.of_forall fun ω => by ring)
    have a : Integrable (fun ω => ∑ k ∈ range N, {ω | σ.step ω ≤ k}.indicator (foreseen P F S k) ω) P :=
      integrable_finsetSum _ fun k _ => (foreseen_integrable k).indicator (F.le k _ (σ.known k))
    have b : Integrable (fun ω => ∑ k ∈ range N, {ω | σ.step ω + L ≤ k}.indicator (foreseen P F S k) ω) P := integrable_finsetSum _ part
    rw [both, first, saving_eq fine, neg_sub_neg, ← neg_sub, ← integral_sub a b]
    congr 1
    refine integral_congr_ae (.of_forall fun ω => ?_)
    simp only [← sum_sub_distrib]
    refine sum_congr rfl fun k _ => ?_
    simp only [Set.indicator_apply, Set.mem_ofPred_eq]
    split_ifs <;> first | omega | ring
  · rw [first, integral_finsetSum _ part, ← sum_neg_distrib]
    refine sum_le_sum fun k hk => ?_
    rw [← integral_neg]
    refine integral_mono (part k hk).neg (foreseen_integrable k).neg.pos_part fun ω => ?_
    simp only [Set.indicator_apply]
    split_ifs
    · exact le_max_left _ _
    · simp
  · intro nothing
    rw [first, integral_finsetSum _ part, sum_eq_zero, neg_zero]
    intro k hk
    refine integral_eq_zero_of_ae ?_
    filter_upwards [nothing k (by simpa using hk)] with ω h
    simp [Set.indicator_apply, h]

/-! ## The authors' rule -/

section Bellman

variable {Bucket : Type*} [Fintype Bucket]

/-- The recursion of the authors: the lowest average imbalance at the sale that a seller in bucket `x` can reach with `n` steps left. `chance x y` is
the probability to go from bucket `x` to bucket `y` in one step, `share x` the imbalance of the bucket. -/
noncomputable def lowest (chance : Bucket → Bucket → ℝ) (share : Bucket → ℝ) : ℕ → Bucket → ℝ
  | 0, x => share x
  | n + 1, x => min (share x) (∑ y, chance x y * lowest chance share n y)

/-- The imbalance to be expected `L` steps after a decision in bucket `x`, when the order arrives: the function `G` of the authors. It takes the
place of `share` in the recursion when orders are late. -/
def ahead (chance : Bucket → Bucket → ℝ) (share : Bucket → ℝ) : ℕ → Bucket → ℝ
  | 0, x => share x
  | L + 1, x => ∑ y, chance x y * ahead chance share L y

/-- The trade region with `n` steps left: waiting promises nothing better. -/
def Trade (chance : Bucket → Bucket → ℝ) (share : Bucket → ℝ) (n : ℕ) (x : Bucket) : Prop := share x ≤ lowest chance share n x

variable {chance : Bucket → Bucket → ℝ} {share : Bucket → ℝ}

theorem lowest_le (n : ℕ) (x : Bucket) : lowest chance share n x ≤ share x := by
  cases n with
  | zero => exact le_rfl
  | succ n => exact min_le_left _ _

/-- Less time is never better. -/
theorem lowest_falls (possible : ∀ x y, 0 ≤ chance x y) (n : ℕ) (x : Bucket) : lowest chance share (n + 1) x ≤ lowest chance share n x := by
  induction n generalizing x with
  | zero => exact lowest_le 1 x
  | succ n ih => exact min_le_min le_rfl (sum_le_sum fun y _ => mul_le_mul_of_nonneg_left (ih y) (possible x y))

/-- **The trade region grows towards the end**: a book that is good enough with much time left is good enough with less. -/
theorem region_grows (possible : ∀ x y, 0 ≤ chance x y) {few many : ℕ} (less : few ≤ many) {x : Bucket}
    (trade : Trade chance share many x) : Trade chance share few x :=
  trade.trans (antitone_nat_of_succ_le (f := fun n => lowest chance share n x) (fun n => lowest_falls possible n x) less)

variable [MeasurableSpace Bucket] [DiscreteMeasurableSpace Bucket]

/-- Prices and imbalances as the authors' argument needs them: the bucket is seen; the next bucket depends on the past only through the present
bucket; and the price plus `β` times the imbalance is a fair game, so that the only change of the price that can be foreseen is the one that comes
with the return of the imbalance. -/
structure Book (P : Measure Ω) (F : Filtration ℕ m) (N : ℕ) (chance : Bucket → Bucket → ℝ) (share : Bucket → ℝ) (β : ℝ) (S : ℕ → Ω → ℝ) where
  bucket : ℕ → Ω → Bucket
  seen : ∀ k, Measurable[F k] (bucket k)
  fine : ∀ k, Integrable (S k) P
  markov : ∀ k < N, ∀ h : Bucket → ℝ, P[fun ω => h (bucket (k + 1) ω) | F k] =ᵐ[P] fun ω => ∑ y, chance (bucket k ω) y * h y
  fair : ∀ k < N, foreseen P F (fun k ω => S k ω + β * share (bucket k ω)) k =ᵐ[P] 0

variable {β : ℝ} (B : Book P F N chance share β S)

omit [IsProbabilityMeasure P] in
theorem Book.bounded [IsFiniteMeasure P] (h : ℕ → Bucket → ℝ) (k : ℕ) : Integrable (fun ω => h k (B.bucket k ω)) P := by
  have measurable : Measurable (B.bucket k) := (B.seen k).mono (F.le k) le_rfl
  exact Integrable.of_bound ((measurable_of_finite (h k)).comp measurable).aestronglyMeasurable (∑ y, |h k y|)
    (.of_forall fun ω => by simpa using single_le_sum (f := fun y => |h k y|) (fun y _ => abs_nonneg _) (mem_univ (B.bucket k ω)))

open Classical in
/-- The rule of the authors for orders that need `L` steps, with `M` steps to decide: send the order at the first step whose bucket lies in the
trade region of the time that is left, where a bucket is worth the imbalance expected at the *arrival*. -/
noncomputable def Book.rule (M L : ℕ) : Rule F M where
  step ω := Nat.find (p := fun k => M ≤ k ∨ Trade chance (ahead chance share L) (M - k) (B.bucket k ω)) ⟨M, .inl le_rfl⟩
  in_time ω := Nat.find_min' _ (.inl le_rfl)
  known k := by
    have shape : {ω | Nat.find (p := fun k => M ≤ k ∨ Trade chance (ahead chance share L) (M - k) (B.bucket k ω)) ⟨M, .inl le_rfl⟩ ≤ k}
        = ⋃ j ∈ Set.Iic k, B.bucket j ⁻¹' {x | M ≤ j ∨ Trade chance (ahead chance share L) (M - j) x} := by
      ext ω; simp [Nat.find_le_iff]
    rw [shape]
    exact MeasurableSet.biUnion (Set.to_countable _) fun j hj => F.mono hj _ (B.seen j (.of_discrete))

/-- A low imbalance at the sale and a high saving are the same thing: every rule saves `β` times the difference between the imbalance at the end and
the imbalance at its sale. -/
theorem Book.saving (σ : Rule F N) : ∫ ω, (at_ S σ ω - S N ω) ∂P
    = β * (∫ ω, share (B.bucket N ω) ∂P - ∫ ω, share (B.bucket (σ.step ω) ω) ∂P) := by
  have some (k : ℕ) : Integrable (fun ω => share (B.bucket k ω)) P := B.bounded (fun _ => share) k
  have good (k : ℕ) : Integrable (fun ω => S k ω + β * share (B.bucket k ω)) P := (B.fine k).add ((some k).const_mul β)
  have nothing := (saving_is_the_forecast (S := fun k ω => S k ω + β * share (B.bucket k ω)) good σ 0).2.2.2 B.fair
  have same : at_ (fun k ω => S k ω + β * share (B.bucket k ω)) (σ.late 0) = fun ω => at_ S σ ω + β * share (B.bucket (σ.step ω) ω) := by
    funext ω; simp [at_, Rule.late, min_eq_left (σ.in_time ω)]
  have sold : Integrable (fun ω => share (B.bucket (σ.step ω) ω)) P := at_integrable some σ
  have price := at_integrable B.fine σ
  have after : Integrable (fun ω => at_ S σ ω + β * share (B.bucket (σ.step ω) ω)) P := price.add (sold.const_mul β)
  rw [same, integral_sub after (good N), integral_add price (sold.const_mul β), integral_add (B.fine N) ((some N).const_mul β),
    integral_const_mul, integral_const_mul] at nothing
  rw [integral_sub price (B.fine N)]
  linarith

/-- The foreseen change of a number that belongs to the bucket. -/
theorem Book.next (h : ℕ → Bucket → ℝ) {k : ℕ} (early : k < N) : foreseen P F (fun k ω => h k (B.bucket k ω)) k
    =ᵐ[P] fun ω => ∑ y, chance (B.bucket k ω) y * h (k + 1) y - h k (B.bucket k ω) := by
  have some := B.bounded h
  have now : P[fun ω => h k (B.bucket k ω) | F k] = fun ω => h k (B.bucket k ω) :=
    condExp_of_stronglyMeasurable (F.le k) ((measurable_of_finite _).comp (B.seen k)).stronglyMeasurable (some k)
  have apart := condExp_sub (μ := P) (some (k + 1)) (some k) (F k)
  filter_upwards [apart, B.markov k early (h (k + 1))] with ω a b
  rw [foreseen]
  refine a.trans ?_
  rw [Pi.sub_apply, b, now]

/-- One step after a rule: on average the bucket is what the transitions say. -/
theorem Book.one_later (h : Bucket → ℝ) {M : ℕ} (σ : Rule F M) (whole : M + 1 ≤ N) :
    ∫ ω, h (B.bucket (σ.step ω + 1) ω) ∂P = ∫ ω, ∑ y, chance (B.bucket (σ.step ω) ω) y * h y ∂P := by
  let X : ℕ → Ω → ℝ := fun k ω => h (B.bucket k ω)
  have some : ∀ k, Integrable (X k) P := B.bounded fun _ => h
  have now : Integrable (fun ω => h (B.bucket (σ.step ω) ω)) P := at_integrable some σ
  have then_ : Integrable (fun ω => h (B.bucket (σ.step ω + 1) ω)) P := at_integrable some (σ.arrives 1 le_rfl)
  have means : Integrable (fun ω => ∑ y, chance (B.bucket (σ.step ω) ω) y * h y) P :=
    at_integrable (B.bounded fun _ x => ∑ y, chance x y * h y) σ
  have shift := (saving_is_the_forecast (S := X) some (σ.arrives 0 (Nat.le_succ M)) 1).2.1
  have left : (fun ω => at_ X (σ.arrives 0 (Nat.le_succ M)) ω - at_ X ((σ.arrives 0 (Nat.le_succ M)).late 1) ω)
      = fun ω => h (B.bucket (σ.step ω) ω) - h (B.bucket (σ.step ω + 1) ω) := by
    funext ω
    have := σ.in_time ω
    simp [at_, Rule.late, Rule.arrives, X, min_eq_left this]
  have right : ∫ ω, ∑ k ∈ range (M + 1), {ω | (σ.arrives 0 (Nat.le_succ M)).step ω ≤ k ∧ k < (σ.arrives 0 (Nat.le_succ M)).step ω + 1}.indicator
      (foreseen P F X k) ω ∂P = ∫ ω, (∑ y, chance (B.bucket (σ.step ω) ω) y * h y - h (B.bucket (σ.step ω) ω)) ∂P := by
    refine integral_congr_ae ?_
    have each : ∀ᵐ ω ∂P, ∀ k ∈ range (M + 1), foreseen P F X k ω = ∑ y, chance (B.bucket k ω) y * h y - h (B.bucket k ω) :=
      (ae_ball_iff (range (M + 1)).countable_toSet).2 fun k hk =>
        B.next (fun _ => h) (lt_of_lt_of_le (by simpa using hk) whole)
    filter_upwards [each] with ω all
    have inside : σ.step ω ∈ range (M + 1) := by simpa using Nat.lt_succ_of_le (σ.in_time ω)
    rw [sum_eq_single_of_mem _ inside, Set.indicator_of_mem, all _ inside]
    · simp [Rule.arrives]
    · intro k _ other
      refine Set.indicator_of_notMem ?_ _
      simp only [Rule.arrives, Set.mem_ofPred_eq]; omega
  rw [left, right, integral_sub now then_, integral_sub means now] at shift
  linarith

/-- The imbalance that an order meets when it arrives is on average the one expected at the decision. -/
theorem Book.at_arrival (L : ℕ) {M : ℕ} (σ : Rule F M) (whole : M + L ≤ N) :
    ∫ ω, share (B.bucket (σ.step ω + L) ω) ∂P = ∫ ω, ahead chance share L (B.bucket (σ.step ω) ω) ∂P := by
  induction L generalizing M with
  | zero => rfl
  | succ L ih =>
    have more := ih (σ.arrives 1 le_rfl) (by omega)
    have same : (fun ω => share (B.bucket (σ.step ω + (L + 1)) ω)) = fun ω => share (B.bucket ((σ.arrives 1 le_rfl).step ω + L) ω) := by
      funext ω; simp only [Rule.arrives]; congr 2; omega
    rw [same, more]
    exact B.one_later (ahead chance share L) σ (by omega)

/-- The recursion is right: whatever a bucket costs, no rule gets below its value at the start, and the first step in the trade region reaches it. -/
theorem Book.least {M : ℕ} (inside : M ≤ N) (L : ℕ) :
    (∀ σ : Rule F M, ∫ ω, lowest chance (ahead chance share L) M (B.bucket 0 ω) ∂P ≤ ∫ ω, ahead chance share L (B.bucket (σ.step ω) ω) ∂P) ∧
    ∫ ω, ahead chance share L (B.bucket ((B.rule M L).step ω) ω) ∂P = ∫ ω, lowest chance (ahead chance share L) M (B.bucket 0 ω) ∂P := by
  classical
  set cost := ahead chance share L with cost_def
  let value : ℕ → Ω → ℝ := fun k ω => lowest chance cost (M - k) (B.bucket k ω)
  have some : ∀ k, Integrable (value k) P := B.bounded fun k => lowest chance cost (M - k)
  have wait {k : ℕ} (early : k < M) (x : Bucket) :
      lowest chance cost (M - k) x = min (cost x) (∑ y, chance x y * lowest chance cost (M - (k + 1)) y) := by
    obtain ⟨n, hn⟩ : ∃ n, M - k = n + 1 := ⟨M - k - 1, by omega⟩
    rw [hn, show M - (k + 1) = n by omega]; rfl
  have next {k : ℕ} (early : k < M) := B.next (fun k => lowest chance cost (M - k)) (early.trans_le inside)
  refine ⟨fun σ => ?_, ?_⟩
  · have up : 0 ≤ ∫ ω, (at_ value σ ω - value 0 ω) ∂P := by
      rw [change_until some]
      refine integral_nonneg_of_ae ?_
      have each : ∀ᵐ ω ∂P, ∀ k ∈ range M, 0 ≤ foreseen P F value k ω := by
        refine (ae_ball_iff (range M).countable_toSet).2 fun k hk => ?_
        have early : k < M := by simpa using hk
        filter_upwards [next early] with ω h
        rw [h, wait early]
        exact sub_nonneg.2 (min_le_right _ _)
      filter_upwards [each] with ω h
      exact sum_nonneg fun k hk => Set.indicator_apply_nonneg fun _ => h k hk
    rw [integral_sub (at_integrable some σ) (some 0)] at up
    have below : ∫ ω, at_ value σ ω ∂P ≤ ∫ ω, cost (B.bucket (σ.step ω) ω) ∂P :=
      integral_mono (at_integrable some σ) (at_integrable (B.bounded fun _ => cost) σ) fun ω => lowest_le _ _
    have start : ∫ ω, value 0 ω ∂P = ∫ ω, lowest chance cost M (B.bucket 0 ω) ∂P := rfl
    linarith
  · have level : ∫ ω, (at_ value (B.rule M L) ω - value 0 ω) ∂P = 0 := by
      rw [change_until some]
      refine integral_eq_zero_of_ae ?_
      have each : ∀ᵐ ω ∂P, ∀ k ∈ range M, ¬ (B.rule M L).step ω ≤ k → foreseen P F value k ω = 0 := by
        refine (ae_ball_iff (range M).countable_toSet).2 fun k hk => ?_
        have early : k < M := by simpa using hk
        filter_upwards [next early] with ω h later
        have not_yet := Nat.find_min (p := fun k => M ≤ k ∨ Trade chance cost (M - k) (B.bucket k ω)) ⟨M, .inl le_rfl⟩ (not_le.1 later)
        have waits : ¬ Trade chance cost (M - k) (B.bucket k ω) := fun t => not_yet (.inr t)
        rw [Trade, not_le, wait early, min_lt_iff] at waits
        rw [h, wait early, min_eq_right (waits.resolve_left (lt_irrefl _)).le, sub_self]
      filter_upwards [each] with ω h
      refine sum_eq_zero fun k hk => ?_
      by_cases later : ω ∈ {ω | (B.rule M L).step ω ≤ k}ᶜ
      · rw [Set.indicator_of_mem later]; exact h k hk later
      · exact Set.indicator_of_notMem later _
    have same : (fun ω => cost (B.bucket ((B.rule M L).step ω) ω)) = at_ value (B.rule M L) := by
      funext ω
      have stop := Nat.find_spec (p := fun k => M ≤ k ∨ Trade chance cost (M - k) (B.bucket k ω)) ⟨M, .inl le_rfl⟩
      change M ≤ (B.rule M L).step ω ∨ Trade chance cost (M - (B.rule M L).step ω) (B.bucket ((B.rule M L).step ω) ω) at stop
      refine le_antisymm ?_ (lowest_le _ _)
      rcases stop with last | trade
      · simp only [at_, value, Nat.sub_eq_zero_of_le last]; exact le_rfl
      · exact trade
    rw [integral_sub (at_integrable some _) (some 0)] at level
    rw [same]
    have start : ∫ ω, value 0 ω ∂P = ∫ ω, lowest chance cost M (B.bucket 0 ω) ∂P := rfl
    linarith

/-- **The authors' rule is the best one, at every speed.** Let the price plus `β` times the imbalance be a fair game and the imbalance a Markov
chain. (a) Among all rules whose orders need `L` steps, also those that remember the whole past, none saves more on average than the authors'.
(b) A slower order never saves more: not even the best rule for the longer delay beats the best one for the shorter. -/
theorem the_rule_is_best (positive : 0 ≤ β) {M L : ℕ} (whole : M + L ≤ N) :
    (∀ σ : Rule F M, ∫ ω, (at_ S (σ.arrives L whole) ω - S N ω) ∂P ≤ ∫ ω, (at_ S ((B.rule M L).arrives L whole) ω - S N ω) ∂P) ∧
    (∀ {fewer slow : ℕ} (ends : fewer + slow ≤ N), L ≤ slow → fewer + slow ≤ M + L →
      ∫ ω, (at_ S ((B.rule fewer slow).arrives slow ends) ω - S N ω) ∂P ≤ ∫ ω, (at_ S ((B.rule M L).arrives L whole) ω - S N ω) ∂P) := by
  have best (σ : Rule F M) :
      ∫ ω, (at_ S (σ.arrives L whole) ω - S N ω) ∂P ≤ ∫ ω, (at_ S ((B.rule M L).arrives L whole) ω - S N ω) ∂P := by
    obtain ⟨floor, reached⟩ := B.least (M := M) (by omega) L
    have mine := B.at_arrival L σ whole
    have theirs := B.at_arrival L (B.rule M L) whole
    rw [B.saving, B.saving]
    refine mul_le_mul_of_nonneg_left ?_ positive
    have := floor σ
    simp only [Rule.arrives]
    linarith
  refine ⟨best, fun {fewer slow} ends slower sooner => ?_⟩
  have same : at_ S ((B.rule fewer slow).arrives slow ends) = at_ S (((B.rule fewer slow).arrives (N := M) (slow - L) (by omega)).arrives L whole) := by
    funext ω
    simp only [at_, Rule.arrives]; congr 1; omega
  rw [same]
  exact best _

/-- The hypotheses can hold together, with something to save. Two coins: the first says on which side of the book the queue is short now, the
second where it will be one step later. The price then falls by one when the queue was short and is long again. Selling at once exactly when few
bids wait saves a quarter on average, and the authors' rule at least as much. -/
example : ∃ (P : Measure (Bool × Bool)) (_ : IsProbabilityMeasure P) (F : Filtration ℕ (inferInstance : MeasurableSpace (Bool × Bool)))
    (chance : Bool → Bool → ℝ) (share : Bool → ℝ) (S : ℕ → Bool × Bool → ℝ) (B : Book P F 1 chance share 1 S),
    1 / 4 ≤ ∫ ω, (at_ S ((B.rule 1 0).arrives 0 le_rfl) ω - S 1 ω) ∂P := by
  let coin : Measure Bool := (2 : ENNReal)⁻¹ • Measure.count
  have fair_coin : IsProbabilityMeasure coin := ⟨by
    rw [smul_apply, Measure.count_apply_finite _ Set.finite_univ]
    simp [ENNReal.inv_mul_cancel]⟩
  have mean (h : Bool → ℝ) : ∫ x, h x ∂coin = (h true + h false) / 2 := by
    simp [coin, integral_smul_measure, integral_count]; ring
  let share : Bool → ℝ := fun x => if x then 1 else 0
  let F : Filtration ℕ (inferInstance : MeasurableSpace (Bool × Bool)) := {
    seq := fun k => if k = 0 then MeasurableSpace.comap Prod.fst inferInstance else inferInstance
    mono' := by
      intro i j h
      by_cases hj : j = 0
      · have : i = 0 := by omega
        simp [this, hj]
      · by_cases hi : i = 0
        · simp only [hi, hj, ite_true, ite_false]; exact measurable_fst.comap_le
        · simp only [hi, hj, ite_false]; exact le_rfl
    le' := by
      intro i
      by_cases hi : i = 0
      · simp only [hi, ite_true]; exact measurable_fst.comap_le
      · simp only [hi, ite_false]; exact le_rfl }
  let bucket : ℕ → Bool × Bool → Bool := fun k ω => if k = 0 then ω.1 else ω.2
  let S : ℕ → Bool × Bool → ℝ := fun k ω => if k = 0 then 0 else share ω.1 - share ω.2
  have start : F 0 = MeasurableSpace.comap Prod.fst inferInstance := rfl
  let B : Book (coin.prod coin) F 1 (fun _ _ => 1 / 2) share 1 S := {
    bucket := bucket
    seen := fun k => by
      by_cases hk : k = 0
      · subst hk; exact comap_measurable Prod.fst
      · have all : F k = (inferInstance : MeasurableSpace (Bool × Bool)) := by simp [F, hk]
        rw [all]; exact measurable_of_finite _
    fine := fun k => .of_finite
    markov := fun k hk h => by
      obtain rfl : k = 0 := by omega
      have apart : Indep (MeasurableSpace.comap Prod.snd inferInstance) (F 0) (coin.prod coin) :=
        (indepFun_prod (μ := coin) (ν := coin) measurable_id measurable_id).symm
      have known : StronglyMeasurable[MeasurableSpace.comap Prod.snd inferInstance] fun ω : Bool × Bool => h (bucket (0 + 1) ω) :=
        ((measurable_of_finite h).comp (comap_measurable Prod.snd)).stronglyMeasurable
      refine (condExp_indep_eq measurable_snd.comap_le (F.le 0) known apart).trans (.of_forall fun ω => ?_)
      have := integral_fun_snd (μ := coin) (ν := coin) h
      simp only [bucket, zero_add, one_ne_zero, ite_false, this, mean, probReal_univ, one_smul, Fintype.sum_bool]
      ring
    fair := fun k hk => by
      obtain rfl : k = 0 := by omega
      have still : ((fun ω => S (0 + 1) ω + 1 * share (bucket (0 + 1) ω)) - fun ω => S 0 ω + 1 * share (bucket 0 ω)) = 0 := by
        funext ω; simp [S, bucket]
      simp only [foreseen, still, condExp_zero]; exact .rfl }
  let short : Rule F 1 := {
    step := fun ω => if ω.1 then 1 else 0
    in_time := fun ω => by split_ifs <;> omega
    known := fun k => by
      by_cases hk : k = 0
      · subst hk
        exact ⟨{false}, .of_discrete, by ext ⟨a, b⟩; cases a <;> simp⟩
      · have all : F k = (inferInstance : MeasurableSpace (Bool × Bool)) := by simp [F, hk]
        rw [all]; exact .of_discrete }
  refine ⟨coin.prod coin, inferInstance, F, _, share, S, B, le_trans (le_of_eq ?_) ((the_rule_is_best B zero_le_one le_rfl).1 short)⟩
  rw [integral_prod _ .of_finite]
  simp only [mean, at_, Rule.arrives, short, S, share]
  norm_num

end Bellman

/-! ## Gain or loss -/

/-- **Who can use the forecast.** `sell k` and `buy k` are what the book takes at step `k` from the mid-price of an order that sells or buys, `fee` is
the share of the value that the exchange keeps, and `fall` the average fall of the mid-price that was foreseen after the order.
(a) A client who has to sell gains against the last step exactly when the fall exceeds the *additional* cost of the book at that moment: the fee
has no say. (b) A trader who sells and buys back at the last step gains exactly when it exceeds both costs of the book and both fees. (c) The owner
of the resting orders that the client hits loses exactly when it exceeds what the book paid them. -/
theorem who_can_use_the_forecast {sell buy : ℕ → Ω → ℝ} {fee : ℝ} (fine : ∀ k, Integrable (S k) P) (sells : ∀ k, Integrable (sell k) P)
    (buys : Integrable (buy N) P) (part : fee < 1) (σ : Rule F N) :
    let fall := -∫ ω, ∑ k ∈ range N, {ω | σ.step ω ≤ k}.indicator (foreseen P F S k) ω ∂P
    (0 < ∫ ω, ((1 - fee) * (at_ S σ ω - at_ sell σ ω) - (1 - fee) * (S N ω - sell N ω)) ∂P
      ↔ ∫ ω, at_ sell σ ω ∂P - ∫ ω, sell N ω ∂P < fall) ∧
    (0 < ∫ ω, ((1 - fee) * (at_ S σ ω - at_ sell σ ω) - (1 + fee) * (S N ω + buy N ω)) ∂P
      ↔ ∫ ω, at_ sell σ ω ∂P + ∫ ω, buy N ω ∂P + fee * ∫ ω, ((at_ S σ ω - at_ sell σ ω) + (S N ω + buy N ω)) ∂P < fall) ∧
    (∫ ω, (S N ω - (at_ S σ ω - at_ sell σ ω)) ∂P < 0 ↔ ∫ ω, at_ sell σ ω ∂P < fall) := by
  intro fall
  have p := at_integrable fine σ
  have c := at_integrable sells σ
  have gap : fall = ∫ ω, at_ S σ ω ∂P - ∫ ω, S N ω ∂P := by rw [← integral_sub p (fine N), saving_eq fine σ]
  have got : Integrable (fun ω => at_ S σ ω - at_ sell σ ω) P := p.sub c
  have last : Integrable (fun ω => S N ω - sell N ω) P := (fine N).sub (sells N)
  have back : Integrable (fun ω => S N ω + buy N ω) P := (fine N).add buys
  refine ⟨?_, ?_, ?_⟩
  · rw [integral_sub (got.const_mul _) (last.const_mul _), integral_const_mul, integral_const_mul, integral_sub p c, integral_sub (fine N) (sells N),
      ← mul_sub, mul_pos_iff_of_pos_left (by linarith), gap]
    constructor <;> intro h <;> linarith
  · rw [integral_sub (got.const_mul _) (back.const_mul _), integral_const_mul, integral_const_mul, integral_add got back, integral_sub p c,
      integral_add (fine N) buys, gap]
    constructor <;> intro h <;> nlinarith
  · rw [integral_sub (fine N) got, integral_sub p c, gap]
    constructor <;> intro h <;> linarith

end ExecutionTiming
