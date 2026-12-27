// Move-only budget token: spending consumes the token (linear-budget shape).
struct Budget(u64);
fn spend(b: Budget) -> u64 { b.0 }
fn main() { let b = Budget(100); println!("spent {}", spend(b)); }
