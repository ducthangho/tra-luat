//! Negotiated gzip bodies with a hard output limit enforced while inflating.

use flate2::bufread::GzDecoder;
use flate2::write::GzEncoder;
use flate2::Compression;
use std::io::{Read, Write};

pub const DEFAULT_MIN_BYTES: usize = 1024;
const FAST_LEVEL_ABOVE: usize = 1024 * 1024;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum GunzipError {
    TooLarge,
    Corrupt,
}

/// Compress only when it pays off: body >= `min_bytes` and the result is below 90% of it.
pub fn compress_if_worth(body: &[u8], min_bytes: usize) -> Option<Vec<u8>> {
    if body.len() < min_bytes.max(1) {
        return None;
    }
    let level = if body.len() > FAST_LEVEL_ABOVE {
        Compression::new(1)
    } else {
        Compression::new(6)
    };
    let mut enc = GzEncoder::new(Vec::with_capacity(body.len() / 3 + 64), level);
    enc.write_all(body).ok()?;
    let out = enc.finish().ok()?;
    (out.len() as u128 * 10 < body.len() as u128 * 9).then_some(out)
}

/// Inflate one gzip member. Stops as soon as the output exceeds `max_bytes`, and rejects bad
/// CRC32/ISIZE trailers, truncated input and trailing bytes after the member.
pub fn gunzip_limited(data: &[u8], max_bytes: usize) -> Result<Vec<u8>, GunzipError> {
    let mut dec = GzDecoder::new(data);
    let mut out = Vec::with_capacity(data.len().saturating_mul(4).min(max_bytes).min(4 << 20));
    let limit = max_bytes as u64 + 1;
    (&mut dec)
        .take(limit)
        .read_to_end(&mut out)
        .map_err(|_| GunzipError::Corrupt)?;
    if out.len() > max_bytes {
        return Err(GunzipError::TooLarge);
    }
    if !dec.into_inner().is_empty() {
        return Err(GunzipError::Corrupt);
    }
    Ok(out)
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ContentCoding {
    Identity,
    Gzip,
    Unsupported,
}

pub fn parse_content_encoding(value: Option<&str>) -> ContentCoding {
    match value.map(|v| v.trim().to_ascii_lowercase()).as_deref() {
        None | Some("") | Some("identity") => ContentCoding::Identity,
        Some("gzip") | Some("x-gzip") => ContentCoding::Gzip,
        Some(_) => ContentCoding::Unsupported,
    }
}

/// True when an `Accept-Encoding` value allows gzip (`gzip;q=0` does not).
pub fn accepts_gzip(value: Option<&str>) -> bool {
    value.unwrap_or("").split(',').any(|part| {
        let mut it = part.split(';');
        if !it.next().unwrap_or("").trim().eq_ignore_ascii_case("gzip") {
            return false;
        }
        !it.any(|p| {
            p.trim()
                .to_ascii_lowercase()
                .strip_prefix("q=")
                .and_then(|q| q.trim().parse::<f32>().ok())
                .is_some_and(|q| q <= 0.0)
        })
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn roundtrip_and_threshold() {
        let text = "Tiếng Việt \u{2028} ệ ă đ ".repeat(5000);
        let gz = compress_if_worth(text.as_bytes(), 1024).unwrap();
        assert!(gz.len() * 4 < text.len());
        assert_eq!(gunzip_limited(&gz, 1 << 20).unwrap(), text.as_bytes());
        assert!(compress_if_worth(&text.as_bytes()[..1000], 1024).is_none());
        // xorshift noise does not compress below 90%
        let mut x = 0x9E37_79B9_7F4A_7C15u64;
        let noise: Vec<u8> = (0..8192)
            .map(|_| {
                x ^= x << 13;
                x ^= x >> 7;
                x ^= x << 17;
                x as u8
            })
            .collect();
        assert!(compress_if_worth(&noise, 1024).is_none());
    }

    #[test]
    fn rejects_bombs_corruption_truncation_and_trailing_bytes() {
        let gz = compress_if_worth(&vec![b'a'; 1 << 20], 1).unwrap();
        assert_eq!(gunzip_limited(&gz, 4096), Err(GunzipError::TooLarge));
        assert_eq!(gunzip_limited(&gz, 1 << 20).unwrap().len(), 1 << 20);
        let mut bad = gz.clone();
        let n = bad.len();
        bad[n - 6] ^= 0xff;
        assert_eq!(gunzip_limited(&bad, 1 << 21), Err(GunzipError::Corrupt));
        assert_eq!(gunzip_limited(&gz[..n - 4], 1 << 21), Err(GunzipError::Corrupt));
        let mut twice = gz.clone();
        twice.extend_from_slice(&gz);
        assert_eq!(gunzip_limited(&twice, 1 << 21), Err(GunzipError::Corrupt));
    }

    #[test]
    fn parses_coding_headers() {
        assert!(accepts_gzip(Some("br, gzip;q=0.8")));
        assert!(!accepts_gzip(Some("gzip;q=0")));
        assert!(!accepts_gzip(None));
        assert_eq!(parse_content_encoding(Some("GZIP")), ContentCoding::Gzip);
        assert_eq!(parse_content_encoding(Some("br")), ContentCoding::Unsupported);
    }
}
