export function applyDiscount(total, rate) {
	const capped = Math.min(rate, 0.5);
	return total - total * capped;
}
