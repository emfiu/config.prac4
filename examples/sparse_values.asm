# Counts for unsigned 24-bit values at another memory range.
data 1600, 8388607
data 1601, 8388608
data 1602, 1193046
data 1603, 0
const 1600, r0
popcnt 0, r1, r0
const 1600, r2
write r2, r1
popcnt 1, r1, r0
const 1601, r2
write r2, r1
popcnt 2, r1, r0
const 1602, r2
write r2, r1
popcnt 3, r1, r0
const 1603, r2
write r2, r1
