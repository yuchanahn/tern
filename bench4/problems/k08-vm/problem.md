# k08-vm

Read all of standard input; write to standard output.

Input: a program, one instruction per line. Everything from `;` to the end of a line is a comment; blank lines are ignored. A line may start with a label `NAME:` (NAME is letters, digits and `_`, not starting with a digit), optionally followed by an instruction on the same line. Line numbers count all input lines from 1.

Registers `a` to `h` hold 32-bit signed integers, all 0 at the start. An operand X is a register or an integer literal (optional `-`, decimal digits; its value is reduced to 32 bits like a result). Every arithmetic result wraps to the range -2147483648 .. 2147483647 (two's complement).

Instructions (R is a register, L a label):
- `mov R X`, `add R X`, `sub R X`, `mul R X` — R = X, R + X, R - X, R * X.
- `div R X`, `mod R X` — division truncating toward zero, remainder with the sign of R (as in C); `-2147483648 div -1` gives -2147483648 and its `mod` gives 0. X = 0 is the error `division by zero`.
- `jmp L`; `jz X L` / `jnz X L` jump if X is / is not 0; `jlt X Y L` jumps if X < Y.
- Instructions are numbered 0, 1, 2, ... in program order (labels, comments and blank lines are not instructions). `call L` pushes the number of the next instruction and jumps; `ret` pops a number and continues at that instruction (error `stack empty` if the stack is empty, `bad address` if the number is below 0 or above the number of instructions; exactly the number of instructions means running past the end, which stops).
- `push X`, `pop R` (error `stack empty`). The stack is shared by `call` and `push` and holds at most 10000 entries; pushing more is the error `stack overflow`.
- `out X` prints X on its own line.
- `halt` stops. Running past the last instruction also stops.

Before running, every line is checked from top to bottom, and the first bad one is reported as `error: line K: syntax` (unknown instruction, wrong number or kind of operands, a bad label name, a label defined a second time). If there is none, every jump and call is checked from top to bottom, and the first one to a label that is never defined is reported as `error: line K: unknown label`. In both cases nothing runs. Instruction names, registers and labels are case-sensitive.

While running, at most 1000000 instructions are executed; executing one more is the error `step limit`. A runtime error prints `error: line K: MESSAGE` (K is the line of the instruction that failed; for `step limit`, of the instruction that would have run) after the output produced so far, and stops.

Example input:
```
; factorial of 5, then a division error
      mov a 5
      mov b 1
loop: jz a done
      mul b a
      sub a 1
      jmp loop
done: out b
      call f
      out c
      div c 0
f:    mov c 2147483647
      add c 1        ; wraps
      ret
```
Example output:
```
120
-2147483648
error: line 11: division by zero
```
