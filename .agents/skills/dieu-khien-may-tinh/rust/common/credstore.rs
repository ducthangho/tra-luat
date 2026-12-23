//! `GWSC1`: password-encrypted blob for the cloud credential bundle, byte compatible with
//! `gws_cred_store.py`. PBKDF2-HMAC-SHA256, HMAC-SHA256 in counter mode, encrypt-then-MAC.
//!
//! `GWSC1 | salt(16) | nonce(16) | ciphertext | HMAC(mac_key, everything before)`

use crate::sha256::{compress, sha256, sha256_from, INIT};

pub const MAGIC: &[u8; 5] = b"GWSC1";
pub const MAX_BLOB: usize = 1_048_576;
const HEADER: usize = 5 + 16 + 16;
const TAG: usize = 32;
const KDF_ITERATIONS: u32 = 200_000;

/// RFC 2104 key with both pads already hashed: every message saves two compressions.
pub struct HmacKey {
    inner: [u32; 8],
    outer: [u32; 8],
}

impl HmacKey {
    pub fn new(key: &[u8]) -> Self {
        let mut block = [0u8; 64];
        if key.len() > 64 {
            block[..32].copy_from_slice(&sha256(key));
        } else {
            block[..key.len()].copy_from_slice(key);
        }
        let pad = |byte: u8| {
            let mut state = INIT;
            compress(&mut state, &block.map(|b| b ^ byte));
            state
        };
        Self {
            inner: pad(0x36),
            outer: pad(0x5c),
        }
    }

    pub fn sign(&self, data: &[u8]) -> [u8; 32] {
        sha256_from(self.outer, 64, &sha256_from(self.inner, 64, data))
    }
}

pub fn hmac_sha256(key: &[u8], data: &[u8]) -> [u8; 32] {
    HmacKey::new(key).sign(data)
}

/// RFC 8018 PBKDF2 with HMAC-SHA256.
pub fn pbkdf2_hmac_sha256(password: &[u8], salt: &[u8], iters: u32, out: &mut [u8]) {
    let key = HmacKey::new(password);
    for (i, chunk) in out.chunks_mut(32).enumerate() {
        let mut first = salt.to_vec();
        first.extend_from_slice(&(i as u32 + 1).to_be_bytes());
        let mut u = key.sign(&first);
        let mut block = u;
        for _ in 1..iters {
            u = key.sign(&u);
            for (acc, x) in block.iter_mut().zip(u) {
                *acc ^= x;
            }
        }
        chunk.copy_from_slice(&block[..chunk.len()]);
    }
}

/// `(enc_key, mac_key)`
fn derive(master_key: &str, salt: &[u8]) -> (HmacKey, HmacKey) {
    let mut dk = [0u8; 64];
    pbkdf2_hmac_sha256(master_key.as_bytes(), salt, KDF_ITERATIONS, &mut dk);
    (HmacKey::new(&dk[..32]), HmacKey::new(&dk[32..]))
}

fn xor_keystream(enc_key: &HmacKey, nonce: &[u8], data: &mut [u8]) {
    let mut msg = [0u8; 24];
    msg[..16].copy_from_slice(nonce);
    for (ctr, chunk) in data.chunks_mut(32).enumerate() {
        msg[16..].copy_from_slice(&(ctr as u64).to_be_bytes());
        for (byte, k) in chunk.iter_mut().zip(enc_key.sign(&msg)) {
            *byte ^= k;
        }
    }
}

/// The caller must pass a fresh random `salt` and `nonce` every time.
pub fn encrypt(plaintext: &[u8], master_key: &str, salt: &[u8; 16], nonce: &[u8; 16]) -> Vec<u8> {
    let (enc_key, mac_key) = derive(master_key, salt);
    let mut blob = Vec::with_capacity(HEADER + plaintext.len() + TAG);
    blob.extend_from_slice(MAGIC);
    blob.extend_from_slice(salt);
    blob.extend_from_slice(nonce);
    blob.extend_from_slice(plaintext);
    xor_keystream(&enc_key, nonce, &mut blob[HEADER..]);
    let tag = mac_key.sign(&blob);
    blob.extend_from_slice(&tag);
    blob
}

