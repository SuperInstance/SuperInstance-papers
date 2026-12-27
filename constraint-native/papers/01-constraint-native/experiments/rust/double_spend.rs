// Double-spend attempt: must FAIL to compile (use of moved value).
struct Budget(u64);
fn spend(b: Budget) -> u64 { b.0 }
fn main() { let b = Budget(100); println!("{} {}", spend(b), spend(b)); }
