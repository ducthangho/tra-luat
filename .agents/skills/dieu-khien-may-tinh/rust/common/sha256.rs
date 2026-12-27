//! Self-contained RFC 6234 SHA-256, constant-time secret comparison, and OS CSPRNG secret generation.

const K: [u32; 64] = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
];

/// Initial hash state of SHA-256.
pub const INIT: [u32; 8] = [
    0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
];

/// Feed one 64-byte block into the state.
pub fn compress(h: &mut [u32; 8], block: &[u8]) {
    let block: &[u8; 64] = block.try_into().expect("a SHA-256 block has 64 bytes");
    #[cfg(target_arch = "x86_64")]
    if std::is_x86_feature_detected!("sha")
        && std::is_x86_feature_detected!("ssse3")
        && std::is_x86_feature_detected!("sse4.1")
    {
        // SAFETY: the CPU has every feature the function was compiled for.
        return unsafe { compress_sha_ni(h, block) };
    }
    compress_portable(h, block);
}

/// The same with the CPU's SHA instructions, several times faster. One key takes 800,000 blocks.
#[cfg(target_arch = "x86_64")]
#[target_feature(enable = "sha,sse2,ssse3,sse4.1")]
unsafe fn compress_sha_ni(h: &mut [u32; 8], block: &[u8; 64]) {
    use std::arch::x86_64::*;
    // SAFETY: all loads and stores are unaligned ones inside `h`, `block` and `K`.
    let load = |p: *const u32| _mm_loadu_si128(p as *const __m128i);
    let big_endian = _mm_set_epi64x(0x0c0d_0e0f_0809_0a0b, 0x0405_0607_0001_0203);
    let cdab = _mm_shuffle_epi32(load(h.as_ptr()), 0xB1);
    let efgh = _mm_shuffle_epi32(load(h.as_ptr().add(4)), 0x1B);
    let abef_start = _mm_alignr_epi8(cdab, efgh, 8);
    let cdgh_start = _mm_blend_epi16(efgh, cdab, 0xF0);
    let (mut abef, mut cdgh) = (abef_start, cdgh_start);

    let words = block.as_ptr() as *const u32;
    let mut w = [_mm_setzero_si128(); 4];
    for (i, slot) in w.iter_mut().enumerate() {
        *slot = _mm_shuffle_epi8(load(words.add(i * 4)), big_endian);
    }
    for i in 0..16 {
        let wk = _mm_add_epi32(w[i & 3], load(K.as_ptr().add(i * 4)));
        cdgh = _mm_sha256rnds2_epu32(cdgh, abef, wk);
        abef = _mm_sha256rnds2_epu32(abef, cdgh, _mm_shuffle_epi32(wk, 0x0E));
        // `w` is a ring: the oldest four schedule words are replaced by the next four.
        let (w1, w2, w3) = (w[(i + 1) & 3], w[(i + 2) & 3], w[(i + 3) & 3]);
        let sum = _mm_add_epi32(_mm_sha256msg1_epu32(w[i & 3], w1), _mm_alignr_epi8(w3, w2, 4));
        w[i & 3] = _mm_sha256msg2_epu32(sum, w3);
    }

    let feba = _mm_shuffle_epi32(_mm_add_epi32(abef, abef_start), 0x1B);
    let dchg = _mm_shuffle_epi32(_mm_add_epi32(cdgh, cdgh_start), 0xB1);
    let out = h.as_mut_ptr();
    _mm_storeu_si128(out as *mut __m128i, _mm_blend_epi16(feba, dchg, 0xF0));
    _mm_storeu_si128(out.add(4) as *mut __m128i, _mm_alignr_epi8(dchg, feba, 8));
}

fn compress_portable(h: &mut [u32; 8], block: &[u8; 64]) {
    let mut w = [0u32; 64];
    for (word, bytes) in w.iter_mut().zip(block.chunks_exact(4)) {
        *word = u32::from_be_bytes([bytes[0], bytes[1], bytes[2], bytes[3]]);
    }
    for i in 16..64 {
        let s0 = w[i - 15].rotate_right(7) ^ w[i - 15].rotate_right(18) ^ (w[i - 15] >> 3);
        let s1 = w[i - 2].rotate_right(17) ^ w[i - 2].rotate_right(19) ^ (w[i - 2] >> 10);
        w[i] = w[i - 16]
            .wrapping_add(s0)
            .wrapping_add(w[i - 7])
            .wrapping_add(s1);
    }

    let [mut a, mut b, mut c, mut d, mut e, mut f, mut g, mut hh] = *h;
    for i in 0..64 {
        let s1 = e.rotate_right(6) ^ e.rotate_right(11) ^ e.rotate_right(25);
        let ch = (e & f) ^ ((!e) & g);
        let temp1 = hh
            .wrapping_add(s1)
            .wrapping_add(ch)
            .wrapping_add(K[i])
            .wrapping_add(w[i]);
        let s0 = a.rotate_right(2) ^ a.rotate_right(13) ^ a.rotate_right(22);
        let maj = (a & b) ^ (a & c) ^ (b & c);
        let temp2 = s0.wrapping_add(maj);

        hh = g;
        g = f;
        f = e;
        e = d.wrapping_add(temp1);
        d = c;
        c = b;
        b = a;
        a = temp1.wrapping_add(temp2);
    }
    for (state, v) in h.iter_mut().zip([a, b, c, d, e, f, g, hh]) {
        *state = state.wrapping_add(v);
    }
}

