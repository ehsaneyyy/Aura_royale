import type { CartLine } from "@/features/cart/types";

const CART_STORAGE_KEY = "aura_royale_cart";
export const CART_CHANGE_EVENT = "aura-royale-cart-change";

function isCartLine(value: unknown): value is CartLine {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const candidate = value as Record<string, unknown>;
  return (
    typeof candidate.variant_id === "string" &&
    typeof candidate.quantity === "number" &&
    Number.isInteger(candidate.quantity) &&
    candidate.quantity > 0 &&
    typeof candidate.product_slug === "string" &&
    candidate.product_slug.length > 0
  );
}

export function loadCartLines(): CartLine[] {
  if (typeof window === "undefined") {
    return [];
  }
  try {
    const raw = window.localStorage.getItem(CART_STORAGE_KEY);
    if (!raw) {
      return [];
    }
    const parsed: unknown = JSON.parse(raw);
    if (!Array.isArray(parsed)) {
      return [];
    }
    return parsed.filter(isCartLine);
  } catch {
    return [];
  }
}

function persistCartLines(lines: CartLine[]): void {
  window.localStorage.setItem(CART_STORAGE_KEY, JSON.stringify(lines));
  window.dispatchEvent(new Event(CART_CHANGE_EVENT));
}

export function saveCartLines(lines: CartLine[]): void {
  persistCartLines(lines);
}

export function addCartLine(
  variantId: string,
  productSlug: string,
  quantity = 1,
): void {
  const lines = loadCartLines();
  const existing = lines.find((line) => line.variant_id === variantId);
  if (existing) {
    existing.quantity += quantity;
  } else {
    lines.push({ variant_id: variantId, quantity, product_slug: productSlug });
  }
  persistCartLines(lines);
}

export function setCartLineQuantity(variantId: string, quantity: number): void {
  if (quantity <= 0) {
    removeCartLine(variantId);
    return;
  }
  const lines = loadCartLines().map((line) =>
    line.variant_id === variantId ? { ...line, quantity } : line,
  );
  persistCartLines(lines);
}

export function removeCartLine(variantId: string): void {
  const lines = loadCartLines().filter(
    (line) => line.variant_id !== variantId,
  );
  persistCartLines(lines);
}

export function clearCartLines(): void {
  persistCartLines([]);
}
