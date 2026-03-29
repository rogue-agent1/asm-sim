#!/usr/bin/env python3
"""Simple assembly language simulator with registers and memory."""
import sys

class CPU:
    def __init__(self, mem_size=256):
        self.regs = {f"r{i}": 0 for i in range(8)}
        self.mem = [0] * mem_size
        self.pc = 0; self.zf = False; self.cf = False
        self.stack = []; self.halted = False; self.output = []

    def get(self, op):
        if op in self.regs: return self.regs[op]
        if op.startswith("[") and op.endswith("]"):
            addr = self.get(op[1:-1])
            return self.mem[addr % len(self.mem)]
        return int(op)

    def put(self, dst, val):
        if dst in self.regs: self.regs[dst] = val & 0xFFFFFFFF
        elif dst.startswith("[") and dst.endswith("]"):
            addr = self.get(dst[1:-1])
            self.mem[addr % len(self.mem)] = val & 0xFF

    def flags(self, result):
        self.zf = (result & 0xFFFFFFFF) == 0
        self.cf = result > 0xFFFFFFFF or result < 0

    def run(self, program, max_steps=10000):
        labels = {}
        instrs = []
        for line in program:
            line = line.split(";")[0].strip()
            if not line: continue
            if line.endswith(":"):
                labels[line[:-1]] = len(instrs)
            else: instrs.append(line)
        self.pc = 0
        for _ in range(max_steps):
            if self.pc >= len(instrs) or self.halted: break
            parts = instrs[self.pc].replace(",", " ").split()
            op = parts[0].lower(); args = parts[1:]
            self.pc += 1
            if op == "mov": self.put(args[0], self.get(args[1]))
            elif op == "add":
                r = self.get(args[0]) + self.get(args[1])
                self.flags(r); self.put(args[0], r)
            elif op == "sub":
                r = self.get(args[0]) - self.get(args[1])
                self.flags(r); self.put(args[0], r)
            elif op == "mul":
                r = self.get(args[0]) * self.get(args[1])
                self.flags(r); self.put(args[0], r)
            elif op == "div":
                d = self.get(args[1])
                self.put(args[0], self.get(args[0]) // d if d else 0)
            elif op == "and":
                r = self.get(args[0]) & self.get(args[1])
                self.flags(r); self.put(args[0], r)
            elif op == "or":
                r = self.get(args[0]) | self.get(args[1])
                self.flags(r); self.put(args[0], r)
            elif op == "xor":
                r = self.get(args[0]) ^ self.get(args[1])
                self.flags(r); self.put(args[0], r)
            elif op == "not": self.put(args[0], ~self.get(args[0]))
            elif op == "shl": self.put(args[0], self.get(args[0]) << self.get(args[1]))
            elif op == "shr": self.put(args[0], self.get(args[0]) >> self.get(args[1]))
            elif op == "cmp":
                r = self.get(args[0]) - self.get(args[1])
                self.flags(r)
            elif op == "jmp": self.pc = labels[args[0]]
            elif op == "je" or op == "jz":
                if self.zf: self.pc = labels[args[0]]
            elif op == "jne" or op == "jnz":
                if not self.zf: self.pc = labels[args[0]]
            elif op == "jg":
                if not self.zf and not self.cf: self.pc = labels[args[0]]
            elif op == "jl":
                if self.cf: self.pc = labels[args[0]]
            elif op == "push": self.stack.append(self.get(args[0]))
            elif op == "pop": self.put(args[0], self.stack.pop() if self.stack else 0)
            elif op == "call": self.stack.append(self.pc); self.pc = labels[args[0]]
            elif op == "ret": self.pc = self.stack.pop() if self.stack else len(instrs)
            elif op == "out": self.output.append(self.get(args[0]))
            elif op == "hlt": self.halted = True
            elif op == "nop": pass

def main():
    if len(sys.argv) < 2:
        print("Usage: asm_sim.py <file.asm>"); print("Registers: r0-r7"); return
    with open(sys.argv[1]) as f: lines = f.readlines()
    cpu = CPU(); cpu.run(lines)
    print("Registers:", {k: v for k, v in cpu.regs.items() if v != 0})
    if cpu.output: print("Output:", cpu.output)
    if cpu.stack: print("Stack:", cpu.stack)

if __name__ == "__main__": main()
