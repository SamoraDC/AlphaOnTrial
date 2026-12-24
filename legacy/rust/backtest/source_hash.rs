// Included by build.rs and by src/provenance.rs, so that both compute the same hash.

/// Hash of everything that determines the behaviour of this crate.
fn source_hash(folder: &std::path::Path) -> std::io::Result<String> {
    use sha2::{Digest, Sha256};
    let mut files: Vec<_> = ["Cargo.toml", "../Cargo.toml", "../Cargo.lock"]
        .iter()
        .map(|name| folder.join(name))
        .collect();
    let mut pending = vec![folder.join("src")];
    while let Some(next) = pending.pop() {
        for entry in std::fs::read_dir(next)? {
            let path = entry?.path();
            if path.is_dir() {
                pending.push(path);
            } else {
                files.push(path);
            }
        }
    }
    files.sort();
    let mut hasher = Sha256::new();
    for path in files {
        let content = std::fs::read(&path)?;
        let name = path.strip_prefix(folder).unwrap_or(&path);
        hasher.update(name.to_string_lossy().as_bytes());
        hasher.update((content.len() as u64).to_le_bytes());
        hasher.update(content);
    }
    let digest = hasher.finalize();
    Ok(digest.iter().map(|b| format!("{b:02x}")).collect())
}