/// Plaintext, only after the tag was verified. Errors carry no detail about the content.
pub fn decrypt(blob: &[u8], master_key: &str) -> Result<Vec<u8>, &'static str> {
    if !(HEADER + TAG..=MAX_BLOB).contains(&blob.len()) {
        return Err("invalid GWSC1 blob size");
    }
    if !blob.starts_with(MAGIC) {
        return Err("not a GWSC1 blob");
    }
    let (body, tag) = blob.split_at(blob.len() - TAG);
    let (enc_key, mac_key) = derive(master_key, &body[5..21]);
    let expected = mac_key.sign(body);
    let diff = expected.iter().zip(tag).fold(0u8, |d, (a, b)| d | (a ^ b));
    if diff != 0 {
        return Err("wrong master key or corrupted data");
    }
    let mut plain = body[HEADER..].to_vec();
    xor_keystream(&enc_key, &body[21..37], &mut plain);
    Ok(plain)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn unhex(s: &str) -> Vec<u8> {
        (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).unwrap()).collect()
    }

    #[test]
    fn hmac_and_pbkdf2_published_vectors() {
        // RFC 4231, cases 2 and 6
        let tag = "5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843";
        assert_eq!(hmac_sha256(b"Jefe", b"what do ya want for nothing?").to_vec(), unhex(tag));
        let long = "60e431591ee0b67f0d8a26aacbf5b77f8e0bc6213728c5140546040f0ee37f54";
        let data = b"Test Using Larger Than Block-Size Key - Hash Key First";
        assert_eq!(hmac_sha256(&[0xaa; 131], data).to_vec(), unhex(long));
        // RFC 7914, section 11
        let mut dk = [0u8; 64];
        pbkdf2_hmac_sha256(b"passwd", b"salt", 1, &mut dk);
        let want = [
            "55ac046e56e3089fec1691c22544b605f94185216dde0465e68b9d57c20dacbc",
            "49ca9cccf179b645991664b39d77ef317c71b845b1e30bd509112041d3a19783",
        ];
        assert_eq!(dk.to_vec(), unhex(&want.concat()));
    }

    /// Produced by `gws_cred_store.py`; the integration tests use the same vector.
    const VECTOR: [&str; 4] = [
        "4757534331000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f",
        "479d736c2b166c9c64db3a6d60e464f7afe5e1a1114d483b0aa205b3478f1e6ff603352c7aeb8a77b40b18ea",
        "7e05875b1d57f0c5d02a4ee54a3ade259e6234c6053f493d16c23fccc7dad1c453281bd0945d2578e3d8c521",
        "a58a81a28479fa80",
    ];

    #[test]
    fn known_answer_and_tampering() {
        let key = "dkmt-known-answer-key";
        let plain = "GWSC1 known answer, longer than one 32-byte keystream block: \u{1ec7}";
        let salt: [u8; 16] = std::array::from_fn(|i| i as u8);
        let nonce: [u8; 16] = std::array::from_fn(|i| i as u8 + 16);
        let started = std::time::Instant::now();
        let blob = encrypt(plain.as_bytes(), key, &salt, &nonce);
        println!("one GWSC1 encryption: {:?}", started.elapsed());
        assert_eq!(blob, unhex(&VECTOR.concat()));
        assert_eq!(decrypt(&blob, key).unwrap(), plain.as_bytes());

        assert!(decrypt(&blob, "dkmt-known-answer-kez").is_err());
        for i in [5, 30, 60, blob.len() - 1] {
            let mut bad = blob.clone();
            bad[i] ^= 1;
            assert!(decrypt(&bad, key).is_err(), "byte {i}");
        }
        assert!(decrypt(&blob[..68], key).is_err());
        assert!(decrypt(b"<html>", key).is_err());
        assert!(decrypt(&vec![b'G'; MAX_BLOB + 1], key).is_err());
        let empty = encrypt(b"", key, &salt, &nonce);
        assert_eq!((empty.len(), decrypt(&empty, key).unwrap().len()), (69, 0));
    }
}
