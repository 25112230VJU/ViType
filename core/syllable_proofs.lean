namespace ViTypeProofs

inductive State
  | q0    -- Trạng thái khởi đầu
  | q1    -- Đã nhận phụ âm đầu
  | q2    -- Đã nhận phần vần/nguyên âm (Trạng thái kết thúc)
  | q3    -- Đã nhận phụ âm cuối (Trạng thái kết thúc)
  | q_err -- Trạng thái bẫy lỗi
  deriving DecidableEq, Repr

inductive CharClass
  | consonant
  | vowel
  | invalid
  deriving DecidableEq

def delta : State → CharClass → State
  | State.q0, CharClass.consonant => State.q1
  | State.q0, CharClass.vowel     => State.q2
  | State.q1, CharClass.consonant => State.q1
  | State.q1, CharClass.vowel     => State.q2
  | State.q2, CharClass.vowel     => State.q2
  | State.q2, CharClass.consonant => State.q3
  | State.q3, CharClass.consonant => State.q3
  | _, _                          => State.q_err

def isAccepting : State → Bool
  | State.q2 => true
  | State.q3 => true
  | _        => false

theorem empty_string_rejected : isAccepting State.q0 = false := rfl

theorem error_state_absorbing (c : CharClass) : delta State.q_err c = State.q_err := by
  cases c <;> rfl

theorem single_vowel_accepted : isAccepting (delta State.q0 CharClass.vowel) = true := rfl

end ViTypeProofs