/// Finish a hash whose first `prefix` bytes (a multiple of 64) are already in `h`. No heap use, so
/// HMAC and PBKDF2 can start from precomputed pad states.
pub fn sha256_from(mut h: [u32; 8], prefix: u64, data: &[u8]) -> [u8; 32] {
    let mut blocks = data.chunks_exact(64);
    for block in &mut blocks {
        compress(&mut h, block);
    }
    let rest = blocks.remainder();
    let mut tail = [0u8; 128];
    tail[..rest.len()].copy_from_slice(rest);
    tail[rest.len()] = 0x80;
    let end = if rest.len() < 56 { 64 } else { 128 };
    let bits = (prefix + data.len() as u64) * 8;
    tail[end - 8..end].copy_from_slice(&bits.to_be_bytes());
    for block in tail[..end].chunks_exact(64) {
        compress(&mut h, block);
    }
    let mut out = [0u8; 32];
    for (bytes, word) in out.chunks_exact_mut(4).zip(h) {
        bytes.copy_from_slice(&word.to_be_bytes());
    }
    out
}

pub fn sha256(data: &[u8]) -> [u8; 32] {
    sha256_from(INIT, 0, data)
}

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

pub fn timing_safe_equal_secret(provided: &str, expected: &str) -> bool {
    let p_hash = sha256(provided.as_bytes());
    let e_hash = sha256(expected.as_bytes());
    let mut diff = 0u8;
    for i in 0..32 {
        diff |= p_hash[i] ^ e_hash[i];
    }
    diff == 0 && !provided.is_empty()
}

pub fn generate_random_secret_hex() -> String {
    let mut buf = [0u8; 32];
    let ok = fill_os_random(&mut buf);
    if !ok {
        // Fallback mixing RandomState + high-res clock + SHA-256 chain
        use std::collections::hash_map::RandomState;
        use std::hash::{BuildHasher, Hasher};
        use std::time::{SystemTime, UNIX_EPOCH};
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0);
        let mut seed = Vec::with_capacity(64);
        seed.extend_from_slice(&nanos.to_le_bytes());
        seed.extend_from_slice(&std::process::id().to_le_bytes());
        for i in 0..4u64 {
            let rs = RandomState::new();
            let mut h = rs.build_hasher();
            h.write_u64(i);
            seed.extend_from_slice(&h.finish().to_le_bytes());
        }
        buf = sha256(&seed);
    }
    let mut hex = String::with_capacity(64);
    for b in buf {
        hex.push_str(&format!("{:02x}", b));
    }
    hex
}

#[cfg(windows)]
fn fill_os_random(buf: &mut [u8]) -> bool {
    use core::ffi::c_void;
    extern "system" {
        fn LoadLibraryA(name: *const u8) -> *mut c_void;
        fn GetProcAddress(h: *mut c_void, name: *const u8) -> *mut c_void;
    }
    type BcryptGenRandomFn = unsafe extern "system" fn(*mut c_void, *mut u8, u32, u32) -> i32;
    unsafe {
        let h = LoadLibraryA(b"bcrypt.dll\0".as_ptr());
        if h.is_null() {
            return false;
        }
        let p = GetProcAddress(h, b"BCryptGenRandom\0".as_ptr());
        if p.is_null() {
            return false;
        }
        let func: BcryptGenRandomFn = core::mem::transmute(p);
        func(core::ptr::null_mut(), buf.as_mut_ptr(), buf.len() as u32, 0x0000_0002) == 0
    }
}

#[cfg(not(windows))]
fn fill_os_random(buf: &mut [u8]) -> bool {
    use std::fs::File;
    use std::io::Read;
    if let Ok(mut f) = File::open("/dev/urandom") {
        return f.read_exact(buf).is_ok();
    }
    false
}

#[cfg(test)]
mod tests {
    use super::*;

    fn hex(b: &[u8]) -> String {
        b.iter().map(|x| format!("{:02x}", x)).collect()
    }

    #[test]
    fn published_vectors_and_padding_boundaries() {
        let empty = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
        assert_eq!(hex(&sha256(b"")), empty);
        let abc = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad";
        assert_eq!(hex(&sha256(b"abc")), abc);
        let two = b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq";
        let digest = "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1";
        assert_eq!(hex(&sha256(two)), digest);
        let million = "cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0";
        assert_eq!(hex(&sha256(&vec![b'a'; 1_000_000])), million);
        // Splitting off the first block must not change anything, whatever the tail length.
        for len in 64..200 {
            let data: Vec<u8> = (0..len as u8).collect();
            let mut h = INIT;
            compress(&mut h, &data[..64]);
            assert_eq!(sha256_from(h, 64, &data[64..]), sha256(&data), "{len}");
            // Both implementations agree, whichever of them this CPU selects.
            let mut portable = INIT;
            compress_portable(&mut portable, data[..64].try_into().unwrap());
            assert_eq!(h, portable);
        }
    }
}
