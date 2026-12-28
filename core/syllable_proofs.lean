namespace ViTypeProofs

inductive State
  | q0    -- Trạng thái khởi đầu
  | q1    -- Đã nhận phụ âm đầu
  | q2    -- Đã nhận phần vần/nguyên âm (Trạng thái kết thúc)
  | q3    -- Đã nhận phụ âm cuối (Trạng thái kết thúc)
  | q_err -- Trạng thái bẫy lỗi
  deriving DecidableEq, Repr

inductive Segment
  | onset
  | vowel
  | coda
  | invalid
  deriving DecidableEq

def delta : State → Segment → State
  | State.q0, Segment.onset => State.q1
  | State.q0, Segment.vowel => State.q2
  | State.q1, Segment.vowel => State.q2
  | State.q2, Segment.vowel => State.q2
  | State.q2, Segment.coda => State.q3
  | _, _ => State.q_err

def isAccepting : State → Bool
  | State.q2 => true
  | State.q3 => true
  | _        => false

theorem empty_string_rejected : isAccepting State.q0 = false := rfl

theorem error_state_absorbing (s : Segment) : delta State.q_err s = State.q_err := by
  cases s <;> rfl

theorem coda_after_vowel_accepted :
    isAccepting (delta (delta State.q0 Segment.vowel) Segment.coda) = true := rfl

theorem segment_after_coda_rejected :
    isAccepting (delta (delta (delta State.q0 Segment.vowel) Segment.coda) Segment.vowel) = false := rfl

theorem single_vowel_accepted : isAccepting (delta State.q0 Segment.vowel) = true := rfl

-- Ngôn ngữ ở mức phân đoạn: onset? vowel+ coda?
def run : State → List Segment → State
  | q, [] => q
  | q, s :: rest => run (delta q s) rest

-- Sau nguyên âm đầu tiên chỉ được thêm nguyên âm và tối đa một âm cuối.
def validTail : List Segment → Bool
  | [] => true
  | .vowel :: rest => validTail rest
  | [.coda] => true
  | _ => false

def validRime : List Segment → Bool
  | .vowel :: rest => validTail rest
  | _ => false

def validSyllable : List Segment → Bool
  | .onset :: rest => validRime rest
  | xs => validRime xs

theorem trap_run (xs : List Segment) : run .q_err xs = .q_err := by
  induction xs with
  | nil => rfl
  | cons s xs ih => simp only [run, error_state_absorbing, ih]

theorem tail_correct (xs : List Segment) :
    isAccepting (run .q2 xs) = validTail xs := by
  induction xs with
  | nil => rfl
  | cons s xs ih =>
    cases s with
    | vowel => exact ih
    | coda =>
      cases xs with
      | nil => rfl
      | cons t ts =>
        cases t <;> simp [run, delta, trap_run, isAccepting, validTail]
    | onset => simp [run, delta, trap_run, isAccepting, validTail]
    | invalid => simp [run, delta, trap_run, isAccepting, validTail]

theorem rime_correct (xs : List Segment) :
    isAccepting (run .q1 xs) = validRime xs := by
  cases xs with
  | nil => rfl
  | cons s xs =>
    cases s with
    | vowel => exact tail_correct xs
    | _ => simp [run, delta, trap_run, isAccepting, validRime]

-- Với mọi độ dài, máy chấp nhận khi và chỉ khi chuỗi khớp đặc tả.
theorem syllable_correct (xs : List Segment) :
    isAccepting (run .q0 xs) = validSyllable xs := by
  cases xs with
  | nil => rfl
  | cons s xs =>
    cases s with
    | onset => exact rime_correct xs
    | vowel => exact tail_correct xs
    | _ => simp [run, delta, trap_run, isAccepting, validSyllable, validRime]

end ViTypeProofs
