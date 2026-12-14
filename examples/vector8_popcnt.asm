# Replace each element of the eight-value vector with its population count.
data 900, 0
data 901, 1
data 902, 3
data 903, 7
data 904, 15
data 905, 255
data 906, 170
data 907, 65535
const 900, r0
popcnt 0, r1, r0
const 900, r2
write r2, r1
popcnt 1, r1, r0
const 901, r2
write r2, r1
popcnt 2, r1, r0
const 902, r2
write r2, r1
popcnt 3, r1, r0
const 903, r2
write r2, r1
popcnt 4, r1, r0
const 904, r2
write r2, r1
popcnt 5, r1, r0
const 905, r2
write r2, r1
popcnt 6, r1, r0
const 906, r2
write r2, r1
popcnt 7, r1, r0
const 907, r2
write r2, r1
