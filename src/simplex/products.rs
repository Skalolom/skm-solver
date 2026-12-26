//! Reversible scaling and compensated products for LP and basis checks.

use ndarray::Array1;

/// Bring the largest magnitude near one on an overflow retry. A power of
/// two preserves significands unless an entry loses bits to underflow.
pub(super) fn scale_for_retry(values: &Array1<f64>) -> Option<(Array1<f64>, f64)> {
    let norm = values.iter().fold(0_f64, |m, v| m.max(v.abs()));
    let divisor = 2_f64.powi(norm.log2().ceil().clamp(1., 1023.) as i32);
    let scaled = values / divisor;
    scaled
        .iter()
        .zip(values)
        .all(|(&s, &v)| s * divisor == v)
        .then_some((scaled, divisor))
}

pub(super) fn cancellation_order(entries: &mut [f64]) -> impl Iterator<Item = f64> + Clone {
    // Choose a deterministic order that cancels large opposite terms
    // before like signs can overflow. The estimate only guides ordering.
    entries.sort_unstable_by(f64::total_cmp);
    let mut remaining = entries.iter();
    let mut estimate = 0.;
    std::iter::from_fn(move || {
        let &value = if estimate > 0. {
            remaining.next()?
        } else {
            remaining.next_back()?
        };
        estimate += value;
        Some(value)
    })
}

// On overflow retain both finite addends and return false so the caller
// can reorder them without losing any of the sum.
fn try_add_partial(partials: &mut Vec<f64>, mut high: f64) -> bool {
    let mut overflowed = false;
    partials.retain_mut(|low| {
        if high.abs() < low.abs() {
            std::mem::swap(&mut high, low);
        }
        let sum = high + *low;
        if !sum.is_finite() {
            overflowed = true;
            return true;
        }
        // FastTwoSum, with the larger term in high.
        *low -= sum - high;
        high = sum;
        *low != 0.
    });
    partials.push(high);
    !overflowed
}

// Keep each product's FMA residual and the low parts of the sum separate.
// Accumulating all low parts into one float can lose them to cancellation again.
pub(super) fn compensated_dot(offset: f64, terms: impl Iterator<Item = (f64, f64)>) -> f64 {
    dot_partials(offset, terms).map_or(f64::NAN, |parts| parts.into_iter().sum())
}

pub(super) fn dot_partials(
    offset: f64,
    terms: impl Iterator<Item = (f64, f64)>,
) -> Option<Vec<f64>> {
    let mut partials: Vec<f64> = Vec::new();
    let mut overflowed = false;
    let mut oversized = Vec::new();
    for (a, b) in std::iter::once((offset, 1.)).chain(terms) {
        let product = a * b;
        // Even a normal product may lose its FMA residual to underflow.
        // Allow for all 106 product bits down to the smallest subnormal.
        const SAFE_PRODUCT: f64 = 2. * f64::MIN_POSITIVE / f64::EPSILON;
        if !product.is_finite() {
            if !a.is_finite() || !b.is_finite() {
                return None;
            }
            // Both finite factors of an overflowing product exceed one in
            // magnitude. Scaling each by 2^-600 is exact and puts the product
            // between 2^-177 and 2^848, with room for its full FMA residual.
            let scale = 2_f64.powi(-600);
            let (x, y) = (a * scale, b * scale);
            let high = x * y;
            if !try_add_partial(&mut oversized, high)
                || !try_add_partial(&mut oversized, x.mul_add(y, -high))
            {
                return None;
            }
            continue;
        }
        if product.abs() < SAFE_PRODUCT && a != 0. && b != 0. {
            let (exponent, significand) = product_magnitude(a, b);
            // Each input exponent omits the bias (1023) and mantissa
            // shift (52). The lowest set bit must be at least 2^-1074.
            let lowest_bit = exponent + significand.trailing_zeros() as i32 - 2 * (1023 + 52);
            if lowest_bit < -1074 {
                return None;
            }
        }
        for value in [product, a.mul_add(b, -product)] {
            if value == 0. {
                continue;
            }
            if overflowed {
                partials.push(value);
            } else {
                overflowed = !try_add_partial(&mut partials, value);
            }
        }
    }
    // Discard the scaled group only when it cancels exactly. Even a tiny
    // remaining part would be magnified by 2^1200 in the original units.
    if oversized.iter().any(|&part| part != 0.) {
        return None;
    }
    if overflowed {
        // Retry once with all remaining products, including their residuals.
        // A second overflow leaves the result unverifiable.
        let mut entries = std::mem::take(&mut partials);
        for value in cancellation_order(&mut entries) {
            if !try_add_partial(&mut partials, value) {
                return None;
            }
        }
    }
    Some(partials)
}

// Order finite product magnitudes without rounding, overflow or underflow.
// The two 53-bit significands fit in a u128 after multiplication.
pub(super) fn product_magnitude(a: f64, b: f64) -> (i32, u128) {
    fn parts(x: f64) -> (i32, u128) {
        let bits = x.abs().to_bits();
        let exponent = (bits >> 52) as i32;
        let fraction = bits & ((1 << 52) - 1);
        // A subnormal has the minimum normal exponent and no implicit bit.
        let significand = if exponent == 0 {
            fraction
        } else {
            fraction | (1 << 52)
        };
        (exponent.max(1), significand as u128)
    }
    let (ea, ma) = parts(a);
    let (eb, mb) = parts(b);
    let product = ma * mb;
    if product == 0 {
        return (i32::MIN, 0);
    }
    // Align the leading bit so tuple order compares exponent, then magnitude.
    // The common exponent bias cancels in every comparison.
    let shift = product.leading_zeros();
    (ea + eb - shift as i32, product << shift)
}
