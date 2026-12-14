# Population counts for common byte-sized bit patterns.
data 1200, 255
data 1201, 128
data 1202, 85
data 1203, 0
const 1200, r0
popcnt 0, r1, r0
const 1200, r2
write r2, r1
popcnt 1, r1, r0
const 1201, r2
write r2, r1
popcnt 2, r1, r0
const 1202, r2
write r2, r1
popcnt 3, r1, r0
const 1203, r2
write r2, r1
