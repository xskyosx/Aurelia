.text
.globl k2_add
.type k2_add, @function
k2_add:
    leaq (%rdi, %rsi), %rax
    ret
