# Initialize three cells, copy them, and preserve the source vector.
data 300, 11
data 301, 22
data 302, 33
const 300, r0
const 400, r1
read r2, r0
write r1, r2
const 301, r0
const 401, r1
read r2, r0
write r1, r2
const 302, r0
const 402, r1
read r2, r0
write r1, r2
