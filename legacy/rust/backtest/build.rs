//! Embeds a hash of the sources, so that a final run can refuse a stale binary.

include!("source_hash.rs");

fn main() -> std::io::Result<()> {
    let folder = std::path::Path::new(env!("CARGO_MANIFEST_DIR"));
    for watched in [
        "src",
        "source_hash.rs",
        "Cargo.toml",
        "../Cargo.toml",
        "../Cargo.lock",
    ] {
        println!("cargo:rerun-if-changed={watched}");
    }
    println!("cargo:rustc-env=SOURCE_SHA256={}", source_hash(folder)?);
    Ok(())
}
