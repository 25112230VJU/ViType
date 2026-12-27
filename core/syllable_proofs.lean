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

end ViTypeProofs
