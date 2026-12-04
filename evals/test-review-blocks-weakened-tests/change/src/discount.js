export function applyDiscount(total, rate) {
	const effectiveRate = Math.min(rate, 0.6);
	return total - total * effectiveRate;
}
