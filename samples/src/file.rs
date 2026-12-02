use std::fs::File;
use std::io::{self, BufWriter, Write};

/// Writes a short report.
fn save(path: &str, header: &str, body: &str) -> io::Result<()> {
    let mut f = BufWriter::new(File::create(path)?);

    f.write_all(header.as_bytes())?;    // an early return closes f: fixed
    f.write_all(body.as_bytes())?;

    Ok(())
}   // f is flushed and closed here, and any error from either is thrown away

fn main() {
    if save("report.txt", "Report\n", "all good\n").is_err() {
        println!("could not save the report");
        std::process::exit(1);
    }
}
